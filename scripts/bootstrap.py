"""Bootstrap 95% confidence intervals for test MER, and paired tests for differences between runs.

    python scripts/bootstrap.py                 # writes results/bootstrap.md and results/bootstrap.json

How it works: re-draw the 1,405 test clips with replacement (same size, some clips twice, some not at all),
recompute MER, repeat 10,000 times. The middle 95% of those MERs is the interval. For a difference between two
runs, the SAME draw is used for both (paired), so clip difficulty cancels out. If the 95% interval of the
difference excludes 0, the gap is unlikely to be luck of which clips ended up in the test set.

Clips from one speaker are correlated, so a second version re-draws whole speakers instead of clips. It gives
wider, more cautious intervals; both are reported.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.mer import score  # noqa: E402

N_BOOT, SEED = 10_000, 0
RUNS = ["R0a", "R0b", "R1_small_full", "R3_small_lora", "R2_medium_full", "R2b_medium_lora",
        "R4_medium_lora_lr5e-5", "R6a_medium_lora_r8", "R6b_medium_lora_r128", "B1_R6b_beam5",
        "Z3_large-v3_yue", "R11_large-v3_lora_r128", "R11_beam5", "R12_medium_full_specaug",
        "R2_epoch5_last", "Q1_qwen3asr-1.7b_yue", "Q3_qwen3asr-1.7b_lora_r128", "P1_paper_small_released",
        "R14_small_paper_recipe", "R15_medium_paper_recipe", "R16_small_paper_recipe_mce_cv",
        "R14s2_small_paper_recipe_seed2", "B2_Q3_greedy_bs8", "B3_Q3_beam5",
        "R15s2_medium_paper_recipe_seed2", "Q8_qwen3asr-1.7b_lora_r128_lr5e-5", "Q9_qwen3asr-1.7b_lora_r128_lr2e-4",
        "Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5", "Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5_beam5",
        "Q4_qwen3asr-1.7b_lora_r128_mce_cv", "Q1s_qwen3asr-0.6b_yue", "Q5_qwen3asr-0.6b_lora_r128",
        "Q6_qwen3asr-1.7b_lora_r32", "Q7_qwen3asr-1.7b_lora_r128_llm_only"]
Q10, Q10B = "Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5", "Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5_beam5"
PAIRS = [  # (a, b, question): a positive difference a - b means b is better
    ("R1_small_full", "R2_medium_full", "Medium beats Small (both full fine-tune)? The paper's comparison"),
    ("R3_small_lora", "R2b_medium_lora", "Medium beats Small (both LoRA r32)?"),
    ("R1_small_full", "R3_small_lora", "Small: full fine-tune vs LoRA"),
    ("R2_medium_full", "R2b_medium_lora", "Medium: LoRA r32 beats full fine-tune?"),
    ("R2_medium_full", "R6b_medium_lora_r128", "Medium: LoRA r128 beats full fine-tune?"),
    ("R2b_medium_lora", "R6b_medium_lora_r128", "Rank 128 beats rank 32?"),
    ("R6a_medium_lora_r8", "R2b_medium_lora", "Rank 32 beats rank 8?"),
    ("R4_medium_lora_lr5e-5", "R2b_medium_lora", "LR 1e-4 beats LR 5e-5?"),
    ("R6b_medium_lora_r128", "B1_R6b_beam5", "Beam search beats greedy (R6b)?"),
    ("R6b_medium_lora_r128", "R11_large-v3_lora_r128", "Large-v3 beats Medium (both LoRA r128, greedy)?"),
    ("B1_R6b_beam5", "R11_beam5", "Large-v3 beats Medium (both LoRA r128, beam 5)?"),
    ("R11_large-v3_lora_r128", "R11_beam5", "Beam search beats greedy (R11)?"),
    ("R2_medium_full", "R12_medium_full_specaug", "SpecAugment helps Medium full fine-tune?"),
    ("R2_epoch5_last", "R2_medium_full", "Picking the best epoch on dev beats taking the last (R2)?"),
    ("Q1_qwen3asr-1.7b_yue", "Q3_qwen3asr-1.7b_lora_r128", "Fine-tuning helps Qwen3-ASR?"),
    ("R11_large-v3_lora_r128", "Q3_qwen3asr-1.7b_lora_r128", "Qwen3-ASR LoRA beats Large-v3 LoRA (both greedy)?"),
    ("R11_beam5", "Q3_qwen3asr-1.7b_lora_r128", "Qwen3-ASR LoRA (greedy) beats Large-v3 LoRA (beam 5)?"),
    ("R1_small_full", "R14_small_paper_recipe", "Paper's recipe (LR 1e-4, 1000 steps x 64) beats ours for Small (LR 1e-5)?"),
    ("R2_medium_full", "R14_small_paper_recipe", "Small on the paper's recipe beats our Medium full fine-tune?"),
    ("R14_small_paper_recipe", "R15_medium_paper_recipe", "Medium beats Small on the paper's recipe?"),
    ("R2_medium_full", "R15_medium_paper_recipe", "Paper's recipe beats ours for Medium (LR 1e-4 vs 1e-5)?"),
    ("R15_medium_paper_recipe", "Q3_qwen3asr-1.7b_lora_r128", "Q3 still beats Medium on the paper's recipe?"),
    ("R14_small_paper_recipe", "R16_small_paper_recipe_mce_cv", "Adding Common Voice train+dev helps Small on MCE test?"),
    ("R14_small_paper_recipe", "R14s2_small_paper_recipe_seed2", "Seed variation: Small, paper recipe, seed 1 vs seed 2"),
    ("B2_Q3_greedy_bs8", "B3_Q3_beam5", "Beam search beats greedy (Q3, same batch size)?"),
    ("R11_beam5", "B3_Q3_beam5", "Q3 beam 5 beats Large-v3 LoRA beam 5?"),
    ("Q3_qwen3asr-1.7b_lora_r128", "P1_paper_small_released", "Paper's released Small beats Q3 (likely trained on our test clips)?"),
    ("R15_medium_paper_recipe", "R15s2_medium_paper_recipe_seed2", "Seed variation: Medium, paper recipe, seed 1 vs seed 2"),
    ("Q9_qwen3asr-1.7b_lora_r128_lr2e-4", "Q3_qwen3asr-1.7b_lora_r128", "Qwen LR 1e-4 beats 2e-4?"),
    ("Q3_qwen3asr-1.7b_lora_r128", "Q8_qwen3asr-1.7b_lora_r128_lr5e-5", "Qwen LR 5e-5 beats 1e-4?"),
    ("Q8_qwen3asr-1.7b_lora_r128_lr5e-5", Q10, "Qwen LR 2.5e-5 beats 5e-5?"),
    ("Q3_qwen3asr-1.7b_lora_r128", Q10, "Qwen LR 2.5e-5 (picked on dev) beats 1e-4?"),
    (Q10, Q10B, "Beam search beats greedy (Q10)?"),
    ("B3_Q3_beam5", Q10B, "Q10 beam 5 beats Q3 beam 5 (new best vs old best)?"),
    ("R11_beam5", Q10B, "Q10 beam 5 beats Large-v3 LoRA beam 5 (best Qwen vs best Whisper)?"),
    (Q10, "Q4_qwen3asr-1.7b_lora_r128_mce_cv", "Adding Common Voice train+dev helps Qwen on MCE test?"),
    ("Q5_qwen3asr-0.6b_lora_r128", Q10, "Qwen 1.7B beats 0.6B (both LoRA r128)?"),
    ("Q1s_qwen3asr-0.6b_yue", "Q1_qwen3asr-1.7b_yue", "Qwen 1.7B beats 0.6B (both zero-shot)?"),
    ("Q1s_qwen3asr-0.6b_yue", "Q5_qwen3asr-0.6b_lora_r128", "Fine-tuning helps Qwen 0.6B?"),
    ("Q6_qwen3asr-1.7b_lora_r32", Q10, "Qwen LoRA rank 128 beats rank 32?"),
    ("Q7_qwen3asr-1.7b_lora_r128_llm_only", Q10, "Adapting the audio encoder too beats LLM-only LoRA?"),
    ("R14s2_small_paper_recipe_seed2", "R15s2_medium_paper_recipe_seed2", "Medium beats Small on the paper's recipe (seed 2)?"),
    ("Q1_qwen3asr-1.7b_yue", Q10, "Fine-tuning helps Qwen 1.7B (Q10)?"),
    ("R11_large-v3_lora_r128", Q10, "Q10 beats Large-v3 LoRA (both greedy)?"),
    ("R15_medium_paper_recipe", Q10, "Q10 beats the best full fine-tuned Whisper (Medium, paper recipe)?"),
]


def per_clip(run):
    rows = [json.loads(l) for l in open(ROOT / "results" / run / "predictions.jsonl", encoding="utf-8")]
    rows.sort(key=lambda r: r["id"])
    paper = score([r["ref"] for r in rows], [r["hyp"] for r in rows], paper=True).per_utt
    return {"ids": [r["id"] for r in rows], "spk": [r["speaker"] for r in rows],
            "clean": np.array([[r["errors"], r["ref_tokens"]] for r in rows], float),
            "paper": np.array([[u["errors"], u["ref_tokens"]] for u in paper], float)}


def mer(a, idx):  # a: (clips, 2) errors/tokens; idx: (boot, k) clip or speaker indices
    return 100 * a[idx, 0].sum(1) / a[idx, 1].sum(1)


def main():
    data = {r: per_clip(r) for r in RUNS}
    ids = data[RUNS[0]]["ids"]
    assert all(d["ids"] == ids for d in data.values()), "runs scored different clips"
    rng = np.random.default_rng(SEED)
    n = len(ids)
    clip_idx = rng.integers(0, n, (N_BOOT, n))

    spk = data[RUNS[0]]["spk"]
    speakers = sorted(set(spk))
    by_spk = {s: [] for s in speakers}
    for i, s in enumerate(spk):
        by_spk[s].append(i)
    spk_draw = rng.integers(0, len(speakers), (N_BOOT, len(speakers)))

    def spk_sum(a):  # per-speaker totals, then resample speakers
        tot = np.array([a[by_spk[s]].sum(0) for s in speakers])
        return tot

    out = {"n_clips": n, "n_speakers": len(speakers), "n_boot": N_BOOT, "runs": {}, "pairs": []}
    for r, d in data.items():
        out["runs"][r] = {}
        for kind in ("clean", "paper"):
            a = d[kind]
            point = 100 * a[:, 0].sum() / a[:, 1].sum()
            lo, hi = np.percentile(mer(a, clip_idx), [2.5, 97.5])
            slo, shi = np.percentile(mer(spk_sum(a), spk_draw), [2.5, 97.5])
            out["runs"][r][kind] = {"mer": round(point, 2), "ci": [round(lo, 2), round(hi, 2)],
                                    "ci_speaker": [round(slo, 2), round(shi, 2)]}
    for a_run, b_run, q in PAIRS:
        row = {"a": a_run, "b": b_run, "question": q}
        for kind in ("clean", "paper"):
            A, B = data[a_run][kind], data[b_run][kind]
            diff = mer(A, clip_idx) - mer(B, clip_idx)
            sdiff = mer(spk_sum(A), spk_draw) - mer(spk_sum(B), spk_draw)
            point = 100 * (A[:, 0].sum() / A[:, 1].sum() - B[:, 0].sum() / B[:, 1].sum())
            row[kind] = {"diff": round(point, 2),
                         "ci": [round(float(x), 2) for x in np.percentile(diff, [2.5, 97.5])],
                         "ci_speaker": [round(float(x), 2) for x in np.percentile(sdiff, [2.5, 97.5])],
                         "p_b_not_better": round(float((diff <= 0).mean()), 4)}
        out["pairs"].append(row)

    (ROOT / "results" / "bootstrap.json").write_text(json.dumps(out, indent=2), encoding="utf-8", newline="\n")

    fmt = lambda c: f"{c[0]:.2f} to {c[1]:.2f}"  # noqa: E731
    lines = [f"# Bootstrap 95% confidence intervals (test set: {n} clips, {len(speakers)} speakers, {N_BOOT:,} draws)",
             "", "## Each run", "",
             "| Run | Clean MER | 95% CI (clips) | 95% CI (speakers) | Paper-style MER | 95% CI (clips) | 95% CI (speakers) |",
             "|---|---|---|---|---|---|---|"]
    for r, v in out["runs"].items():
        c, p = v["clean"], v["paper"]
        lines.append(f"| {r} | {c['mer']:.2f} | {fmt(c['ci'])} | {fmt(c['ci_speaker'])} | "
                     f"{p['mer']:.2f} | {fmt(p['ci'])} | {fmt(p['ci_speaker'])} |")
    lines += ["", "## Differences (A minus B; positive means B is better)", "",
              "| Question | A | B | Clean diff | 95% CI (clips) | 95% CI (speakers) | Paper-style diff | 95% CI (clips) | 95% CI (speakers) |",
              "|---|---|---|---|---|---|---|---|---|"]
    for row in out["pairs"]:
        c, p = row["clean"], row["paper"]
        lines.append(f"| {row['question']} | {row['a']} | {row['b']} | {c['diff']:+.2f} | {fmt(c['ci'])} | "
                     f"{fmt(c['ci_speaker'])} | {p['diff']:+.2f} | {fmt(p['ci'])} | {fmt(p['ci_speaker'])} |")
    (ROOT / "results" / "bootstrap.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
