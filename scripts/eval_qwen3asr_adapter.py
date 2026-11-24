"""Transcribe a manifest with Qwen3-ASR plus a trained LoRA adapter, optionally with beam search.
Runs in the qwen-asr env and writes raw transcripts only; score with the main env (score_hyps.py), as for Q1/Q3:

    D:\\conda-envs\\qwen-asr\\python.exe scripts/eval_qwen3asr_adapter.py \\
        --adapter runs/Q3_qwen3asr-1.7b_lora_r128/epoch-2 --name B2_Q3_beam5 --beams 5
    python scripts/score_hyps.py results/B2_Q3_beam5

qwen_asr's transcribe() always calls generate() without decoding options, but the underlying HF generate() falls back
on the thinker's generation_config, so beam search is switched on there. The LoRA layers are injected in place, so
the wrapper's own transcribe() runs with the adapter active (same as the end of train_qwen3asr.py).
"""
import argparse
import json
import time
from pathlib import Path

import torch
from peft import PeftModel
from qwen_asr import Qwen3ASRModel

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen3-ASR-1.7B")
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--manifest", default=str(ROOT / "data/manifests/test.jsonl"))
    ap.add_argument("--language", default="Cantonese")
    ap.add_argument("--beams", type=int, default=1)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    items = [json.loads(l) for l in open(a.manifest, encoding="utf-8")][: a.limit]

    w = Qwen3ASRModel.from_pretrained(a.model, dtype=torch.bfloat16, device_map="cuda:0",
                                      max_inference_batch_size=a.batch_size, max_new_tokens=256)
    PeftModel.from_pretrained(w.model, str(ROOT / a.adapter) if not Path(a.adapter).is_absolute() else a.adapter)
    w.model.eval()
    gc = w.model.thinker.generation_config
    gc.num_beams, gc.do_sample, gc.early_stopping = a.beams, False, True
    if a.beams > 1:
        gc.length_penalty = 1.0

    out = ROOT / "results" / a.name
    out.mkdir(parents=True, exist_ok=True)
    t0, rows = time.time(), []
    with torch.no_grad():
        for i in range(0, len(items), 64):
            chunk = items[i: i + 64]
            res = w.transcribe(audio=[str(ROOT / x["audio"]) for x in chunk], language=a.language)
            rows += [{"id": x["id"], "hyp": r.text} for x, r in zip(chunk, res)]
            print(f"{len(rows)}/{len(items)}  {time.time() - t0:.0f}s", flush=True)
    with open(out / "hyps.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    (out / "run_info.json").write_text(json.dumps(
        {"model": a.model, "adapter": a.adapter, "language": a.language, "manifest": a.manifest, "beams": a.beams,
         "batch_size": a.batch_size, "seconds": round(time.time() - t0, 1), "limit": a.limit}, indent=2),
        encoding="utf-8")


if __name__ == "__main__":
    main()
