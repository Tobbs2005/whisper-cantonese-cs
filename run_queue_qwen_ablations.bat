@echo off
rem Waits for the seeds + Q4 queue to finish, then: Qwen3-ASR-0.6B zero-shot (Q2s), Q5 (0.6B LoRA),
rem Q6 (1.7B LoRA r32), Q7 (1.7B LoRA LLM only). Each training run resumes if interrupted.
cd /d D:\whisper-cantonese-cs
:wait
findstr /c:"=== queue finished" logs\Q4.log >nul 2>&1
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
set "LOG=logs\qwen_ablations.log"

echo === Q1s zero-shot 0.6B started %date% %time% >> %LOG%
if not exist results\Q1s_qwen3asr-0.6b_yue\metrics.json (
  "%QPY%" scripts\eval_qwen3asr.py --model Qwen/Qwen3-ASR-0.6B --name Q1s_qwen3asr-0.6b_yue --language Cantonese >> %LOG% 2>&1
  "%PY%" scripts\score_hyps.py results\Q1s_qwen3asr-0.6b_yue >> %LOG% 2>&1
)
git add -A results && git commit -q -m "Add Q1s_qwen3asr-0.6b_yue (zero-shot) results"

for %%R in (Q5_qwen3asr-0.6b_lora_r128 Q6_qwen3asr-1.7b_lora_r32 Q7_qwen3asr-1.7b_lora_r128_llm_only) do (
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
echo === ablations finished %date% %time% >> %LOG%
