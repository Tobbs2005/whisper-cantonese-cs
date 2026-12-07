"""Backend for the web demo: the page is hosted on Vercel, the models run on this PC.

Start it in the qwen-asr env, then expose it with a tunnel (see web/README.md):

    D:\\conda-envs\\qwen-asr\\python.exe scripts/demo_api.py            # http://127.0.0.1:8000
    cloudflared tunnel --url http://127.0.0.1:8000                     # prints a public https://...trycloudflare.com

Same models and decoding as scripts/demo.py:
  before = Whisper Large-v3 zero-shot with the Cantonese token, greedy (Z3 in the paper)
  after  = Qwen3-ASR-1.7B + our LoRA (Q10, epoch 2), beam search with 5 beams

Endpoints:
  GET  /api/health           -> {"ok": true}
  GET  /api/clips            -> backup clips [{id, text}] (read from the local manifest, never stored in the repo)
  GET  /api/clips/{id}.wav   -> audio of a backup clip
  POST /api/transcribe       -> body: a 16 kHz mono WAV (the page converts the recording); returns both transcripts
  POST /api/transcribe/{id}  -> transcribe a backup clip already on this PC
"""
import argparse
import io
import json
import threading
import time
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
import torch
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from starlette.concurrency import run_in_threadpool
from transformers import WhisperForConditionalGeneration, WhisperProcessor

from demo import BACKUP_IDS, ROOT, load_ours

WEB_CLIPS = BACKUP_IDS[:3]  # the clips where Whisper also fails when the sentence is re-spoken live

SR = 16000
MAX_SECONDS = 30      # Whisper only hears the first 30 s anyway
MAX_BYTES = 8 << 20   # 8 MB is far more than 30 s of 16 kHz WAV


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    dev = "cuda:0"

    print("loading models...", flush=True)
    t0 = time.time()
    w, _ = load_ours(dev, torch.bfloat16)
    wproc = WhisperProcessor.from_pretrained("openai/whisper-large-v3")
    wmodel = WhisperForConditionalGeneration.from_pretrained(
        "openai/whisper-large-v3", torch_dtype=torch.float16).to(dev).eval()
    print(f"ready in {time.time() - t0:.0f}s", flush=True)

    test = {r["id"]: r for r in map(json.loads, open(ROOT / "data/manifests/test.jsonl", encoding="utf-8"))}
    clips = {i: test[i] for i in WEB_CLIPS if i in test and (ROOT / test[i]["audio"]).exists()}
    gpu = threading.Lock()  # one request on the GPU at a time

    def run(audio):
        audio = audio[: MAX_SECONDS * SR]
        with gpu, torch.no_grad():
            t = time.time()
            feats = wproc(audio, sampling_rate=SR, return_tensors="pt").input_features.to(dev, wmodel.dtype)
            ids = wmodel.generate(feats, language="yue", task="transcribe", num_beams=1, max_new_tokens=225)
            before = wproc.batch_decode(ids, skip_special_tokens=True)[0].strip()
            after = w.transcribe(audio=[(audio, SR)], language="Cantonese")[0].text
            secs = time.time() - t
        return {"before": before, "after": after, "seconds": round(secs, 1)}

    app = FastAPI()
    # The page lives on another domain (Vercel), so the browser needs CORS. Only GET/POST, no cookies.
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST"], allow_headers=["*"])

    @app.get("/api/health")
    def health():
        return {"ok": True}

    @app.get("/api/clips")
    def list_clips():
        return [{"id": i, "text": c["text"]} for i, c in clips.items()]

    @app.get("/api/clips/{cid}.wav")
    def clip_audio(cid: str):
        if cid not in clips:
            raise HTTPException(404)
        return FileResponse(ROOT / clips[cid]["audio"], media_type="audio/wav")

    @app.post("/api/transcribe/{cid}")
    def transcribe_clip(cid: str):
        if cid not in clips:
            raise HTTPException(404)
        audio, _ = librosa.load(ROOT / clips[cid]["audio"], sr=SR)
        return run(audio)

    @app.post("/api/transcribe")
    async def transcribe(req: Request):
        body = await req.body()
        if not body or len(body) > MAX_BYTES:
            raise HTTPException(413, "send a WAV under 8 MB")
        try:
            audio, sr = sf.read(io.BytesIO(body), dtype="float32", always_2d=True)
        except Exception:
            raise HTTPException(400, "could not read the audio as WAV")
        audio = audio.mean(axis=1)
        if sr != SR:
            audio = librosa.resample(audio, orig_sr=sr, target_sr=SR)
        if len(audio) < SR // 4:
            raise HTTPException(400, "recording is too short")
        return await run_in_threadpool(run, np.ascontiguousarray(audio))  # keep the server responsive

    uvicorn.run(app, host="127.0.0.1", port=a.port)


if __name__ == "__main__":
    main()
