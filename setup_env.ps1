# One-time setup on the RTX 4070 PC (Windows, PowerShell, Miniconda installed).
# Everything heavy lives on D: (C: is nearly full):
#   project      D:\whisper-cantonese-cs
#   conda env    D:\conda-envs\whisper-cs
#   model cache  D:\hf_home        (HF_HOME)
#   pip cache    D:\pip_cache      (PIP_CACHE_DIR)
#
# Run from this folder:   powershell -ExecutionPolicy Bypass -File .\setup_env.ps1
# Afterwards, in any new terminal:   conda activate D:\conda-envs\whisper-cs

$ErrorActionPreference = "Stop"
$env_path = "D:\conda-envs\whisper-cs"

# Point caches at D: for this session and permanently for your user
$env:HF_HOME = "D:\hf_home"
$env:PIP_CACHE_DIR = "D:\pip_cache"
$env:CONDA_PKGS_DIRS = "D:\conda-pkgs"
setx HF_HOME "D:\hf_home" | Out-Null
setx PIP_CACHE_DIR "D:\pip_cache" | Out-Null
setx CONDA_PKGS_DIRS "D:\conda-pkgs" | Out-Null

conda create -y -p $env_path python=3.11

# PyTorch with CUDA 12.4 (works with recent NVIDIA drivers on the RTX 4070)
conda run -p $env_path --no-capture-output pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu124
conda run -p $env_path --no-capture-output pip install -r requirements.txt

conda run -p $env_path --no-capture-output python -c "import torch; print('CUDA available:', torch.cuda.is_available()); print(torch.cuda.get_device_name(0))"

# Git repo (the course grades commit history, so commit early and often).
# The project history ships as history.bundle; import it so this folder becomes the repo.
if (-not (Test-Path .git)) {
    git init -b main
    if (Test-Path history.bundle) {
        git fetch history.bundle main
        git reset --mixed FETCH_HEAD
        Remove-Item history.bundle
    } else {
        git add .
        git commit -m "Project scaffold: data prep, MER, eval and training scripts, run configs"
    }
    git status --short
    git log --oneline
}

Write-Host "`nNext:  conda activate $env_path ; python scripts/download_mce.py ; python scripts/prepare_data.py"
