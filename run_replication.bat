@echo off
rem Double-click: setup, data, smoke test, R0a/R0b zero-shot only (about 1 h, no training).
rem run_training.bat (= this file with "train") continues into the training runs below.
rem Sets up the env on D:, downloads MCE, smoke test, R0a/R0b zero-shot, then trains easiest first:
rem R1, R3 (Small), R2b, R4, R5, R6a, R6b (Medium LoRA), and last R2 (full Medium, 8-bit AdamW),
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

rem commit code changes delivered since the last run (message in .pending_commit_msg)
if not defined NOGIT if exist .pending_commit_msg (
  git add -A scripts src configs .gitignore *.bat >> "%LOG%" 2>&1
  git commit -q -F .pending_commit_msg >> "%LOG%" 2>&1
  del .pending_commit_msg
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

rem ---------- stop here unless training was asked for ----------
if /i not "%~1"=="train" (
  call :say "=== Setup and zero-shot done %date% %time%. No training started."
  call :say "To train, double-click run_training.bat"
  pause
  exit /b 0
)

rem ---------- 6. training: easiest first ----------
rem Phase 1 (Small)
call :train R1_small_full R1_small_full.yaml "Small full fine-tune, about 2-3 h"
if errorlevel 1 goto :fail
call :train R3_small_lora R3_small_lora.yaml "Small LoRA, about 2 h"
if errorlevel 1 goto :fail
rem Phase 1 (Medium LoRA): R2b vs R3 is the anomaly check
call :train R2b_medium_lora R2b_medium_lora.yaml "Medium LoRA, about 4-5 h"
if errorlevel 1 goto :fail
"%PY%" scripts\plot_losses.py R1_small_full R3_small_lora R2b_medium_lora >> "%LOG%" 2>&1
call :commit "Add Phase 1 loss curves"

rem Phase 2: Medium LoRA learning-rate sweep, then rank sweep at the best rate
call :train R4_medium_lora_lr5e-5 R4_medium_lora_lr5e-5.yaml "Medium LoRA lr 5e-5, about 4-5 h"
if errorlevel 1 goto :fail
call :train R5_medium_lora_lr3e-4 R5_medium_lora_lr3e-4.yaml "Medium LoRA lr 3e-4, about 4-5 h"
if errorlevel 1 goto :fail
if not exist results\R6a_medium_lora_r8\metrics.json (
  "%PY%" scripts\pick_best_lr.py >> "%LOG%" 2>&1
  if errorlevel 1 goto :fail
  call :commit "Set R6 learning rate to best of R2b, R4, R5"
)
call :train R6a_medium_lora_r8 R6a_medium_lora_r8.yaml "Medium LoRA rank 8, about 4 h"
if errorlevel 1 goto :fail
call :train R6b_medium_lora_r128 R6b_medium_lora_r128.yaml "Medium LoRA rank 128, about 5 h"
if errorlevel 1 goto :fail

rem Last, and allowed to fail: full Medium (paper's setup) squeezed into 12 GB with 8-bit AdamW
call :train R2_medium_full R2_medium_full_local.yaml "Medium full fine-tune with 8-bit AdamW, about 6-8 h"
if errorlevel 1 call :say "R2 full Medium did not fit or failed; run R2_medium_full.yaml on a 24 GB GPU instead"

rem ---------- 7. plots ----------
call :say "[7/7] loss curves"
"%PY%" scripts\plot_losses.py R1_small_full R3_small_lora R2b_medium_lora R4_medium_lora_lr5e-5 R5_medium_lora_lr3e-4 R6a_medium_lora_r8 R6b_medium_lora_r128 R2_medium_full >> "%LOG%" 2>&1
call :commit "Add Phase 1 and 2 loss curves"

call :say "=== all done %date% %time%"
pause
exit /b 0

:train
rem %1 run name, %2 config file, %3 description
if exist results\%1\metrics.json exit /b 0
call :say "[6/7] %~1: %~3  (started %time%)"
"%PY%" scripts\train.py configs\%2 >> "%LOG%" 2>&1
if errorlevel 1 (
  call :say "!!! %~1 failed"
  exit /b 1
)
call :commit "Add %~1 results"
exit /b 0

:commit "Add R0a zero-shot Whisper-small results"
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
