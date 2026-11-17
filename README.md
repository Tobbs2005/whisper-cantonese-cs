# Whisper Cantonese-English code-switching

Final project. Hypothesis: in [Whisper-MCE](https://arxiv.org/html/2310.17953v4), Medium and Large scored worse
than Small after fine-tuning because they overfit on 31 h of data, not because bigger models are worse at
Cantonese-English code-switching.

Three phases: replicate the paper, fix the fine-tuning recipe (LoRA, per-size learning rate), add synthetic speech.

## Layout

```
configs/        one YAML per run (R1 ... R10), plus smoke-test configs
data/           README (dataset notes), manifests/ (splits, committed), raw/ (audio, git-ignored)
src/            textnorm.py (MER tokens), mer.py (scoring), data.py (dataset), modeling.py (load + transcribe)
scripts/        download_mce.py, prepare_data.py, evaluate.py, train.py, plot_losses.py, gcp_run.sh
runs/           checkpoints and loss history (git-ignored)
results/        metrics.json, worst20.jsonl per run
```

## Setup (RTX 4070 PC)

The project, conda env, model cache and pip cache all live on D: (C: is nearly full).

```powershell
cd D:\whisper-cantonese-cs
powershell -ExecutionPolicy Bypass -File .\setup_env.ps1   # env at D:\conda-envs\whisper-cs, caches on D:, git init
conda activate D:\conda-envs\whisper-cs
python scripts/download_mce.py                              # 3.0 GB download, 3.8 GB extracted
python scripts/prepare_data.py                              # writes data/manifests/*.jsonl
```

Disk on D: budget about 25 GB (env ~6 GB, dataset ~7 GB until you delete the zip, models in D:\hf_home,
Small checkpoints ~1 GB each). Full-Medium checkpoints (~3 GB) only live on the Google VM.

## Phase 1 workflow

```powershell
# 1. Pipeline check, minutes (works on the Mac too):
python scripts/train.py configs/smoke_tiny_lora.yaml --smoke

# 2. Zero-shot. R0a's mer_paper_style must land near the paper's 49.4% before training anything
#    (a 120-clip check gave 47.8%):
python scripts/evaluate.py --model openai/whisper-small  --name R0a
python scripts/evaluate.py --model openai/whisper-medium --name R0b

# 3. Small runs on the 4070 (each ends by scoring the test set once):
python scripts/train.py configs/R1_small_full.yaml --smoke    # then without --smoke
python scripts/train.py configs/R3_small_lora.yaml

# 4. Loss curves
python scripts/plot_losses.py R1_small_full R3_small_lora R2b_medium_lora
```

## Where each run goes

| Run | Model | Training | Machine | Paper MER |
|---|---|---|---|---|
| R0a / R0b | Small / Medium | zero-shot | 4070 | 49.41% / 54.81% |
| R1 | Small | full, LR 1e-5 | 4070 | 14.28% |
| R2 | Medium | full, LR 6.25e-6 | Google L4 | 19.51% |
| R2b | Medium | LoRA r32, LR 1e-4 | Google L4 | not reported |
| R3 | Small | LoRA r32, LR 1e-4 | 4070 | not reported |
| R4, R5 | Medium | LoRA, LR 5e-5 / 3e-4 | Google L4 | |
| R6a, R6b | Medium | LoRA r8 / r128 | Google L4 | |
| R7, R10 | Small | + synthetic / synthetic only | 4070 | |
| R8, R8c, R9 | Medium | + 1x synth / real-only same steps / + 2x synth | Google L4 | |

Comparisons: R2b vs R3 isolates model size (same method). R1 vs R3 is full vs LoRA on Small. R2 vs R1 is the paper's comparison.

## Google Cloud L4 (long Medium runs)

1. Request GPU quota first: "GPUs (all regions)" = 1 and NVIDIA L4 = 1 in one region.
2. Create a VM: machine type `g2-standard-8` (1x L4, 24 GB), a Deep Learning VM image with PyTorch + CUDA, 150 GB disk.
3. On the VM: `git clone` this repo, `pip install -r requirements.txt`, `python scripts/download_mce.py`,
   `python scripts/prepare_data.py` (same seed, so the same split).
4. Run and walk away; the VM shuts itself down at the end:
   `nohup bash scripts/gcp_run.sh configs/R2_medium_full.yaml configs/R2b_medium_lora.yaml > gcp_run.log 2>&1 &`
5. Set a billing budget alert at $80. A stopped VM still bills for its disk (a few dollars a month).

## Rules

- Smoke-test every config with `--smoke` on the 4070 before it goes to Google.
- Choose LR, rank and epoch on **dev**; the test set is scored once per final model.
- Decoding uses `language="zh"` (Small/Medium have no Cantonese token).
- Every eval reports two MERs. `mer_paper_style` scores raw text (punctuation counted, case-sensitive, mixed
  scripts), which matches how the paper appears to have scored: compare it with the paper. `mer` converts both
  sides to Simplified, lowercases English and strips punctuation: fairer, used for model selection and analysis.
  On 120 test clips zero-shot Small scored 47.8% paper-style vs 38.3% clean.
- Never commit audio (`data/raw/` is git-ignored).
