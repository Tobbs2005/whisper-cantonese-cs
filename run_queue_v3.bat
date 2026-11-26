@echo off
rem Queue v3: one more Qwen LoRA learning rate (Q10, 2.5e-5), pick the best rate by dev MER (Q3/Q8/Q9/Q10), run
rem beam search (5 beams) on the winning adapter, then the ablations Q4, Q1s, Q5, Q6, Q7 at that rate.
rem Every run is skipped if its results already exist, and training runs resume from their last checkpoint.
cd /d D:\whisper-cantonese-cs
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "QPY=D:\conda-envs\qwen-asr\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\queue_v3.log"

rem --- one lower learning rate, then pick
call :qwen Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5
"%PY%" scripts\pick_qwen_lr.py >> %LOG% 2>&1
git add -A configs results\qwen_lr_best.txt && git commit -q -m "Ablations use the best Qwen learning rate (by dev MER, Q3/Q8/Q9/Q10)"

rem --- beam search on the winner (Q3 already has it: B3_Q3_beam5)
for /f "tokens=1,2" %%a in (results\qwen_lr_best.txt) do (
  set "BEST=%%a"
  set "BEP=%%b"
)
echo === beam5 on %BEST% epoch-%BEP% started %date% %time% >> %LOG%
if not "%BEST%"=="Q3_qwen3asr-1.7b_lora_r128" if not exist results\%BEST%_beam5\metrics.json (
  "%QPY%" scripts\eval_qwen3asr_adapter.py --adapter runs\%BEST%\epoch-%BEP% --name %BEST%_beam5 --beams 5 >> %LOG% 2>&1
  "%PY%" scripts\score_hyps.py results\%BEST%_beam5 >> %LOG% 2>&1
)
git add -A results && git commit -q -m "Add beam search (5 beams) on the best Qwen learning rate"

rem --- ablations at the chosen rate
call :qwen Q4_qwen3asr-1.7b_lora_r128_mce_cv
echo === Q1s zero-shot 0.6B started %date% %time% >> %LOG%
if not exist results\Q1s_qwen3asr-0.6b_yue\metrics.json (
  "%QPY%" scripts\eval_qwen3asr.py --model Qwen/Qwen3-ASR-0.6B --name Q1s_qwen3asr-0.6b_yue --language Cantonese >> %LOG% 2>&1
  "%PY%" scripts\score_hyps.py results\Q1s_qwen3asr-0.6b_yue >> %LOG% 2>&1
)
git add -A results && git commit -q -m "Add Q1s_qwen3asr-0.6b_yue (zero-shot) results"
for %%R in (Q5_qwen3asr-0.6b_lora_r128 Q6_qwen3asr-1.7b_lora_r32 Q7_qwen3asr-1.7b_lora_r128_llm_only) do call :qwen %%R
echo === queue v3 finished %date% %time% >> %LOG%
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
