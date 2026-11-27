# Cantonese-English Code-Switching ASR with Parameter-Efficient Fine-Tuning of Speech LLMs

Code, configs, data splits and results for fine-tuning speech models on Cantonese-English code-switched speech
(Hong Kong style, e.g. "我聽日要 present 個 project"), using the [MCE dataset](https://github.com/Shelton1013/Whisper_MCE).

We compare a speech LLM (Qwen3-ASR) adapted with LoRA against Whisper Small, Medium and Large-v3 with full
fine-tuning and LoRA, all trained and scored the same way on the same split.

## Results (MCE test set, 1,405 clips)

MER = mixed error rate: each Chinese character and each English word counts as one token. *Clean* MER lowercases,
removes punctuation and converts all Chinese to one script. *Paper-style* MER scores the raw text, as in Whisper-MCE.
95% confidence intervals (speaker-level bootstrap) are in [`results/bootstrap.md`](results/bootstrap.md).

| Model | Adaptation | Clean MER | Paper-style MER |
|---|---|---|---|
| Whisper Small | zero-shot | 41.94 | 51.49 |
| Whisper Medium | zero-shot | 40.45 | 48.68 |
| Whisper Large-v3 (Cantonese token) | zero-shot | 25.76 | 37.45 |
| Qwen3-ASR-1.7B | zero-shot | 10.66 | 22.73 |
| Whisper Small | full fine-tune | 11.42 | 15.39 |
| Whisper Medium | full fine-tune | 9.41 | 12.85 |
| Whisper Medium | LoRA r128 | 8.26 | 13.89 |
| Whisper Large-v3 | LoRA r128 | 7.52 | 11.36 |
| Qwen3-ASR-1.7B | LoRA r128 | 6.20 | 10.08 |
| **Qwen3-ASR-1.7B, beam 5** | **LoRA r128** | **5.76** | **9.54** |

Qwen3-ASR LoRA uses learning rate 2.5e-5, picked on dev (`configs/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5.yaml`).
More runs (learning rates, LoRA ranks, SpecAugment, beam search, extra Common Voice data, seeds) are listed with
their scores in `results/bootstrap.md`. Each run's settings are in `configs/`, and its scores in `results/<run>/`.

## Data and split

MCE is for research use only, so this repository does **not** include its audio or transcripts. The split files in
`data/manifests/` list clip IDs, speakers, topics and durations; a script adds the transcripts back from your own
copy of the dataset.

- **Main split** (`train.jsonl`, `dev.jsonl`, `test.jsonl`): random by clip with seed 42, 9:1 train/test like
  Whisper-MCE, then 10% of train held out as dev (11,381 / 1,265 / 1,405 clips). Test speakers also appear in
  training. MCE's sentences are unique, so no test sentence appears in training.
- **Speaker-disjoint split** (`speaker_split/`): 16 test speakers never seen in training, for a harder check.
- Checkpoints are always picked on dev; the test set is scored once per system.

```bash
python scripts/download_mce.py     # downloads the MCE zip from the authors' Google Drive link (3.0 GB)
python scripts/restore_text.py     # adds the transcripts to data/manifests/*.jsonl
```

`scripts/prepare_data.py` rebuilds the splits from scratch with the same seed.

Common Voice zh-HK (CC0) manifests are in `data/manifests/cv_zhHK/`.

## Setup

Two Python environments: one for Whisper and scoring, one for Qwen3-ASR (the `qwen-asr` package pins its own
`transformers`). Tested on Windows with one RTX 4070 Super (12 GB).

```bash
# Whisper + scoring
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt bitsandbytes

# Qwen3-ASR (separate environment)
pip install qwen-asr peft bitsandbytes pyyaml
```

`setup_env.ps1` sets up the Whisper environment on Windows.

## Running

```bash
# Whisper: train, pick the best checkpoint on dev, score the test set
python scripts/train.py configs/R14_small_paper_recipe.yaml
python scripts/evaluate.py --model openai/whisper-small --name R0a          # zero-shot

# Qwen3-ASR + LoRA (Qwen environment), then score with the Whisper environment
python scripts/train_qwen3asr.py configs/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5.yaml
python scripts/score_hyps.py results/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5

# Qwen3-ASR zero-shot, or a trained adapter with beam search
python scripts/eval_qwen3asr.py --name Q1_qwen3asr-1.7b_yue --language Cantonese
python scripts/eval_qwen3asr_adapter.py --adapter runs/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5/epoch-2 --name Q10_beam5 --beams 5

# Confidence intervals for every run and comparison
python scripts/bootstrap.py
```

Runs resume automatically from their last checkpoint. The `.bat` files are the Windows queues used for the
experiments.

## Layout

```
configs/    one YAML per run
data/       manifests/ (splits, no MCE text), README with dataset notes; raw/ is git-ignored
src/        textnorm.py (MER tokenization), mer.py (scoring), data.py, modeling.py
scripts/    training, evaluation, scoring, bootstrap, data preparation
results/    metrics.json per run, bootstrap.md
```

## Acknowledgements

The MCE dataset and Whisper-MCE are by Xie et al.
([arXiv:2310.17953](https://arxiv.org/abs/2310.17953)). Qwen3-ASR is by the Qwen team. Whisper is by OpenAI.
