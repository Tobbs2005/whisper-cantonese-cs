@echo off
rem R11: best-model attempt (Whisper-large-v3, LoRA rank 128, Cantonese token, label fix, SpecAugment).
rem Resumes from the last checkpoint if interrupted. Test scoring (greedy) runs at the end; then beam search.
cd /d "%~dp0"
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\R11.log"
echo === R11 started %date% %time% >> %LOG%
if not exist results\R11_large-v3_lora_r128\metrics.json (
  "%PY%" scripts\train.py configs\R11_large-v3_lora_r128.yaml >> %LOG% 2>&1
)
if exist results\R11_large-v3_lora_r128\metrics.json if not exist results\R11_beam5\metrics.json (
  "%PY%" scripts\evaluate.py --adapter runs\R11_large-v3_lora_r128\best --name R11_beam5 --language yue --num-beams 5 --batch-size 2 >> %LOG% 2>&1
)
echo === R11 finished %date% %time% >> %LOG%
git add -A results configs && git commit -q -m "Add R11_large-v3_lora_r128 results"
