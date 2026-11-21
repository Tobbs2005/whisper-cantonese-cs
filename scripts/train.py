"""Fine-tune Whisper (full or LoRA) from a YAML config.

    python scripts/train.py configs/R1_small_full.yaml
    python scripts/train.py configs/R3_small_lora.yaml --smoke     # 1% of data, 1 epoch, checks the pipeline

An interrupted run resumes from its last saved epoch when started again (use --fresh to start over).

Each epoch logs train loss, dev loss and (optionally) dev MER. The best epoch (by dev MER, or dev loss)
is saved to runs/<name>/best. With eval_test_at_end, the test set is scored once at the end
into results/<name>/. Loss history goes to runs/<name>/log_history.json for plots.
"""
import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np
import torch
import yaml
from transformers import (Seq2SeqTrainer, Seq2SeqTrainingArguments, WhisperForConditionalGeneration,
                          set_seed)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import Collator, SpeechDataset  # noqa: E402
from src.mer import score  # noqa: E402
from src import modeling  # noqa: E402
from src.modeling import load_processor, set_generation_defaults  # noqa: E402

DEFAULTS = {
    "method": "full",            # full | lora
    "learning_rate": 1e-5,
    "epochs": 5,
    "batch_size": 16,
    "grad_accum": 1,
    "eval_batch_size": 16,
    "warmup_ratio": 0.05,
    "warmup_steps": 0,           # >0 overrides warmup_ratio (the paper's released Small used 500)
    "max_steps": -1,             # >0 overrides epochs (the paper's released Small used 1000)
    "eval_steps": None,          # set: evaluate and save every N steps instead of every epoch
    "weight_decay": 0.0,
    "lr_scheduler": "linear",
    "bf16": True,                # RTX 4070 and L4 both support bf16
    "gradient_checkpointing": True,
    "optim": "adamw_torch",      # adamw_bnb_8bit to fit full Medium on a 12 GB card
    "seed": 42,
    "language": "zh",            # "yue" works only for large-v3 and large-v3-turbo
    "label_lang_tokens": False,  # True: training labels start <|lang|><|transcribe|>, matching what generate()
                                 # feeds at inference. R0-R6 and R2 trained without them (WhisperProcessor ignores
                                 # language/task for its tokenizer), so False keeps those runs reproducible.
    "base_dtype": "float32",     # "bfloat16" halves the frozen base weights' memory (LoRA only; adapters stay fp32)
    "spec_augment": None,        # e.g. {mask_time_prob: 0.05, mask_feature_prob: 0.05}: blank random strips of
                                 # the spectrogram during training so the model cannot memorize clips
    "label_script": "none",      # train on transcripts as written (paper: no text normalization tricks)
    "score_script": "s",
    "dev_mer": True,             # generate on dev each epoch (slower, but tracks overfitting in MER)
    "dev_limit": None,
    "eval_test_at_end": True,
    "save_total_limit": 2,
    "lora": {"r": 32, "alpha": 64, "dropout": 0.05,
             "target_modules": ["q_proj", "k_proj", "v_proj", "out_proj", "fc1", "fc2"]},
    "train_manifests": ["data/manifests/train.jsonl"],
    "dev_manifest": "data/manifests/dev.jsonl",
    "test_manifest": "data/manifests/test.jsonl",
}


def load_config(path):
    cfg = {**DEFAULTS, **yaml.safe_load(Path(path).read_text(encoding="utf-8"))}
    cfg["lora"] = {**DEFAULTS["lora"], **(cfg.get("lora") or {})}
    return cfg


