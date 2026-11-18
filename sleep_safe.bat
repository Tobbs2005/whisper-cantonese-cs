@echo off
rem Double-click before bed: waits for the next checkpoint to save, stops training, shuts the PC down.
rem Restart later with run_training.bat (resumes automatically). Add --no-shutdown to only stop training.
cd /d "%~dp0"
"D:\conda-envs\whisper-cs\python.exe" scripts\sleep_safe.py %*
pause
