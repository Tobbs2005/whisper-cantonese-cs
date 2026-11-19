@echo off
rem R12: R2 (Medium full fine-tune) plus SpecAugment, nothing else changed. Resumes from the last checkpoint.
cd /d "%~dp0"
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\R12.log"
echo === R12 started %date% %time% >> %LOG%
if not exist results\R12_medium_full_specaug\metrics.json (
  "%PY%" scripts\train.py configs\R12_medium_full_specaug.yaml >> %LOG% 2>&1
)
echo === R12 finished %date% %time% >> %LOG%
git add -A results configs && git commit -q -m "Add R12_medium_full_specaug results"
