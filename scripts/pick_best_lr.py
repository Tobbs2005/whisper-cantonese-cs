"""Pick Medium LoRA's best learning rate (lowest dev MER across R2b, R4, R5) and write it into the R6 configs.

    python scripts/pick_best_lr.py
"""
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ["R2b_medium_lora", "R4_medium_lora_lr5e-5", "R5_medium_lora_lr3e-4"]
TARGETS = ["R6a_medium_lora_r8.yaml", "R6b_medium_lora_r128.yaml"]

best = None
for name in CANDIDATES:
    hist = ROOT / "runs" / name / "log_history.json"
    if not hist.exists():
        continue
    mers = [x["eval_mer"] for x in json.loads(hist.read_text()) if "eval_mer" in x]
    if not mers:
        continue
    lr = yaml.safe_load((ROOT / "runs" / name / "config.json").read_text())["learning_rate"]
    print(f"{name}: best dev MER {min(mers):.2f} at lr {lr}")
    if best is None or min(mers) < best[0]:
        best = (min(mers), float(lr), name)

if best is None:
    raise SystemExit("no finished candidate runs")
print(f"-> using lr {best[1]:g} from {best[2]}")
for t in TARGETS:
    p = ROOT / "configs" / t
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"^learning_rate:.*$", f"learning_rate: {best[1]:g}   # best of R2b/R4/R5 by dev MER ({best[2]})",
               s, flags=re.M)
    p.write_text(s, encoding="utf-8", newline="\n")
