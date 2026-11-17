"""Manifest loading, Whisper feature extraction and batching."""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
import torch

from .textnorm import to_script

ROOT = Path(__file__).resolve().parents[1]


def read_manifest(path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def resolve_audio(rel_path: str) -> Path:
    p = Path(rel_path)
    return p if p.is_absolute() else ROOT / p


def load_audio(rel_path: str) -> np.ndarray:
    audio, sr = sf.read(resolve_audio(rel_path), dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    if sr != 16000:
        import librosa  # only needed for non-16k audio (e.g. synthetic data)

        audio = librosa.resample(audio, orig_sr=sr, target_sr=16000)
    return audio


class SpeechDataset(torch.utils.data.Dataset):
    def __init__(self, manifests, processor, label_script="none", max_label_tokens=440):
        if isinstance(manifests, (str, Path)):
            manifests = [manifests]
        self.items = [x for m in manifests for x in read_manifest(m)]
        self.processor = processor
        self.label_script = label_script
        self.max_label_tokens = max_label_tokens

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        item = self.items[i]
        audio = load_audio(item["audio"])
        feats = self.processor.feature_extractor(audio, sampling_rate=16000).input_features[0]
        text = to_script(item["text"], self.label_script)
        labels = self.processor.tokenizer(text).input_ids[: self.max_label_tokens]
        return {"input_features": feats, "labels": labels}


class Collator:
    """Pads features and labels; label padding is -100 so it is ignored in the loss."""

    def __init__(self, processor, decoder_start_token_id):
        self.processor = processor
        self.decoder_start_token_id = decoder_start_token_id

    def __call__(self, batch):
        feats = [{"input_features": b["input_features"]} for b in batch]
        out = self.processor.feature_extractor.pad(feats, return_tensors="pt")
        labels = self.processor.tokenizer.pad([{"input_ids": b["labels"]} for b in batch], return_tensors="pt")
        lab = labels["input_ids"].masked_fill(labels["attention_mask"].ne(1), -100)
        # the model prepends the decoder start token itself, so drop it from labels if present
        if (lab[:, 0] == self.decoder_start_token_id).all():
            lab = lab[:, 1:]
        out["labels"] = lab
        return out
