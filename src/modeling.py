"""Loading Whisper (base, full fine-tune checkpoint, or LoRA adapter) and batched transcription."""
import json
from pathlib import Path

import torch
from transformers import WhisperForConditionalGeneration, WhisperProcessor

from .data import load_audio

LANGUAGE = "zh"  # Small/Medium have no Cantonese ("yue") token; it only exists from large-v3 on
TASK = "transcribe"


def set_language(lang: str):
    """Switch the language token for every later load/generate call (e.g. "yue" for large-v3 models)."""
    global LANGUAGE
    LANGUAGE = lang


def device() -> str:
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def set_generation_defaults(model):
    gc = model.generation_config
    gc.language = LANGUAGE
    gc.task = TASK
    gc.forced_decoder_ids = None
    model.config.forced_decoder_ids = None
    return model


def load_processor(base_model: str) -> WhisperProcessor:
    return WhisperProcessor.from_pretrained(base_model, language=LANGUAGE, task=TASK)


def load_for_inference(model_path: str, adapter: str | None = None, dtype=None):
    """model_path: hub id (openai/whisper-small) or a saved full checkpoint dir.
    adapter: optional LoRA adapter dir; its base model is read from adapter_config.json if model_path is None."""
    if adapter and not model_path:
        model_path = json.loads((Path(adapter) / "adapter_config.json").read_text())["base_model_name_or_path"]
    dev = device()
    if dtype is None:
        dtype = torch.float16 if dev == "cuda" else torch.float32
    model = WhisperForConditionalGeneration.from_pretrained(model_path, torch_dtype=dtype)
    if adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter).merge_and_unload()
    try:
        processor = WhisperProcessor.from_pretrained(adapter or model_path, language=LANGUAGE, task=TASK)
    except Exception:
        processor = load_processor(model_path)
    set_generation_defaults(model)
    return model.to(dev).eval(), processor


@torch.no_grad()
def transcribe(model, processor, items: list[dict], batch_size: int = 16, max_new_tokens: int = 225,
               num_beams: int = 1, progress: bool = True) -> list[str]:
    dev = next(model.parameters()).device
    dtype = next(model.parameters()).dtype
    hyps = []
    it = range(0, len(items), batch_size)
    if progress:
        from tqdm import tqdm

        it = tqdm(it, desc="transcribing", unit="batch")
    for s in it:
        batch = items[s:s + batch_size]
        audios = [load_audio(x["audio"]) for x in batch]
        feats = processor.feature_extractor(audios, sampling_rate=16000, return_tensors="pt").input_features
        out = model.generate(feats.to(dev, dtype), language=LANGUAGE, task=TASK,
                             max_new_tokens=max_new_tokens, num_beams=num_beams)
        hyps.extend(processor.batch_decode(out, skip_special_tokens=True))
    return hyps
