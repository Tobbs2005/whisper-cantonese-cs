@echo off
rem Q3: Qwen3-ASR-1.7B LoRA r128 on MCE (qwen-asr env), then score the test transcripts with our MER (main env).
rem Resumes from the last checkpoint if interrupted.
cd /d "%~dp0"
set "QPY=D:\conda-envs\qwen-asr\python.exe"
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\Q3.log"
echo === Q3 started %date% %time% >> %LOG%
if not exist results\Q3_qwen3asr-1.7b_lora_r128\hyps.jsonl (
  "%QPY%" scripts\train_qwen3asr.py configs\Q3_qwen3asr-1.7b_lora_r128.yaml >> %LOG% 2>&1
)
if exist results\Q3_qwen3asr-1.7b_lora_r128\hyps.jsonl (
  "%PY%" scripts\score_hyps.py results\Q3_qwen3asr-1.7b_lora_r128 >> %LOG% 2>&1
)
echo === Q3 finished %date% %time% >> %LOG%
git add -A results configs && git commit -q -m "Add Q3_qwen3asr-1.7b_lora_r128 results"
