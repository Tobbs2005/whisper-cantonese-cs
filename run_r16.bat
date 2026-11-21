@echo off
rem R16: the paper's Small recipe on MCE train + Common Voice zh-HK train+dev. Resumes.
cd /d D:\whisper-cantonese-cs
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\R16.log"
echo === R16 started %date% %time% >> %LOG%
if not exist results\R16_small_paper_recipe_mce_cv\metrics.json (
  "%PY%" scripts\train.py configs\R16_small_paper_recipe_mce_cv.yaml >> %LOG% 2>&1
)
echo === R16 finished %date% %time% >> %LOG%
git add -A results configs && git commit -q -m "Add R16_small_paper_recipe_mce_cv results"
