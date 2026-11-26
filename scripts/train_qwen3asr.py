"""LoRA fine-tune of Qwen3-ASR on MCE. Runs in its own env (D:\\conda-envs\\qwen-asr):

    D:\\conda-envs\\qwen-asr\\python.exe scripts/train_qwen3asr.py configs/Q3_qwen3asr-1.7b_lora_r128.yaml

Same recipe as our Whisper LoRA runs: frozen base in bf16, LoRA adapters (fp32) on the attention and MLP layers of
both the audio encoder and the language model, dev MER after every epoch, best epoch (by dev MER) is kept and used
to transcribe the test set. Writes results/<name>/hyps.jsonl; score it with the main env:

    python scripts/score_hyps.py results/<name>

Training target: the prompt is fixed ("language Cantonese<asr_text>", the same prompt used at inference), so the
loss only covers the transcript tokens and the end token. The prompt and audio positions are masked (-100).
Resumes from the last complete checkpoint if interrupted.
"""
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import soundfile as sf
import torch
import yaml
from peft import LoraConfig, get_peft_model
from qwen_asr import Qwen3ASRModel
from transformers import GenerationConfig, Trainer, TrainerCallback, TrainingArguments

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.mer import score  # noqa: E402

DEFAULTS = {
    "base_model": "Qwen/Qwen3-ASR-1.7B",
    "language": "Cantonese",
    "learning_rate": 1.0e-4,
    "batch_size": 4,
    "grad_accum": 4,
    "eval_batch_size": 16,
    "epochs": 3,
    "warmup_ratio": 0.05,
    "gpu_cap_gb": 10.0,
    "num_workers": 2,
    "log_steps": 25,
    "save_steps": 100,  # full checkpoint (~1.1 GB) every 100 steps (~7 min), so a crash or pause loses little  # load and featurize audio in parallel so the GPU is not left waiting
    "optim": "adamw_bnb_8bit",  # 8-bit optimizer state: saves ~1 GB, needed to stay inside 12 GB
    "lora": {"r": 128, "alpha": 256, "dropout": 0.05},
    "lora_audio": True,  # also adapt the audio encoder (as in our Whisper runs)
    "seed": 42,
    "train_manifest": "data/manifests/train.jsonl",
    "dev_manifest": "data/manifests/dev.jsonl",
    "test_manifest": "data/manifests/test.jsonl",
    "dev_limit": None,
    "max_steps": -1,  # smoke tests only
}


def read_manifest(p):
    return [json.loads(l) for l in open(ROOT / p, encoding="utf-8")]


def load_wav(path):
    wav, sr = sf.read(str(ROOT / path), dtype="float32")
    if wav.ndim > 1:
        wav = wav.mean(1)
    assert sr == 16000, f"{path}: {sr} Hz"
    return wav


class ListDataset(torch.utils.data.Dataset):
    def __init__(self, items):
        self.items = items

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]


@dataclass
class Collator:
    processor: object
    prefix: str

    def __call__(self, feats):
        eos = self.processor.tokenizer.eos_token
        audios = [load_wav(f["audio"]) for f in feats]
        full = self.processor(text=[self.prefix + f["text"] + eos for f in feats], audio=audios,
                              return_tensors="pt", padding=True)
        # Mask everything up to and including the "<asr_text>" marker that ends the prompt (prompt + audio tokens).
        # (Processing the prompt alone to measure its length does not work: it gets a different number of audio tokens.)
        tag = self.processor.tokenizer.convert_tokens_to_ids("<asr_text>")
        labels = full["input_ids"].clone()
        for i in range(len(feats)):
            pos = (full["input_ids"][i] == tag).nonzero()
            assert len(pos) == 1, "expected exactly one <asr_text> marker"
            labels[i, : pos[0, 0] + 1] = -100
        labels[full["attention_mask"] == 0] = -100
        full["labels"] = labels
        return full


class BF16InputsTrainer(Trainer):
    def _prepare_inputs(self, inputs):
        inputs = super()._prepare_inputs(inputs)
        return {k: v.to(torch.bfloat16) if torch.is_tensor(v) and v.is_floating_point() else v
                for k, v in inputs.items()}


