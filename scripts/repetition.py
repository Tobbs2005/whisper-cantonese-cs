"""Find repetition loops (the model repeating a word or phrase over and over) in saved test transcripts.

    python scripts/repetition.py            # writes results/repetition.md and results/repetition_examples.jsonl

A clip counts as a loop when the transcript repeats some 1 to 8 token phrase at least 4 times in a row and the
reference does not, or when the transcript is more than twice as long as the reference (plus 10 tokens).
Tokens are the clean-MER tokens: Chinese characters and English words, no punctuation.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.textnorm import tokenize  # noqa: E402

RUNS = ["R0a", "R0b", "R1_small_full", "R3_small_lora", "R2_medium_full", "R2b_medium_lora",
        "R4_medium_lora_lr5e-5", "R6a_medium_lora_r8", "R6b_medium_lora_r128", "B1_R6b_beam5",
        "Z3_large-v3_yue", "R11_large-v3_lora_r128", "R11_beam5", "R12_medium_full_specaug",
        "R2_epoch5_last", "Q1_qwen3asr-1.7b_yue", "Q3_qwen3asr-1.7b_lora_r128"]
MIN_REPEATS = 4


def max_run(toks):
    """Longest run of back-to-back repeats of any 1-8 token phrase: (repeats, phrase)."""
    best = (1, [])
    for n in range(1, 9):
        i = 0
        while i + 2 * n <= len(toks):
            k = 1
            while toks[i + k * n: i + (k + 1) * n] == toks[i: i + n]:
                k += 1
            if k > best[0]:
                best = (k, toks[i: i + n])
            i += max(1, (k - 1) * n) if k > 1 else 1
    return best


def is_loop(ref, hyp):
    rt, ht = tokenize(ref), tokenize(hyp)
    reps, phrase = max_run(ht)
    ref_reps, _ = max_run(rt)
    loop = (reps >= MIN_REPEATS and ref_reps < MIN_REPEATS) or len(ht) > 2 * len(rt) + 10
    return loop, reps, " ".join(phrase) if all(len(t) > 1 for t in phrase) else "".join(phrase)


def main():
    lines = ["# Repetition loops in test transcripts (1,405 clips)", "",
             "| Run | Loop clips | Errors in loop clips | Share of all errors | MER (clean) | MER without loop clips |",
             "|---|---|---|---|---|---|"]
    examples = []
    for run in RUNS:
        rows = [json.loads(l) for l in open(ROOT / "results" / run / "predictions.jsonl", encoding="utf-8")]
        err = sum(r["errors"] for r in rows)
        tok = sum(r["ref_tokens"] for r in rows)
        loops = []
        for r in rows:
            loop, reps, phrase = is_loop(r["ref"], r["hyp"])
            if loop:
                loops.append(r)
                examples.append({"run": run, "id": r["id"], "repeats": reps, "phrase": phrase,
                                 "errors": r["errors"], "ins": r["ins"], "ref": r["ref"], "hyp": r["hyp"]})
        le = sum(r["errors"] for r in loops)
        lt = sum(r["ref_tokens"] for r in loops)
        lines.append(f"| {run} | {len(loops)} | {le} | {100 * le / err:.1f}% | {100 * err / tok:.2f} | "
                     f"{100 * (err - le) / (tok - lt):.2f} |")
    (ROOT / "results" / "repetition.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    with open(ROOT / "results" / "repetition_examples.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(e, ensure_ascii=False) + "\n" for e in examples)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
