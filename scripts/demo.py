"""Live demo: record or upload a Cantonese-English sentence and compare a zero-shot baseline with our best model.

Runs in the qwen-asr env and opens a page in the browser:

    D:\\conda-envs\\qwen-asr\\python.exe scripts/demo.py              # GPU, local page
    D:\\conda-envs\\qwen-asr\\python.exe scripts/demo.py --share      # also a temporary public link (gradio.live)
    D:\\conda-envs\\qwen-asr\\python.exe scripts/demo.py --cpu        # no GPU (slow: several seconds per sentence)
    D:\\conda-envs\\qwen-asr\\python.exe scripts/demo.py --before qwen  # baseline = Qwen3-ASR without our adapter

Left ("before"): Whisper Large-v3 zero-shot with the Cantonese token, greedy, exactly as scored in the paper (Z3).
Right ("after"): our best model, Qwen3-ASR-1.7B + LoRA (Q10, epoch 2), beam search with 5 beams.
The backup clips are real MCE test clips where Whisper goes wrong and our model is exactly right.
"""
import argparse
import json
import time
from pathlib import Path

import gradio as gr
import librosa
import torch
from peft import PeftModel
from qwen_asr import Qwen3ASRModel
from transformers import WhisperForConditionalGeneration, WhisperProcessor

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "runs/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5/epoch-2"
# The first four are the errors slide in the talk (Whisper: 79%, 76%, 55%, 100% MER; ours: 0%).
BACKUP_IDS = ["38_51", "21_9", "20_25", "68_45", "17_22", "94_74"]

CSS = """
.out textarea { font-size: 28px !important; line-height: 1.4 !important; }
.after textarea { border: 3px solid #2F5D8A !important; }
"""


def load_ours(dev, dtype):
    w = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B", dtype=dtype, device_map=dev,
                                      max_inference_batch_size=1, max_new_tokens=256)
    pm = PeftModel.from_pretrained(w.model, str(ADAPTER))  # injects the LoRA layers into w.model in place
    w.model.eval()
    gc = w.model.thinker.generation_config
    gc.num_beams, gc.do_sample, gc.early_stopping, gc.length_penalty = 5, False, True, 1.0
    return w, pm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", choices=["whisper", "qwen"], default="whisper",
                    help="baseline: Whisper Large-v3 zero-shot (default) or Qwen3-ASR without our adapter")
    ap.add_argument("--share", action="store_true", help="also create a temporary public gradio.live link")
    ap.add_argument("--cpu", action="store_true", help="run on the CPU (no GPU needed, much slower)")
    ap.add_argument("--port", type=int, default=7860)
    ap.add_argument("--no-browser", action="store_true", help="don't open the page automatically")
    a = ap.parse_args()
    dev = "cpu" if a.cpu else "cuda:0"
    dtype = torch.float32 if a.cpu else torch.bfloat16

    print("loading models...", flush=True)
    t0 = time.time()
    w, pm = load_ours(dev, dtype)
    if a.before == "whisper":
        wproc = WhisperProcessor.from_pretrained("openai/whisper-large-v3")
        wmodel = WhisperForConditionalGeneration.from_pretrained(
            "openai/whisper-large-v3", torch_dtype=torch.float32 if a.cpu else torch.float16).to(dev).eval()
    print(f"ready in {time.time() - t0:.0f}s", flush=True)

    def before_whisper(path):
        audio, _ = librosa.load(path, sr=16000)
        feats = wproc(audio, sampling_rate=16000, return_tensors="pt").input_features.to(dev, wmodel.dtype)
        ids = wmodel.generate(feats, language="yue", task="transcribe", num_beams=1, max_new_tokens=225)
        return wproc.batch_decode(ids, skip_special_tokens=True)[0].strip()

    def before_qwen(path):
        with pm.disable_adapter():
            return w.transcribe(audio=[path], language="Cantonese")[0].text

    def transcribe(audio_path):
        if not audio_path:
            return "", "", "Record or pick a clip first."
        with torch.no_grad():
            t = time.time()
            before = before_whisper(audio_path) if a.before == "whisper" else before_qwen(audio_path)
            after = w.transcribe(audio=[audio_path], language="Cantonese")[0].text
        return before, after, f"Both transcripts in {time.time() - t:.1f}s"

    test = {r["id"]: r for r in map(json.loads, open(ROOT / "data/manifests/test.jsonl", encoding="utf-8"))}
    clips = [test[i] for i in BACKUP_IDS if i in test and (ROOT / test[i]["audio"]).exists()]
    before_label = ("Before: Whisper Large-v3, no fine-tuning" if a.before == "whisper"
                    else "Before: Qwen3-ASR, no fine-tuning")

    with gr.Blocks(title="Cantonese-English ASR demo") as demo:
        gr.Markdown("## Cantonese-English code-switching ASR\nSay a sentence that mixes Cantonese and English, "
                    "or pick a backup clip, then press **Transcribe**.")
        audio = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Speech")
        btn = gr.Button("Transcribe", variant="primary", size="lg")
        with gr.Row():
            before = gr.Textbox(label=before_label, lines=3, elem_classes=["out"])
            after = gr.Textbox(label="After: our model, Qwen3-ASR + LoRA fine-tuning", lines=3,
                               elem_classes=["out", "after"])
        status = gr.Markdown()
        if clips:
            gr.Examples(examples=[[str(ROOT / c["audio"])] for c in clips], inputs=[audio],
                        example_labels=[f"{c['id']}: {c['text']}" for c in clips],
                        label="Backup clips (real test set; label = what the speaker read)")
        btn.click(transcribe, inputs=[audio], outputs=[before, after, status])

    demo.launch(server_name="127.0.0.1", server_port=a.port, share=a.share, inbrowser=not a.no_browser, css=CSS)


if __name__ == "__main__":
    main()
