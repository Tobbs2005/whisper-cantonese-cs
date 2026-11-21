"""Score every saved checkpoint of a run on one or more manifests.

Used to replicate the paper's checkpoint selection: their released Small was picked by its score on
Common Voice zh-HK test, so we score each of our checkpoints there too and compare that pick with the
one chosen on our MCE dev set.

    python scripts/score_checkpoints.py R16_small_paper_recipe_mce_cv \
        cv=data/manifests/cv_zhHK/test_sample.jsonl mce=data/manifests/test.jsonl

Writes results/<run>_ckpt<step>_<tag>/ for each checkpoint and tag (skips ones already scored), then
results/<run>/checkpoint_scores.json with every score.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROC_FILES = ["tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt", "special_tokens_map.json",
              "added_tokens.json", "normalizer.json", "preprocessor_config.json", "generation_config.json"]


def main():
    run, specs = sys.argv[1], sys.argv[2:]
    tags = dict(s.split("=", 1) for s in specs)
    rdir = ROOT / "runs" / run
    ckpts = sorted(rdir.glob("checkpoint-*"), key=lambda p: int(p.name.split("-")[1]))
    best = rdir / "best"
    scores = []
    for c in ckpts:
        for f in PROC_FILES:  # Trainer checkpoints lack the tokenizer; copy it from best/
            if (best / f).exists() and not (c / f).exists():
                shutil.copy(best / f, c / f)
        step = int(c.name.split("-")[1])
        row = {"step": step}
        for tag, manifest in tags.items():
            name = f"{run}_ckpt{step}_{tag}"
            out = ROOT / "results" / name / "metrics.json"
            if not out.exists():
                subprocess.run([sys.executable, str(ROOT / "scripts/evaluate.py"), "--model", str(c),
                                "--name", name, "--manifest", str(ROOT / manifest)], check=True)
            m = json.loads(out.read_text(encoding="utf-8"))
            row[f"{tag}_mer"] = m["mer"]
            row[f"{tag}_mer_paper_style"] = m["mer_paper_style"]
        scores.append(row)
        print(row, flush=True)
    dst = ROOT / "results" / run / "checkpoint_scores.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(scores, indent=2), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
