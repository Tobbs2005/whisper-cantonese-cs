"""Pick the Qwen3-ASR LoRA learning rate by best dev MER (never test) among Q3 (1e-4), Q8 (5e-5), Q9 (2e-4),
then write it into the ablation configs (Q4-Q7) so they all run at the best rate.

    python scripts/pick_qwen_lr.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ["Q3_qwen3asr-1.7b_lora_r128", "Q8_qwen3asr-1.7b_lora_r128_lr5e-5", "Q9_qwen3asr-1.7b_lora_r128_lr2e-4",
              "Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5"]
TARGETS = ["Q4_qwen3asr-1.7b_lora_r128_mce_cv", "Q5_qwen3asr-0.6b_lora_r128", "Q6_qwen3asr-1.7b_lora_r32",
           "Q7_qwen3asr-1.7b_lora_r128_llm_only"]


def main():
    scores = {}
    for name in CANDIDATES:
        info = ROOT / "results" / name / "run_info.json"
        if not info.exists():
            print(f"skip {name}: no run_info.json")
            continue
        ri = json.loads(info.read_text(encoding="utf-8"))
        h = min(ri["dev_history"], key=lambda h: h["dev_mer"])
        best = h["dev_mer"]
        scores[name] = (best, ri["config"]["learning_rate"], h["epoch"])
        print(f"{name}: lr {ri['config']['learning_rate']}  best dev MER {best}")
    if not scores:
        raise SystemExit("no finished candidates")
    name, (dev, lr, ep) = min(scores.items(), key=lambda kv: kv[1][0])
    print(f"best: {name} (lr {lr}, dev MER {dev}, epoch {ep})")
    # For the queue: "<run name> <best epoch>", so it can run beam search on the winning adapter.
    (ROOT / "results" / "qwen_lr_best.txt").write_text(f"{name} {ep}\n", encoding="utf-8")
    for t in TARGETS:
        p = ROOT / "configs" / f"{t}.yaml"
        text = p.read_text(encoding="utf-8")
        text = re.sub(r"(?m)^learning_rate: .*$", f"learning_rate: {float(lr):.1e}  # picked by pick_qwen_lr.py (best dev MER)", text)
        p.write_text(text, encoding="utf-8")
        print(f"  {t}: learning_rate -> {lr}")


if __name__ == "__main__":
    main()
