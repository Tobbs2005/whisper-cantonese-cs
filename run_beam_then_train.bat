@echo off
rem Q3 beam search (greedy and beam 5 at the same batch size, for a paired comparison), then the training queues.
cd /d D:\whisper-cantonese-cs
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "QPY=D:\conda-envs\qwen-asr\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\beam.log"
set "A=runs\Q3_qwen3asr-1.7b_lora_r128\epoch-2"

echo === beam started %date% %time% >> %LOG%
if not exist results\B2_Q3_greedy_bs8\metrics.json (
  "%QPY%" scripts\eval_qwen3asr_adapter.py --adapter %A% --name B2_Q3_greedy_bs8 --beams 1 >> %LOG% 2>&1
  "%PY%" scripts\score_hyps.py results\B2_Q3_greedy_bs8 >> %LOG% 2>&1
)
if not exist results\B3_Q3_beam5\metrics.json (
  "%QPY%" scripts\eval_qwen3asr_adapter.py --adapter %A% --name B3_Q3_beam5 --beams 5 >> %LOG% 2>&1
  "%PY%" scripts\score_hyps.py results\B3_Q3_beam5 >> %LOG% 2>&1
)
echo === beam finished %date% %time% >> %LOG%
git add -A results run_beam_then_train.bat && git commit -q -m "Add Q3 greedy (batch 8) and beam 5 results"

call run_queue_seeds_q4.bat
