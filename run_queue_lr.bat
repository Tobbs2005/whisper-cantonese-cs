@echo off
rem Waits for the Qwen ablations queue to finish, then Qwen3-ASR LoRA learning-rate runs: Q8 (5e-5), Q9 (2e-4).
cd /d D:\whisper-cantonese-cs
:wait
findstr /c:"=== ablations finished" logs\qwen_ablations.log >nul 2>&1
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
set "LOG=logs\qwen_lr.log"

for %%R in (Q8_qwen3asr-1.7b_lora_r128_lr5e-5 Q9_qwen3asr-1.7b_lora_r128_lr2e-4) do (
  echo === %%R started %date% %time% >> %LOG%
  if not exist results\%%R\hyps.jsonl (
    "%QPY%" scripts\train_qwen3asr.py configs\%%R.yaml >> %LOG% 2>&1
  )
  if exist results\%%R\hyps.jsonl (
    "%PY%" scripts\score_hyps.py results\%%R >> %LOG% 2>&1
  )
  echo === %%R finished >> %LOG%
  git add -A results configs && git commit -q -m "Add %%R results"
)
echo === lr queue finished %date% %time% >> %LOG%
