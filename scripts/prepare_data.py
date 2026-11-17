"""Build train/dev/test manifests (JSONL) from the extracted MCE dataset.

Layout (verified Nov 2026): data/raw/MCE_Dataset/Audio/<k>_MCE/<k>_<i>.wav (16 kHz mono)
and data/raw/MCE_Dataset/Text/data_<k>.csv, where row i (after the header) is the
transcript of <k>_<i>.wav. Folder k is one speaker. Speaker 85 has a CSV but no audio.

Default split matches the paper: random 9:1 train/test over all clips (seeded).
A dev set (default 10% of train) is carved out for choosing learning rate, rank and epoch.
Use --split speaker for a speaker-disjoint split (a harder, extra check; not the paper's).

    python scripts/prepare_data.py
"""
import argparse
import csv
import io
import json
import random
import re
import sys
from pathlib import Path

import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]


def read_csv_any(path: Path) -> list[list[str]]:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "gb18030", "big5"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError(f"cannot decode {path}")
    rows = list(csv.reader(io.StringIO(text)))[1:]
    return [r for r in rows if r and any(c.strip() for c in r)]


def collect(raw_dir: Path) -> list[dict]:
    audio_dir, text_dir = raw_dir / "Audio", raw_dir / "Text"
    items, skipped = [], []
    for csv_path in sorted(text_dir.glob("data_*.csv"), key=lambda p: int(re.findall(r"\d+", p.stem)[0])):
        spk = re.findall(r"\d+", csv_path.stem)[0]
        folder = audio_dir / f"{spk}_MCE"
        if not folder.is_dir():
            skipped.append(spk)
            continue
        rows = read_csv_any(csv_path)
        for i, row in enumerate(rows, start=1):
            wav = folder / f"{spk}_{i}.wav"
            if not wav.exists():
                skipped.append(f"{spk}_{i}")
                continue
            text = row[1].strip().strip('"').strip() if len(row) > 1 else ""
            if not text:
                skipped.append(f"{spk}_{i}")
                continue
            info = sf.info(str(wav))
            items.append({
                "id": f"{spk}_{i}",
                "speaker": spk,
                "topic": row[0].strip(),
                "audio": wav.relative_to(ROOT).as_posix(),
                "text": text,
                "duration": round(info.frames / info.samplerate, 3),
            })
    if skipped:
        print(f"skipped {len(skipped)} entries (no audio or empty text), e.g. {skipped[:5]}", file=sys.stderr)
    return items


def write(path: Path, items: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for x in items:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    hours = sum(x["duration"] for x in items) / 3600
    print(f"{path.relative_to(ROOT)}: {len(items)} clips, {hours:.2f} h, {len({x['speaker'] for x in items})} speakers")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "data/raw/MCE_Dataset"))
    ap.add_argument("--out", default=str(ROOT / "data/manifests"))
    ap.add_argument("--split", choices=["random", "speaker"], default="random")
    ap.add_argument("--test-frac", type=float, default=0.1)
    ap.add_argument("--dev-frac", type=float, default=0.1, help="fraction of train held out as dev")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    items = collect(Path(args.raw))
    rng = random.Random(args.seed)
    out = Path(args.out)

    if args.split == "random":
        rng.shuffle(items)
        n_test = round(len(items) * args.test_frac)
        test, rest = items[:n_test], items[n_test:]
        n_dev = round(len(rest) * args.dev_frac)
        dev, train = rest[:n_dev], rest[n_dev:]
    else:
        spks = sorted({x["speaker"] for x in items}, key=int)
        rng.shuffle(spks)
        n_test = round(len(spks) * args.test_frac)
        n_dev = round((len(spks) - n_test) * args.dev_frac)
        test_s, dev_s = set(spks[:n_test]), set(spks[n_test:n_test + n_dev])
        test = [x for x in items if x["speaker"] in test_s]
        dev = [x for x in items if x["speaker"] in dev_s]
        train = [x for x in items if x["speaker"] not in test_s | dev_s]
        out = out / "speaker_split"

    write(out / "all.jsonl", sorted(items, key=lambda x: (int(x["speaker"]), int(x["id"].split("_")[1]))))
    write(out / "train.jsonl", train)
    write(out / "dev.jsonl", dev)
    write(out / "test.jsonl", test)
    write(out / "train_full.jsonl", train + dev)  # paper-style 90% train, if ever needed


if __name__ == "__main__":
    main()
