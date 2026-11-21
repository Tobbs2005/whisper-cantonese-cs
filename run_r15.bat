@echo off
rem R15: Medium with the paper's released Small recipe. Resumes. Runs the Common Voice check first.
cd /d D:\whisper-cantonese-cs
call D:\whisper-cantonese-cs\run_r16.bat
cd /d D:\whisper-cantonese-cs
if not exist results\CV_R0a_other\metrics.json call D:\whisper-cantonese-cs\run_cv_eval.bat
cd /d D:\whisper-cantonese-cs
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\R15.log"
echo === R15 started %date% %time% >> %LOG%
if not exist results\R15_medium_paper_recipe\metrics.json (
  "%PY%" scripts\train.py configs\R15_medium_paper_recipe.yaml >> %LOG% 2>&1
)
echo === R15 finished %date% %time% >> %LOG%
git add -A results configs && git commit -q -m "Add R15_medium_paper_recipe and Common Voice check results"
