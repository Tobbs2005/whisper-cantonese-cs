@echo off
rem Phase 1 replication, one click. Double-click this file in File Explorer.
rem Sets up the env on D:, downloads MCE, smoke test, R0a/R0b zero-shot, trains R1 and R3,
rem and commits results to git after each step. Safe to re-run: finished steps are skipped.
rem Full log: logs\replication.log
setlocal EnableExtensions
cd /d "%~dp0"
set "ROOT=%cd%"
set "ENV=D:\conda-envs\whisper-cs"
set "PY=%ENV%\python.exe"
set "HF_HOME=D:\hf_home"
set "PIP_CACHE_DIR=D:\pip_cache"
set "CONDA_PKGS_DIRS=D:\conda-pkgs"
if not exist D:\tmp mkdir D:\tmp
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
if not exist logs mkdir logs
set "LOG=%ROOT%\logs\replication.log"
call :say "=== start %date% %time%"

rem ---------- 1. environment ----------
if not exist "%PY%" (
  call :say "[1/7] creating conda env at %ENV%"
  call "%USERPROFILE%\miniconda3\condabin\conda.bat" create -y -p "%ENV%" python=3.11 >> "%LOG%" 2>&1
  if errorlevel 1 goto :fail
)
"%PY%" -c "import torch" >nul 2>&1
if errorlevel 1 (
  call :say "[1/7] installing PyTorch CUDA 12.4 (about 3 GB)"
  "%PY%" -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu124 >> "%LOG%" 2>&1
  if errorlevel 1 goto :fail
)
call :say "[1/7] installing requirements"
"%PY%" -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 goto :fail
"%PY%" -m pip install "bitsandbytes>=0.45" >> "%LOG%" 2>&1
"%PY%" -c "import torch; print('CUDA:', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')" >> "%LOG%" 2>&1
"%PY%" -c "import sys, torch; sys.exit(0 if torch.cuda.is_available() else 1)"
if errorlevel 1 (
  call :say "!!! PyTorch cannot see the GPU. Update the NVIDIA driver and re-run."
  goto :fail
)

rem ---------- 2. git ----------
where git >nul 2>&1
if errorlevel 1 (
  call :say "git not found, results will not be committed"
  set NOGIT=1
)
if not defined NOGIT if not exist .git (
  call :say "[2/7] importing git history"
  git init -b main >> "%LOG%" 2>&1
  git fetch history.bundle main >> "%LOG%" 2>&1 && git reset --mixed FETCH_HEAD >> "%LOG%" 2>&1 && del history.bundle
)
if not defined NOGIT (
  git config user.name >nul 2>&1 || git config user.name "Toby Fang"
  git config user.email >nul 2>&1 || git config user.email "ziyue.fang@columbia.edu"
)

rem ---------- 3. data ----------
if not exist data\raw\MCE_Dataset\Audio (
  call :say "[3/7] downloading MCE (3 GB)"
  "%PY%" scripts\download_mce.py >> "%LOG%" 2>&1
  if errorlevel 1 goto :fail
  if exist data\raw\mce.zip del data\raw\mce.zip
)
"%PY%" scripts\check_manifests.py >> "%LOG%" 2>&1
if errorlevel 1 (
  call :say "!!! some clips are missing, see log"
  goto :fail
)

rem ---------- 4. smoke test ----------
if not exist runs\smoke_tiny_lora_smoke\best (
  call :say "[4/7] smoke test (whisper-tiny, 1 percent of data)"
  "%PY%" scripts\train.py configs\smoke_tiny_lora.yaml --smoke >> "%LOG%" 2>&1
  if errorlevel 1 goto :fail
)

rem ---------- 5. zero-shot ----------
if not exist results\R0a\metrics.json (
  call :say "[5/7] R0a zero-shot whisper-small on test"
  "%PY%" scripts\evaluate.py --model openai/whisper-small --name R0a >> "%LOG%" 2>&1
  if errorlevel 1 goto :fail
  call :commit "Add R0a zero-shot Whisper-small results"
)
if not exist results\R0b\metrics.json (
  call :say "[5/7] R0b zero-shot whisper-medium on test"
  "%PY%" scripts\evaluate.py --model openai/whisper-medium --name R0b --batch-size 8 >> "%LOG%" 2>&1
  if errorlevel 1 goto :fail
  call :commit "Add R0b zero-shot Whisper-medium results"
)

rem ---------- 6. training ----------
if not exist results\R1_small_full\metrics.json (
  call :say "[6/7] R1 Small full fine-tune (about 2-3 h)"
  "%PY%" scripts\train.py configs\R1_small_full.yaml >> "%LOG%" 2>&1
  if errorlevel 1 goto :fail
  call :commit "Add R1 Small full fine-tune results"
)
if not exist results\R3_small_lora\metrics.json (
  call :say "[6/7] R3 Small LoRA (about 2 h)"
  "%PY%" scripts\train.py configs\R3_small_lora.yaml >> "%LOG%" 2>&1
  if errorlevel 1 goto :fail
  call :commit "Add R3 Small LoRA results"
)

rem ---------- 7. plots ----------
call :say "[7/7] loss curves"
"%PY%" scripts\plot_losses.py R1_small_full R3_small_lora >> "%LOG%" 2>&1
call :commit "Add R1 and R3 loss curves"

call :say "=== all done %date% %time%"
pause
exit /b 0

:commit
if defined NOGIT exit /b 0
git add -A results configs >> "%LOG%" 2>&1
git commit -q -m %1 >> "%LOG%" 2>&1
exit /b 0

:say
echo %~1
>> "%LOG%" echo %~1
exit /b 0

:fail
call :say "!!! FAILED at %time%. See logs\replication.log"
pause
exit /b 1
