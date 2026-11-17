"""Download and extract the MCE dataset (3.0 GB zip, 3.8 GB extracted) into data/raw/.

    python scripts/download_mce.py

Source: https://github.com/Shelton1013/Whisper_MCE (research use only; never commit or re-upload the audio).
"""
import zipfile
from pathlib import Path

import gdown

ROOT = Path(__file__).resolve().parents[1]
FILE_ID = "1CFgHxTzYBKnIkRVBdCwlJXahZq3Zi87B"


def main():
    raw = ROOT / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    if (raw / "MCE_Dataset" / "Audio").is_dir():
        print("already extracted:", raw / "MCE_Dataset")
        return
    zpath = raw / "mce.zip"
    if not zpath.exists():
        gdown.download(id=FILE_ID, output=str(zpath), quiet=False)
    print("extracting...")
    with zipfile.ZipFile(zpath) as z:
        z.extractall(raw)
    print("done:", raw / "MCE_Dataset", "(you can delete mce.zip to free 3 GB)")


if __name__ == "__main__":
    main()
