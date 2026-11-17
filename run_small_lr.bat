@echo off
rem Small LoRA learning-rate sweep (R3b, R3c), to match Medium's R2b/R4/R5. About 1.5 h each.
rem Run AFTER run_replication / run_training has finished: both need the whole GPU.
rem Skips runs that already have results. Log: logs\small_lr.log
setlocal EnableExtensions
cd /d "%~dp0"
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
if not exist logs mkdir logs
set "LOG=%cd%\logs\small_lr.log"
echo === start %date% %time%>> "%LOG%"
call :train R3b_small_lora_lr5e-5
if errorlevel 1 goto :fail
call :train R3c_small_lora_lr3e-4
if errorlevel 1 goto :fail
"%PY%" scripts\plot_losses.py R3_small_lora R3b_small_lora_lr5e-5 R3c_small_lora_lr3e-4 >> "%LOG%" 2>&1
git add -A results configs run_small_lr.bat >> "%LOG%" 2>&1
git commit -q -m "Add Small LoRA learning-rate sweep loss curves" >> "%LOG%" 2>&1
echo === done %date% %time%
pause
exit /b 0

:train
if exist results\%1\metrics.json exit /b 0
echo [%time%] training %1
echo [%time%] training %1>> "%LOG%"
"%PY%" scripts\train.py configs\%1.yaml >> "%LOG%" 2>&1
if errorlevel 1 exit /b 1
git add -A results configs run_small_lr.bat >> "%LOG%" 2>&1
git commit -q -m "Add %1 results" >> "%LOG%" 2>&1
exit /b 0

:fail
echo !!! failed, see logs\small_lr.log
pause
exit /b 1
