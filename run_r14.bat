@echo off
rem R14: Small with the paper's released recipe (LR 1e-4, 500 warmup, 1000 steps, batch 64). Resumes.
cd /d "%~dp0"
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\R14.log"
echo === R14 started %date% %time% >> %LOG%
if not exist results\R14_small_paper_recipe\metrics.json (
  "%PY%" scripts\train.py configs\R14_small_paper_recipe.yaml >> %LOG% 2>&1
)
echo === R14 finished %date% %time% >> %LOG%
git add -A results configs && git commit -q -m "Add R14_small_paper_recipe results"
