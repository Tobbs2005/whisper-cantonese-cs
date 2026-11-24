"""Reference-quirk check: does a model reproduce reference tokens that unseen models cannot guess?

MCE test sentences never occur in our training data, so a model that has not heard a clip can only
produce a reference token by recognising it from the audio. Some reference tokens are "quirks" (typos,
simplified characters inside traditional text, Mandarin-style words) that no unseen model produces.
A model that reproduces many of them has likely been trained on those exact clips.

Method
  * Tokens: raw script kept (so 没 vs 沒 counts), lowercased, punctuation dropped.
  * Panel: our fine-tuned models, all trained on our own split (none heard a test clip; test speakers are seen).
  * Hard token: a reference position that every panel model gets wrong (from a Levenshtein alignment).
  * Hit rate: share of hard tokens a model gets right.
  * Calibration: leave-one-out. For each panel model, define hard tokens from the OTHER panel models and
    measure its hit rate. This shows what an unseen model scores.
  * Hard tokens are split into "speaker habit" (the token appears in another reference by the same
    speaker) and "clip-unique" (it does not), since a random split could teach speaker habits without
    the exact clip.

    python scripts/quirk_check.py
Writes results/quirk_check.json and results/quirk_check.md.
"""
import json
import random
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.textnorm import tokenize_paper  # noqa: E402

PANEL = ["R1_small_full", "R2_medium_full", "R12_medium_full_specaug", "R6b_medium_lora_r128",
         "R11_large-v3_lora_r128", "R15_medium_paper_recipe", "Q3_qwen3asr-1.7b_lora_r128"]
TESTED = ["R14_small_paper_recipe", "P1_paper_small_released"]


def toks(s):
    return [t.lower() for t in tokenize_paper(s) if not all(unicodedata.category(c).startswith("P") for c in t)]


