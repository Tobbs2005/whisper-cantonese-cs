@echo off
rem Waits for R16 checkpoint scoring to finish, then runs R14 seed 2, R15 seed 2 and Q4 in order.
rem Each run resumes from its last checkpoint if interrupted.
cd /d D:\whisper-cantonese-cs
:wait
findstr /c:"=== ckpt scores finished" logs\ckpt_scores.log >nul 2>&1
if errorlevel 1 (
  timeout /t 300 /nobreak >nul
  goto wait
)
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "QPY=D:\conda-envs\qwen-asr\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

echo === R14s2 started %date% %time% >> logs\R14s2.log
if not exist results\R14s2_small_paper_recipe_seed2\metrics.json (
  "%PY%" scripts\train.py configs\R14s2_small_paper_recipe_seed2.yaml >> logs\R14s2.log 2>&1
)
echo === R14s2 finished %date% %time% >> logs\R14s2.log
git add -A results configs && git commit -q -m "Add R14s2_small_paper_recipe_seed2 results"

echo === R15s2 started %date% %time% >> logs\R15s2.log
if not exist results\R15s2_medium_paper_recipe_seed2\metrics.json (
  "%PY%" scripts\train.py configs\R15s2_medium_paper_recipe_seed2.yaml >> logs\R15s2.log 2>&1
)
echo === R15s2 finished %date% %time% >> logs\R15s2.log
git add -A results configs && git commit -q -m "Add R15s2_medium_paper_recipe_seed2 results"

echo === Q4 started %date% %time% >> logs\Q4.log
if not exist results\Q4_qwen3asr-1.7b_lora_r128_mce_cv\hyps.jsonl (
  "%QPY%" scripts\train_qwen3asr.py configs\Q4_qwen3asr-1.7b_lora_r128_mce_cv.yaml >> logs\Q4.log 2>&1
)
if exist results\Q4_qwen3asr-1.7b_lora_r128_mce_cv\hyps.jsonl (
  "%PY%" scripts\score_hyps.py results\Q4_qwen3asr-1.7b_lora_r128_mce_cv >> logs\Q4.log 2>&1
)
echo === Q4 finished %date% %time% >> logs\Q4.log
git add -A results configs && git commit -q -m "Add Q4_qwen3asr-1.7b_lora_r128_mce_cv results"
echo === queue finished %date% %time% >> logs\Q4.log