def transcribe(wrapper, items, language, batch_size):
    out = []
    for i in range(0, len(items), 64):
        chunk = items[i: i + 64]
        res = wrapper.transcribe(audio=[(load_wav(x["audio"]), 16000) for x in chunk], language=language)
        out += [r.text for r in res]
    return out


class DevMER(TrainerCallback):
    """After each epoch: transcribe dev, log MER, save the adapter as epoch-N, remember the best."""

    def __init__(self, wrapper, peft_model, cfg, run_dir):
        self.w, self.pm, self.cfg, self.run_dir = wrapper, peft_model, cfg, run_dir
        dev = read_manifest(cfg["dev_manifest"])
        self.dev = dev[: cfg["dev_limit"]] if cfg["dev_limit"] else dev
        self.hist_path = run_dir / "dev_history.json"
        self.hist = json.loads(self.hist_path.read_text()) if self.hist_path.exists() else []

    def on_epoch_end(self, args, state, control, model=None, **kw):
        ep = round(state.epoch)
        if any(h["epoch"] == ep for h in self.hist):
            return
        t0 = time.time()
        self.pm.eval()
        with torch.no_grad():
            hyps = transcribe(self.w, self.dev, self.cfg["language"], self.cfg["eval_batch_size"])
        self.pm.train()
        m = score([x["text"] for x in self.dev], hyps).summary()
        losses = [h["loss"] for h in state.log_history if "loss" in h]
        rec = {"epoch": ep, "step": state.global_step, "dev_mer": m["mer"], "train_loss": losses[-1] if losses else None,
               "eval_seconds": round(time.time() - t0),
               "peak_gpu_gb": round(torch.cuda.max_memory_allocated() / 2**30, 2)}
        self.hist.append(rec)
        self.hist_path.write_text(json.dumps(self.hist, indent=2))
        self.pm.save_pretrained(self.run_dir / f"epoch-{ep}")
        print(f"[dev] {rec}", flush=True)