def matched_ref_positions(ref, hyp):
    """Indices of ref tokens aligned to an identical hyp token in a minimum-edit alignment."""
    n, m = len(ref), len(hyp)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]))
    out, i, j = set(), n, m
    while i > 0 and j > 0:
        if ref[i - 1] == hyp[j - 1] and d[i][j] == d[i - 1][j - 1]:
            out.add(i - 1); i -= 1; j -= 1
        elif d[i][j] == d[i - 1][j - 1] + 1:
            i -= 1; j -= 1
        elif d[i][j] == d[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return out


def align_map(ref, hyp):
    """ref position -> aligned hyp token (substitution or match) in a minimum-edit alignment."""
    n, m = len(ref), len(hyp)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]))
    out, i, j = {}, n, m
    while i > 0 and j > 0:
        if d[i][j] == d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            out[i - 1] = hyp[j - 1]; i -= 1; j -= 1
        elif d[i][j] == d[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return out


def load(run):
    return {r["id"]: r for r in map(json.loads, open(ROOT / "results" / run / "predictions.jsonl", encoding="utf-8"))}


def main():
    runs = {r: load(r) for r in PANEL + TESTED}
    ids = sorted(runs[PANEL[0]])
    refs = {i: toks(runs[PANEL[0]][i]["ref"]) for i in ids}
    spk = {i: runs[PANEL[0]][i]["speaker"] for i in ids}
    hit = {r: {i: matched_ref_positions(refs[i], toks(runs[r][i]["hyp"])) for i in ids} for r in runs}

    # Tokens used by each speaker in OTHER clips (all MCE references, any split).
    all_refs = [json.loads(l) for l in open(ROOT / "data/manifests/all.jsonl", encoding="utf-8")]
    spk_clip_toks = defaultdict(dict)
    for r in all_refs:
        spk_clip_toks[r["speaker"]][r["id"]] = set(toks(r["text"]))

    def habit(i, tok):
        return any(tok in ts for cid, ts in spk_clip_toks[spk[i]].items() if cid != i)

    def hard_positions(panel):
        out = []
        for i in ids:
            for p in range(len(refs[i])):
                if all(p not in hit[m][i] for m in panel):
                    out.append((i, p))
        return out

    def rate(model, hard):
        rows = {"all": [], "habit": [], "unique": []}
        for i, p in hard:
            h = p in hit[model][i]
            rows["all"].append(h)
            rows["habit" if habit(i, refs[i][p]) else "unique"].append(h)
        return {k: {"n": len(v), "hits": sum(v), "rate": round(100 * sum(v) / len(v), 1) if v else None}
                for k, v in rows.items()}

    def boot_ci(model, hard, key="all", B=2000):
        """Speaker-level bootstrap CI for a hit rate."""
        by_spk = defaultdict(list)
        for i, p in hard:
            if key != "all" and (("habit" if habit(i, refs[i][p]) else "unique") != key):
                continue
            by_spk[spk[i]].append(p in hit[model][i])
        spks, rng, vals = list(by_spk), random.Random(0), []
        for _ in range(B):
            s = [x for k in (rng.choice(spks) for _ in spks) for x in by_spk[k]]
            vals.append(100 * sum(s) / len(s) if s else 0)
        vals.sort()
        return [round(vals[int(0.025 * B)], 1), round(vals[int(0.975 * B)], 1)]

    res = {"panel": PANEL, "loo": {}, "tested": {}}
    for m in PANEL:  # leave-one-out calibration
        res["loo"][m] = rate(m, hard_positions([x for x in PANEL if x != m]))
    hard = hard_positions(PANEL)
    for m in TESTED:
        r = rate(m, hard)
        r["ci_all"] = boot_ci(m, hard)
        r["ci_unique"] = boot_ci(m, hard, "unique")
        res["tested"][m] = r

    # Examples: clip-unique hard tokens P1 reproduces.
    ex = []
    for i, p in hard:
        if p in hit["P1_paper_small_released"][i] and not habit(i, refs[i][p]):
            ex.append({"id": i, "token": refs[i][p], "ref": runs["P1_paper_small_released"][i]["ref"],
                       "P1": runs["P1_paper_small_released"][i]["hyp"], "Q3": runs["Q3_qwen3asr-1.7b_lora_r128"][i]["hyp"],
                       "R14": runs["R14_small_paper_recipe"][i]["hyp"]})
    res["examples"] = ex[:40]

    # Consensus test: positions where strong unseen models all agree on the SAME token, which differs from
    # the reference (usually the speaker said something other than the written prompt). Producing the
    # reference token there means writing the prompt text rather than what was said.
    strong = ["R11_large-v3_lora_r128", "R15_medium_paper_recipe", "Q3_qwen3asr-1.7b_lora_r128", "R2_medium_full"]
    cons = {m: {"ref": 0, "consensus": 0} for m in TESTED}
    n_cons = 0
    for i in ids:
        maps = [align_map(refs[i], toks(runs[m][i]["hyp"])) for m in strong]
        tmaps = {m: align_map(refs[i], toks(runs[m][i]["hyp"])) for m in TESTED}
        for p, t in enumerate(refs[i]):
            alts = [mp.get(p) for mp in maps]
            if alts[0] and alts[0] != t and all(a == alts[0] for a in alts):
                n_cons += 1
                for m in TESTED:
                    cons[m]["ref"] += tmaps[m].get(p) == t
                    cons[m]["consensus"] += tmaps[m].get(p) == alts[0]
    res["consensus"] = {"n": n_cons, "strong_panel": strong, **cons}
    res["exact_match_pct"] = {m: round(100 * sum(refs[i] == toks(runs[m][i]["hyp"]) for i in ids) / len(ids), 1)
                              for m in runs}
    res["n_hard"] = len(hard)
    (ROOT / "results/quirk_check.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    L = ["# Reference-quirk check", "",
         f"Hard tokens: {len(hard)} reference tokens that all {len(PANEL)} panel models get wrong.", "",
         "## Leave-one-out calibration (models that never heard the test clips)", "",
         "| Model | hard tokens | hit rate % | clip-unique hit rate % |", "|---|---|---|---|"]
    for m, r in res["loo"].items():
        L.append(f"| {m} | {r['all']['n']} | {r['all']['rate']} | {r['unique']['rate']} |")
    L += ["", "## Tested models (hard tokens from the full panel)", "",
          "| Model | hit rate % (95% CI, speakers) | speaker-habit hit % | clip-unique hit % (95% CI) |",
          "|---|---|---|---|"]
    for m, r in res["tested"].items():
        L.append(f"| {m} | {r['all']['rate']} ({r['ci_all'][0]} to {r['ci_all'][1]}) | {r['habit']['rate']} "
                 f"(n={r['habit']['n']}) | {r['unique']['rate']} ({r['ci_unique'][0]} to {r['ci_unique'][1]}, n={r['unique']['n']}) |")
    c = res["consensus"]
    L += ["", f"## Consensus test ({c['n']} positions where {len(strong)} strong unseen models agree on a token "
              "that differs from the reference)", "",
          "| Model | writes the reference token % | writes the consensus token % |", "|---|---|---|"]
    for m in TESTED:
        L.append(f"| {m} | {round(100 * c[m]['ref'] / c['n'], 1)} | {round(100 * c[m]['consensus'] / c['n'], 1)} |")
    L += ["", "## Exact-match rate % (whole utterance, this tokenisation)", "",
          "| Model | exact match % |", "|---|---|"]
    L += [f"| {m} | {v} |" for m, v in res["exact_match_pct"].items()]
    L += ["", "## Examples: clip-unique hard tokens the released Small reproduces", ""]
    for e in ex[:15]:
        L += [f"- `{e['id']}` token **{e['token']}**", f"  - ref: {e['ref']}", f"  - P1:  {e['P1']}",
              f"  - R14: {e['R14']}", f"  - Q3:  {e['Q3']}"]
    (ROOT / "results/quirk_check.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:40]))


if __name__ == "__main__":
    main()
