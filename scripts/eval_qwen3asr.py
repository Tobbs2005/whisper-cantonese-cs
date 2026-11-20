"""Zero-shot Qwen3-ASR on a manifest. Runs in its own env (D:\conda-envs\qwen-asr), writes raw transcripts only:

    D:\conda-envs\qwen-asr\python.exe scripts/eval_qwen3asr.py --name Q1_qwen3asr-1.7b_yue --language Cantonese

Then score them with the main env, same MER code as every Whisper run:

    python scripts/score_hyps.py results/Q1_qwen3asr-1.7b_yue
"""
import argparse
import json
import time
from pathlib import Path

import torch
from qwen_asr import Qwen3ASRModel

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen3-ASR-1.7B")
    ap.add_argument("--name", required=True)
    ap.add_argument("--manifest", default=str(ROOT / "data/manifests/test.jsonl"))
    ap.add_argument("--language", default=None, help='"Cantonese", "Chinese", ... or omit for auto-detect')
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    items = [json.loads(l) for l in open(a.manifest, encoding="utf-8")][: a.limit]
    model = Qwen3ASRModel.from_pretrained(a.model, dtype=torch.bfloat16, device_map="cuda:0",
                                          max_inference_batch_size=a.batch_size, max_new_tokens=256)
    out = ROOT / "results" / a.name
    out.mkdir(parents=True, exist_ok=True)
    t0, rows = time.time(), []
    for i in range(0, len(items), 64):
        chunk = items[i: i + 64]
        res = model.transcribe(audio=[str(ROOT / x["audio"]) for x in chunk], language=a.language)
        rows += [{"id": x["id"], "hyp": r.text, "lang": r.language} for x, r in zip(chunk, res)]
        print(f"{len(rows)}/{len(items)}  {time.time() - t0:.0f}s", flush=True)
    with open(out / "hyps.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    (out / "run_info.json").write_text(json.dumps({"model": a.model, "language": a.language, "manifest": a.manifest,
                                                   "seconds": round(time.time() - t0, 1), "limit": a.limit},
                                                  indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
