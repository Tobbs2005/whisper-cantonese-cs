"""Fill MCE transcripts back into the committed split files.

The MCE dataset is for research use only, so this repository does not redistribute its transcripts: the committed
manifests keep only clip IDs, speakers, topics, audio paths and durations. After downloading MCE yourself
(scripts/download_mce.py), run this once to add the "text" field from the dataset's own CSV files:

    python scripts/restore_text.py                      # every manifest under data/manifests
    python scripts/restore_text.py --check              # report missing clips without writing

Clip <k>_<i> is row i (after the header) of Text/data_<k>.csv, the same rule prepare_data.py uses.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_data import read_csv_any  # noqa: E402


def load_transcripts(raw_dir: Path) -> dict:
    texts = {}
    for csv_path in (raw_dir / "Text").glob("data_*.csv"):
        spk = csv_path.stem.split("_")[1]
        for i, row in enumerate(read_csv_any(csv_path), start=1):
            if len(row) > 1:
                texts[f"{spk}_{i}"] = row[1].strip().strip('"').strip()
    return texts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "data/raw/MCE_Dataset"))
    ap.add_argument("--manifests", default=str(ROOT / "data/manifests"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    texts = load_transcripts(Path(a.raw))
    if not texts:
        sys.exit(f"no transcripts found under {a.raw}/Text: download MCE first (scripts/download_mce.py)")
    for m in sorted(Path(a.manifests).rglob("*.jsonl")):
        rows = [json.loads(l) for l in m.read_text(encoding="utf-8").splitlines() if l.strip()]
        filled = missing = 0
        for r in rows:
            if "MCE_Dataset" not in r.get("audio", "") or "text" in r:
                continue
            if r["id"] in texts:
                r["text"] = texts[r["id"]]
                filled += 1
            else:
                missing += 1
        print(f"{m.relative_to(ROOT) if m.is_relative_to(ROOT) else m}: filled {filled}, missing {missing}")
        if not a.check and filled:
            with open(m, "w", encoding="utf-8", newline="\n") as f:
                f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


if __name__ == "__main__":
    main()
