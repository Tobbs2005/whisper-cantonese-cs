@echo off
rem Queue v2: after R15s2 (already running as its own process), tune the Qwen LoRA learning rate first (Q8 5e-5,
rem Q9 2e-4; Q3 is 1e-4), write the best rate by dev MER into Q4-Q7, then run Q4, Q1s, Q5, Q6, Q7 at that rate.
rem Every run is skipped if its results already exist, and training runs resume from their last checkpoint.
cd /d D:\whisper-cantonese-cs
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "QPY=D:\conda-envs\qwen-asr\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\queue_v2.log"

rem --- R15s2: wait for the running training process, or rerun it if it died before writing metrics
:wait15
tasklist /fi "PID eq %1" 2>nul | find "%1" >nul
if not errorlevel 1 (
  timeout /t 120 /nobreak >nul
  goto wait15
)
if not exist results\R15s2_medium_paper_recipe_seed2\metrics.json (
  echo === R15s2 restarted %date% %time% >> logs\R15s2.log
  "%PY%" scripts\train.py configs\R15s2_medium_paper_recipe_seed2.yaml >> logs\R15s2.log 2>&1
)
echo === R15s2 finished %date% %time% >> logs\R15s2.log
git add -A results configs && git commit -q -m "Add R15s2_medium_paper_recipe_seed2 results"

rem --- learning rate first
for %%R in (Q8_qwen3asr-1.7b_lora_r128_lr5e-5 Q9_qwen3asr-1.7b_lora_r128_lr2e-4) do call :qwen %%R
"%PY%" scripts\pick_qwen_lr.py >> %LOG% 2>&1
git add -A configs && git commit -q -m "Ablations use the best Qwen learning rate (by dev MER)"

rem --- ablations at the chosen rate
call :qwen Q4_qwen3asr-1.7b_lora_r128_mce_cv
echo === Q1s zero-shot 0.6B started %date% %time% >> %LOG%
if not exist results\Q1s_qwen3asr-0.6b_yue\metrics.json (
  "%QPY%" scripts\eval_qwen3asr.py --model Qwen/Qwen3-ASR-0.6B --name Q1s_qwen3asr-0.6b_yue --language Cantonese >> %LOG% 2>&1
  "%PY%" scripts\score_hyps.py results\Q1s_qwen3asr-0.6b_yue >> %LOG% 2>&1
)
git add -A results && git commit -q -m "Add Q1s_qwen3asr-0.6b_yue (zero-shot) results"
for %%R in (Q5_qwen3asr-0.6b_lora_r128 Q6_qwen3asr-1.7b_lora_r32 Q7_qwen3asr-1.7b_lora_r128_llm_only) do call :qwen %%R
echo === queue v2 finished %date% %time% >> %LOG%
goto :eof

:qwen
echo === %1 started %date% %time% >> %LOG%
if not exist results\%1\hyps.jsonl (
  "%QPY%" scripts\train_qwen3asr.py configs\%1.yaml >> %LOG% 2>&1
)
if exist results\%1\hyps.jsonl (
  "%PY%" scripts\score_hyps.py results\%1 >> %LOG% 2>&1
)
echo === %1 finished %date% %time% >> %LOG%
git add -A results configs && git commit -q -m "Add %1 results"
goto :eof