def subset(ds, frac, seed):
    k = max(8, int(len(ds.items) * frac))
    ds.items = random.Random(seed).sample(ds.items, min(k, len(ds.items)))
    return ds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--smoke", action="store_true", help="1%% of data, 1 epoch, tiny eval")
    ap.add_argument("--output-dir")
    ap.add_argument("--fresh", action="store_true",
                    help="ignore existing checkpoints and start over (default: resume an interrupted run)")
    args = ap.parse_args()

    cfg = load_config(args.config)
    name = cfg["name"] + ("_smoke" if args.smoke else "")
    out = Path(args.output_dir or ROOT / "runs" / name)
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8", newline="\n")
    set_seed(cfg["seed"])
    modeling.set_language(cfg["language"])

    processor = load_processor(cfg["base_model"])
    if cfg["label_lang_tokens"]:
        processor.tokenizer.set_prefix_tokens(language=cfg["language"], task="transcribe")
    sa = cfg["spec_augment"] or {}
    model = WhisperForConditionalGeneration.from_pretrained(
        cfg["base_model"], torch_dtype=getattr(torch, cfg["base_dtype"]),
        **({"apply_spec_augment": True, **sa} if sa else {}))
    set_generation_defaults(model)
    model.config.use_cache = False
    if cfg["base_dtype"] != "float32":  # audio features arrive as fp32; generate() runs outside autocast
        conv = model.model.encoder.conv1
        conv.register_forward_pre_hook(lambda m, inp: (inp[0].to(m.weight.dtype),) + tuple(inp[1:]))

    if cfg["method"] == "lora":
        from peft import LoraConfig, get_peft_model

        lc = cfg["lora"]
        model = get_peft_model(model, LoraConfig(r=lc["r"], lora_alpha=lc["alpha"], lora_dropout=lc["dropout"],
                                                 target_modules=lc["target_modules"], bias="none"))
        for p_ in model.parameters():  # train the adapters in fp32 even when the frozen base is bf16
            if p_.requires_grad:
                p_.data = p_.data.float()
        model.print_trainable_parameters()

    abs_ = lambda p: str(p if Path(p).is_absolute() else ROOT / p)  # noqa: E731
    train_ds = SpeechDataset([abs_(m) for m in cfg["train_manifests"]], processor, cfg["label_script"])
    dev_ds = SpeechDataset(abs_(cfg["dev_manifest"]), processor, cfg["label_script"])
    if cfg["dev_limit"]:
        dev_ds = subset(dev_ds, cfg["dev_limit"] / len(dev_ds), cfg["seed"])
    epochs = cfg["epochs"]
    if args.smoke:
        train_ds, dev_ds, epochs = subset(train_ds, 0.01, 0), subset(dev_ds, 0.005, 0), 1
    print(f"train {len(train_ds)} clips, dev {len(dev_ds)} clips")

    tok = processor.tokenizer

    def compute_metrics(pred):
        pred_ids = pred.predictions[0] if isinstance(pred.predictions, tuple) else pred.predictions
        label_ids = np.where(pred.label_ids == -100, tok.pad_token_id, pred.label_ids)
        pred_ids = np.where(pred_ids == -100, tok.pad_token_id, pred_ids)
        hyps = tok.batch_decode(pred_ids, skip_special_tokens=True)
        refs = tok.batch_decode(label_ids, skip_special_tokens=True)
        s = score(refs, hyps, script=cfg["score_script"]).summary()
        return {"mer": s["mer"], "ins_rate": s["ins_rate"]}

    use_mer = cfg["dev_mer"]
    targs = Seq2SeqTrainingArguments(
        output_dir=str(out),
        per_device_train_batch_size=cfg["batch_size"],
        per_device_eval_batch_size=cfg["eval_batch_size"],
        gradient_accumulation_steps=cfg["grad_accum"],
        learning_rate=float(cfg["learning_rate"]),
        num_train_epochs=epochs,
        max_steps=-1 if args.smoke else cfg["max_steps"],
        warmup_ratio=cfg["warmup_ratio"],
        warmup_steps=cfg["warmup_steps"],
        weight_decay=cfg["weight_decay"],
        lr_scheduler_type=cfg["lr_scheduler"],
        optim=cfg["optim"],
        bf16=cfg["bf16"] and torch.cuda.is_available(),
        gradient_checkpointing=cfg["gradient_checkpointing"],
        gradient_checkpointing_kwargs={"use_reentrant": False},
        eval_strategy="steps" if cfg["eval_steps"] and not args.smoke else "epoch",
        save_strategy="steps" if cfg["eval_steps"] and not args.smoke else "epoch",
        eval_steps=cfg["eval_steps"],
        save_steps=cfg["eval_steps"],
        logging_strategy="steps",
        logging_steps=10 if args.smoke else 50,
        save_total_limit=cfg["save_total_limit"],
        load_best_model_at_end=True,
        metric_for_best_model="mer" if use_mer else "eval_loss",
        greater_is_better=False,
        predict_with_generate=use_mer,
        generation_max_length=225,
        remove_unused_columns=False,
        label_names=["labels"],
        dataloader_num_workers=0 if sys.platform == "win32" else 4,
        report_to=["tensorboard"],
        seed=cfg["seed"],
    )
    trainer = Seq2SeqTrainer(
        model=model, args=targs, train_dataset=train_ds, eval_dataset=dev_ds,
        data_collator=Collator(processor, model.config.decoder_start_token_id),
        compute_metrics=compute_metrics if use_mer else None,
        processing_class=processor.feature_extractor,
    )
    # Resume automatically if an earlier attempt was interrupted (power loss, restart, closed window)
    # Only complete checkpoints count: the Trainer writes trainer_state.json after the weights, optimizer and
    # scheduler, so a checkpoint cut off by a shutdown mid-save is missing it and is skipped.
    ckpts = sorted((p for p in out.glob("checkpoint-*")
                    if all((p / f).exists() for f in ("trainer_state.json", "optimizer.pt", "scheduler.pt"))),
                   key=lambda p: int(p.name.split("-")[1]))
    resume = str(ckpts[-1]) if ckpts and not args.fresh and not args.smoke else None
    if resume:
        print(f"resuming from {resume}")
    trainer.train(resume_from_checkpoint=resume)

    best = out / "best"
    trainer.save_model(str(best))
    processor.save_pretrained(str(best))
    (out / "log_history.json").write_text(json.dumps(trainer.state.log_history, indent=2), encoding="utf-8", newline="\n")
    print(f"best checkpoint: {trainer.state.best_model_checkpoint} -> saved to {best}")

    if cfg["eval_test_at_end"]:
        from scripts.evaluate import run_eval  # noqa: E402

        m = trainer.model
        if cfg["method"] == "lora":
            m = m.merge_and_unload()
        m.config.use_cache = True
        m = m.to(torch.float16 if torch.cuda.is_available() else torch.float32).eval()
        limit = 32 if args.smoke else None
        run_eval(m, processor, abs_(cfg["test_manifest"]), ROOT / "results" / name, limit=limit,
                 batch_size=cfg["eval_batch_size"], script=cfg["score_script"],
                 extra={"config": cfg, "best_checkpoint": trainer.state.best_model_checkpoint})


if __name__ == "__main__":
    main()
