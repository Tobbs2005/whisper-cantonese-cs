"""Check that every clip in the manifests exists on disk. Exits 1 if any are missing.

    python scripts/check_manifests.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import read_manifest, resolve_audio  # noqa: E402

missing = 0
for name in ("train", "dev", "test"):
    items = read_manifest(ROOT / "data" / "manifests" / f"{name}.jsonl")
    bad = [x["audio"] for x in items if not resolve_audio(x["audio"]).exists()]
    missing += len(bad)
    print(f"{name}: {len(items)} clips, {len(bad)} missing {bad[:3] if bad else ''}")
sys.exit(1 if missing else 0)
