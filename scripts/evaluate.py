"""Transcribe a manifest and score MER.

Zero-shot (R0a / R0b):
    python scripts/evaluate.py --model openai/whisper-small  --name R0a
    python scripts/evaluate.py --model openai/whisper-medium --name R0b
Fine-tuned:
    python scripts/evaluate.py --model runs/R1/best --name R1
    python scripts/evaluate.py --adapter runs/R3/best --name R3
Quick smoke test:  add --limit 32

Writes results/<name>/{metrics.json, predictions.jsonl, worst20.jsonl}.
metrics.json has two MERs:
  mer_paper_style  raw text, punctuation counted, case-sensitive: compare THIS with the paper's numbers
  mer              cleaned (one Chinese script, lowercase, no punctuation): fairer, use for your own analysis
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import read_manifest  # noqa: E402
from src.mer import score  # noqa: E402
from src import modeling  # noqa: E402
from src.modeling import load_for_inference, transcribe  # noqa: E402


def run_eval(model, processor, manifest, out_dir: Path, limit=None, batch_size=16, script="s",
             num_beams=1, extra=None) -> dict:
    items = read_manifest(manifest)[:limit] if limit else read_manifest(manifest)
    t0 = time.time()
    hyps = transcribe(model, processor, items, batch_size=batch_size, num_beams=num_beams)
    return write_results(items, hyps, out_dir, manifest, script,
                         {"num_beams": num_beams, "seconds": round(time.time() - t0, 1), **(extra or {})})


def write_results(items, hyps, out_dir: Path, manifest, script="s", extra=None) -> dict:
    """Score hypotheses against the manifest references and write the result files (any model's output)."""
    refs = [x["text"] for x in items]
    counts = score(refs, hyps, script=script)
    paper = score(refs, hyps, paper=True).summary()
    metrics = {"mer_paper_style": paper["mer"], **counts.summary(),
               "paper_style": {k: v for k, v in paper.items() if k != "utterances"},
               "manifest": str(manifest), "script": script, **(extra or {})}
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for x, h, u in zip(items, hyps, counts.per_utt):
        rows.append({"id": x["id"], "speaker": x["speaker"], "ref": x["text"], "hyp": h, **u,
                     "mer": round(u["errors"] / max(u["ref_tokens"], 1), 4)})
    with open(out_dir / "predictions.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    with open(out_dir / "worst20.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in sorted(rows, key=lambda r: -r["mer"])[:20])
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    return metrics


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="hub id or full checkpoint dir")
    ap.add_argument("--adapter", help="LoRA adapter dir")
    ap.add_argument("--name", required=True)
    ap.add_argument("--manifest", default=str(ROOT / "data/manifests/test.jsonl"))
    ap.add_argument("--limit", type=int)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--num-beams", type=int, default=1)
    ap.add_argument("--script", default="s", choices=["s", "hk", "none"],
                    help="convert ref and hyp to this Chinese script before scoring")
    ap.add_argument("--language", default="zh", help='language token; "yue" only exists in large-v3 models')
    args = ap.parse_args()
    modeling.set_language(args.language)
    if not args.model and not args.adapter:
        ap.error("give --model and/or --adapter")
    model, processor = load_for_inference(args.model, args.adapter)
    run_eval(model, processor, args.manifest, ROOT / "results" / args.name, args.limit, args.batch_size,
             args.script, args.num_beams, extra={"model": args.model, "adapter": args.adapter, "language": args.language})


if __name__ == "__main__":
    main()
