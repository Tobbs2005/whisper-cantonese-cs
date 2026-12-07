# Web demo

The page in this folder is static and is hosted on Vercel. The models are too large for Vercel
(they need a GPU), so they run on a PC with a GPU and the page talks to them over a Cloudflare tunnel.

```
Mac browser  ->  Vercel page (web/index.html)  ->  https://xxxx.trycloudflare.com  ->  PC: scripts/demo_api.py (GPU)
                 (reads the current tunnel address from a GitHub gist that the PC's start script updates)
```

## Before a presentation

1. On the PC, close games and anything else using the GPU, then run:

   ```
   powershell -ExecutionPolicy Bypass -File scripts\start_web_demo.ps1
   ```

   It loads the models, opens the tunnel and saves the tunnel's address to a GitHub gist
   (`demo_server.json`). Needs the GitHub CLI (`gh`) logged in on the PC.
2. On the Mac, open https://whisper-cantonese-cs-web.vercel.app. The page reads the PC's address from the gist,
   so the link never changes, even though the tunnel address changes on every restart. If the PC isn't running yet,
   the page shows a red banner and reconnects by itself within about a minute of the script starting.
   The dot at the bottom turns green when connected.
3. Allow the microphone when the browser asks.

## What the page does

- **Record** (or **Upload audio**), then **Transcribe**: the page converts the audio to 16 kHz mono WAV and sends it to the PC.
- **Example clips**: real test-set recordings, served from the PC (they are never stored in this repo).
  **Play & transcribe** plays the clip out loud and transcribes it.
- **Try saying**: example sentences to read out.

Before = Whisper Large-v3 zero-shot (greedy). After = Qwen3-ASR-1.7B + our LoRA adapter (beam search, 5 beams).

## Vercel setup (once)

Add New -> Project -> import this GitHub repo -> set **Root Directory** to `web` -> Deploy.
No build step is needed. Every push to the repo redeploys the page.
