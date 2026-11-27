# Live demo

`scripts/demo.py` opens a web page: record or upload a sentence, press **Transcribe**, and see two transcripts side by
side:

- **Before:** Whisper Large-v3 zero-shot (Cantonese token, greedy), the baseline from the errors slide.
- **After:** our best model, Qwen3-ASR-1.7B + LoRA (Q10, epoch 2), beam search with 5 beams.

Six real test clips are listed under the recorder as a backup. In all six, Whisper goes wrong and our model is exactly
right; the first four are the errors slide. `--before qwen` swaps the baseline for Qwen3-ASR without our adapter.

## Start it (on the Windows PC)

Double-click `run_demo.bat`, or from a terminal:

```
run_demo.bat              REM local page, opens in the browser (http://127.0.0.1:7860)
run_demo.bat --share      REM also prints a public https://....gradio.live link, valid while it runs (up to 72 h)
```

Loading takes about 10 to 30 s and about 8 GB of GPU memory (both models). Each sentence takes about 3 s.
Close the window (or Ctrl+C) to stop it and free the GPU. `run_demo.bat` sets `HF_HUB_OFFLINE=1`, so it only uses
model files already in `D:\hf_home` (`--share` still needs the internet for the public link).

## Presenting from a Mac

The models run on the PC's NVIDIA GPU. The Mac only needs a browser:

1. Before leaving home, on the PC: turn off sleep (Settings > System > Power > Sleep: Never), make sure no training
   job is running, then start `run_demo.bat --share`.
2. Copy the `https://....gradio.live` link it prints and open it on the Mac. The Mac's microphone records in the
   browser (allow mic access); the PC transcribes and sends the text back.
3. The link stays valid while `run_demo.bat` keeps running (up to 72 h). If the PC restarts, the link dies and a new
   one is needed, so keep a fallback.

Needs: the PC on and online at home, internet at the venue (Wi-Fi or a phone hotspot).

Running the models on the Mac itself is possible but untested: it needs an Apple Silicon Mac with 16 GB+ memory, the
qwen-asr environment, about 8 GB of model files copied over, and a change to `demo.py` to use Apple's `mps` device.
Expect a few seconds per sentence. Only worth it if the venue's internet is unreliable; test it days before.

## Fallback (always have one)

Record a short screen video of the demo working at home (on the PC: Win+Alt+R records the current window with Xbox
Game Bar; on the Mac: Cmd+Shift+5). If the link or the mic fails, play the video.

## Checklist the day before

- [ ] `run_demo.bat --share` starts and a backup clip transcribes in both boxes
- [ ] The gradio.live link opens on the Mac, and the Mac mic works in it with your own voice
- [ ] Tested on the venue's Wi-Fi or your phone hotspot
- [ ] Screen recording saved on the Mac as a fallback
- [ ] PC sleep turned off; no training queued during the talk
