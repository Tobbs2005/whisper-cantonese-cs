@echo off
rem Zero-shot screen of newer Whisper models on the MCE test set, plus beam search on our best model (R6b).
rem No training. About 1.5 to 3 h of GPU. Run only after the training queue has finished.
cd /d "%~dp0"
set PY=D:\conda-envs\whisper-cs\python.exe
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set LOG=logs\screen.log
echo === screen started %date% %time% >> %LOG%
call :ev Z1_large-v3-turbo_yue --model openai/whisper-large-v3-turbo --language yue --batch-size 8
call :ev Z2_large-v3-turbo_zh  --model openai/whisper-large-v3-turbo --language zh  --batch-size 8
call :ev Z3_large-v3_yue       --model openai/whisper-large-v3 --language yue --batch-size 4
call :ev Z4_large-v3_zh        --model openai/whisper-large-v3 --language zh  --batch-size 4
call :ev B1_R6b_beam5          --adapter runs\R6b_medium_lora_r128\best --num-beams 5 --batch-size 4
echo === screen finished %date% %time% >> %LOG%
git add -A results && git commit -q -m "Add zero-shot screen of large-v3 models and beam search on R6b"
pause
goto :eof

:ev
if exist results\%1\metrics.json (echo skip %1 >> %LOG% & goto :eof)
echo --- %1 %time% >> %LOG%
"%PY%" scripts\evaluate.py --name %* >> %LOG% 2>&1
goto :eof
