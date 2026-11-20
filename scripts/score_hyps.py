"""Score a results/<name>/hyps.jsonl written by another model's script (e.g. eval_qwen3asr.py) with our MER.

    python scripts/score_hyps.py results/Q1_qwen3asr-1.7b_yue
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.evaluate import write_results  # noqa: E402
from src.data import read_manifest  # noqa: E402

out = Path(sys.argv[1])
info = json.loads((out / "run_info.json").read_text(encoding="utf-8"))
hyps = {r["id"]: r["hyp"] for r in map(json.loads, open(out / "hyps.jsonl", encoding="utf-8"))}
items = [x for x in read_manifest(info["manifest"]) if x["id"] in hyps]
write_results(items, [hyps[x["id"]] for x in items], out, info["manifest"], extra=info)
