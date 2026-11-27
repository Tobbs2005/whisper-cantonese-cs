@echo off
rem Double-click to start the live demo (opens in the browser). Add --share for a public link, --cpu without a GPU.
cd /d D:\whisper-cantonese-cs
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
rem Use only the model files already downloaded, so the demo never waits on the network.
set HF_HUB_OFFLINE=1
"D:\conda-envs\qwen-asr\python.exe" scripts\demo.py %*
pause