def main():
    cfg = {**DEFAULTS, **yaml.safe_load(open(sys.argv[1], encoding="utf-8"))}
    name = cfg["name"]
    run_dir = ROOT / "runs" / name
    run_dir.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(cfg["seed"])
    # Cap PyTorch's memory cache. Without a cap, the cache of odd-sized blocks (clips differ in length) grows past the
    # card's 12 GB and Windows silently spills into system RAM (slow), although only ~7 GB is actually in use.
    # With the cap, PyTorch frees cached blocks and reuses them instead.
    total = torch.cuda.get_device_properties(0).total_memory
    torch.cuda.set_per_process_memory_fraction(min(1.0, cfg["gpu_cap_gb"] * 2**30 / total))

    w = Qwen3ASRModel.from_pretrained(cfg["base_model"], dtype=torch.bfloat16, device_map="cuda:0",
                                      max_inference_batch_size=cfg["eval_batch_size"], max_new_tokens=256)
    model, proc = w.model, w.processor
    cls = model.__class__
    if not getattr(cls, "_forward_patched", False):  # outer wrapper has no forward; route to the thinker (as Qwen's SFT script)
        def forward(self, input_ids=None, attention_mask=None, input_features=None, feature_attention_mask=None,
                    labels=None, **kwargs):
            kwargs.pop("num_items_in_batch", None)
            out = self.thinker.forward(input_ids=input_ids, attention_mask=attention_mask,
                                       input_features=input_features, feature_attention_mask=feature_attention_mask,
                                       labels=None, **kwargs)
            if labels is not None:
                # Own loss, only over the transcript positions. The built-in loss upcasts the logits for EVERY
                # position (audio tokens included, 151k-word vocabulary) to fp32, a ~1 GB spike that ran out of memory.
                lg, lb = out.logits[:, :-1], labels[:, 1:]
                keep = lb != -100
                out["loss"] = torch.nn.functional.cross_entropy(lg[keep].float(), lb[keep])  # item, not attribute: ModelOutput only returns keys set this way
            return out
        cls.forward = forward
        cls._forward_patched = True
    model.generation_config = GenerationConfig.from_model_config(model.config)

    llm = r"thinker\.model\.layers\.\d+\.(self_attn\.(q|k|v|o)_proj|mlp\.(gate|up|down)_proj)"
    aud = r"thinker\.audio_tower\.layers\.\d+\.(self_attn\.(q|k|v|out)_proj|fc1|fc2)"
    targets = f"^({llm}|{aud})$" if cfg["lora_audio"] else f"^{llm}$"
    lc = cfg["lora"]
    pm = get_peft_model(model, LoraConfig(r=lc["r"], lora_alpha=lc["alpha"], lora_dropout=lc["dropout"],
                                          target_modules=targets, bias="none"))
    for p in pm.parameters():
        if p.requires_grad:
            p.data = p.data.float()
    pm.print_trainable_parameters()
    for part in (model.thinker.model, model.thinker.audio_tower):  # recompute activations instead of storing them
        part.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.thinker.model.config.use_cache = False
    model.thinker.get_input_embeddings().register_forward_hook(lambda m, i, o: o.requires_grad_(True))

    prefix = w._build_text_prompt(context="", force_language=cfg["language"])
    train = ListDataset(read_manifest(cfg["train_manifest"]))
    args = TrainingArguments(
        output_dir=str(run_dir), per_device_train_batch_size=cfg["batch_size"],
        gradient_accumulation_steps=cfg["grad_accum"], learning_rate=cfg["learning_rate"],
        num_train_epochs=cfg["epochs"], max_steps=cfg["max_steps"], warmup_ratio=cfg["warmup_ratio"],
        lr_scheduler_type="linear", optim=cfg["optim"], logging_steps=cfg["log_steps"], save_strategy="steps", save_steps=cfg["save_steps"], save_total_limit=1,
        bf16=True, remove_unused_columns=False, report_to="none", seed=cfg["seed"],
        dataloader_num_workers=cfg["num_workers"], dataloader_persistent_workers=cfg["num_workers"] > 0)
    cb = DevMER(w, pm, cfg, run_dir)
    # The thinker computes a plain mean loss per micro-batch, so let the Trainer average over gradient accumulation
    # itself (otherwise it assumes a summed loss and the gradient comes out grad_accum times too large).
    trainer = BF16InputsTrainer(model=pm, args=args, train_dataset=train, data_collator=Collator(proc, prefix),
                                callbacks=[cb])
    trainer.model_accepts_loss_kwargs = False
    ckpts = sorted((p for p in run_dir.glob("checkpoint-*") if (p / "trainer_state.json").exists()),
                   key=lambda p: int(p.name.split("-")[1]))
    if ckpts:
        print(f"resuming from {ckpts[-1]}", flush=True)
    trainer.train(resume_from_checkpoint=str(ckpts[-1]) if ckpts else None)
    if cfg["max_steps"] > 0 and not cb.hist:  # smoke test: force one dev pass
        cb.on_epoch_end(args, trainer.state, None)

    best = min(cb.hist, key=lambda h: h["dev_mer"])
    print(f"best epoch {best['epoch']} (dev MER {best['dev_mer']})", flush=True)
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file
    set_peft_model_state_dict(pm, load_file(str(run_dir / f"epoch-{best['epoch']}" / "adapter_model.safetensors")))
    pm.eval()
    test = read_manifest(cfg["test_manifest"])
    t0 = time.time()
    with torch.no_grad():
        hyps = transcribe(w, test, cfg["language"], cfg["eval_batch_size"])
    out = ROOT / "results" / name
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "hyps.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps({"id": x["id"], "hyp": h}, ensure_ascii=False) + "\n" for x, h in zip(test, hyps))
    (out / "run_info.json").write_text(json.dumps(
        {"model": cfg["base_model"], "adapter": str(run_dir / f"epoch-{best['epoch']}"), "language": cfg["language"],
         "manifest": cfg["test_manifest"], "seconds": round(time.time() - t0, 1), "best_epoch": best["epoch"],
         "dev_history": cb.hist, "config": cfg}, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
