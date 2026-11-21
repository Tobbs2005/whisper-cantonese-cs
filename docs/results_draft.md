# Results (draft)

Status: draft for Ziyue Fang's write-up. Numbers marked [pending] come from runs still in the queue
(R14s2, R15s2, Q4). Source files: `results/bootstrap.md`, `results/quirk_check.md`,
`results/*/checkpoint_scores.json`, `results/P1_paper_small_released/NOTES.md`.

## Setup in brief

- **Data.** MCE (14,051 clips). Our split is speaker-disjoint: 11,381 train, 1,265 dev, 1,405 test
  (159 test speakers). No test sentence appears in the training set. The original paper used a random split.
- **Metric.** Mixed error rate (MER): Chinese characters and English words are each one token. We report
  *clean MER* (one script, lowercased, punctuation removed) and *paper-style MER* (raw text, as the paper
  scored it). Clean MER measures recognition. Paper-style also penalises formatting and script choice.
- **Uncertainty.** 95% bootstrap confidence intervals (10,000 draws) resampled over speakers, which is the
  more conservative of the two options because clips from one speaker are correlated. A comparison counts as
  significant when the interval of the paired difference excludes zero.
- **Checkpoint selection.** Always on our MCE dev set unless stated otherwise. The test set is used once.

## 1. The paper's model ranking does not hold under matched training

The paper reports that fine-tuned Small (14.28 MER) outperforms Medium (19.51). We first trained both
sizes with our own recipe (LR 1e-5 full fine-tune, best epoch on dev), then with the recipe recovered from
the authors' released Small checkpoint (full fine-tune, LR 1e-4, 500 warmup steps, linear decay, 1,000 steps,
effective batch 64).

**Table 1.** MCE test MER (%), 95% speaker-level CI.

| Model | Recipe | Clean MER | Paper-style MER |
|---|---|---|---|
| Whisper Small, zero-shot | n/a | 41.94 | 51.49 (paper: 49.41) |
| Whisper Medium, zero-shot | n/a | 40.45 | 48.68 (paper: 54.81) |
| Small (R1) | ours, LR 1e-5 | 14.76 (12.62 to 17.30) | 19.61 (17.55 to 21.99) |
| Medium (R2) | ours, LR 1e-5 | 8.98 (7.69 to 10.52) | 16.36 (14.89 to 18.02) |
| Small (R14) | paper's | 11.42 (9.99 to 13.08) | 15.39 (13.94 to 17.00) |
| Medium (R15) | paper's | 9.41 (8.16 to 10.95) | 12.85 (11.63 to 14.27) |
| Small, second seed (R14s2) | paper's | [pending] | [pending] |
| Medium, second seed (R15s2) | paper's | [pending] | [pending] |
| *Paper, Small* | paper's | n/a | *14.28* |
| *Paper, Medium* | not released | n/a | *19.51* |

**Table 2.** Paired differences (positive means the second model is better).

| Comparison | Clean MER diff (CI) | Paper-style diff (CI) |
|---|---|---|
| Small vs Medium, our recipe (R1 vs R2) | +5.77 (4.38 to 7.57) | +3.25 (1.77 to 5.00) |
| Small vs Medium, paper's recipe (R14 vs R15) | +2.02 (1.49 to 2.65) | +2.54 (2.00 to 3.16) |
| Our vs paper's recipe, Small (R1 vs R14) | +3.33 (1.98 to 5.04) | +4.21 (2.95 to 5.75) |
| Our vs paper's recipe, Medium (R2 vs R15) | -0.42 (-0.77 to -0.07) | +3.50 (2.80 to 4.27) |

Findings:

1. **Medium beats Small under every recipe we tried**, by 2.0 to 5.8 clean MER points, with every interval
   excluding zero. [pending: confirm with the second seeds.]
2. **The paper's Small result reproduces.** With the authors' recipe on our clean split, Small scores 15.39
   paper-style MER. Their reported 14.28 lies inside our 95% interval (13.94 to 17.00).
3. **The paper's Medium result does not reproduce.** The same recipe gives Medium 12.85, 6.7 points better
   than the reported 19.51. The Medium recipe was not released, so we cannot say what differed. A plausible
   cause is that Medium was trained with different, untuned hyperparameters rather than the Small recipe.
4. **The paper's recipe mainly improves formatting for Medium.** For Medium it improves paper-style MER by 3.5
   points but is slightly worse on clean MER (-0.42). Most of the gain is in punctuation, spacing and script
   choice rather than recognition. For Small it improves both (our LR 1e-5 recipe undertrained Small).
5. **Medium was still improving at step 1,000** (dev MER 9.91 at step 900, 9.63 at step 1,000), so the
   fixed 1,000-step budget favours the smaller model.

## 2. Adding Common Voice and the paper's checkpoint selection

The released checkpoint's training log implies about 49,700 training examples per epoch, far more than MCE
alone. It scores 4.06 / 4.54 clean MER on Common Voice zh-HK train / dev versus 10.17 on test and 21.57 on
"other". Untrained and MCE-only models show much smaller train vs test gaps (zero-shot Small: 37.53 vs
39.71; our R1: 27.88 vs 33.13). This pattern is consistent with Common Voice train and dev having been
used for training. The eval set logged during training (about 5,593 clips) matches the size of Common Voice
zh-HK test (5,604 clips).

To test whether this setup matters, R16 repeats R14 with Common Voice zh-HK train and dev (14,056 clips)
added to training. We scored every checkpoint on both MCE test and a 2,000-clip sample of Common Voice test.

**Table 3.** R16 per-checkpoint scores (clean MER).

| Step | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | 900 | 1000 |
|---|---|---|---|---|---|---|---|---|---|---|
| Common Voice test | 25.78 | 17.10 | 39.36 | 19.54 | 30.80 | 30.90 | 18.90 | 16.69 | 15.35 | 14.08 |
| MCE test | 23.87 | 18.08 | 17.84 | 18.64 | 22.45 | 18.19 | 16.36 | 12.97 | 12.06 | 12.38 |

Findings:

1. **Adding Common Voice does not help on MCE.** R16 scores 11.97 clean / 16.11 paper-style against R14's
   11.42 / 15.39. The difference (-0.55 clean, CI -1.74 to 0.37) is not significant, and both point
   estimates are slightly worse.
2. **Selecting by Common Voice test picks the same checkpoint as selecting by MCE dev** (step 1,000), so in
   this run the selection method does not change the reported score.
3. Training with the mixed data is unstable around the learning-rate peak: Common Voice test MER jumps to
   39.36 at step 300 and 30.8 at step 500 before recovering.

Footnote: R16's `best/` model scores 11.97 when evaluated at the end of training and 12.38 when the same
checkpoint-1000 is rescored by `score_checkpoints.py`. This 0.4-point gap is likely due to batching
differences in generation. Checkpoint-level comparisons in Table 3 all use the second path.

## 3. The released checkpoint was trained on our test clips

The authors' released Small scores 5.98 clean / 8.94 paper-style on our test set, better than any model we
trained. Because the paper used a random split, its training data probably overlaps our test speakers and
clips. A direct comparison is only valid if it does not.

**Quirk test.** No MCE test sentence appears in our training data, so a model that has not heard a clip can
produce a reference token only by recognising it in the audio. We collected 1,550 reference tokens that all
seven of our fine-tuned models get wrong, and measured how often each tested model reproduces them. The
control is R14: same base model and same recipe, trained only on our split.

**Table 4.** Share of hard reference tokens reproduced (%), 95% speaker-level CI.

| Model | All hard tokens | Tokens the speaker uses in no other clip |
|---|---|---|
| R14 (same model and recipe, our split) | 2.5 (1.6 to 3.8) | 1.6 (0.6 to 2.9) |
| Released Small (P1) | 20.8 (15.7 to 27.4) | 29.2 (23.7 to 35.4) |

**Consensus test.** At 954 positions, four strong models that never heard the test clips (Large-v3 LoRA,
Medium R2 and R15, Qwen3-ASR LoRA) agree on the same token, and it differs from the reference. This usually
means the speaker said something slightly different from the written prompt. R14 writes the reference token
at 4.3% of these positions. The released Small writes it at 21.7%.

Example (clip 101_18). The speaker says 憂慮 ("worry"); R14 and Qwen3-ASR both transcribe 憂慮. The
reference has 擔憂. The released Small outputs 擔憂, along with the reference's spelling "tortoise" and the
unusual 攞餸, matching the reference exactly.

Findings:

1. The released checkpoint reproduces text that the audio does not support at roughly ten times the rate of an
   identically trained model. This indicates that it was trained on most of our test clips.
2. This is consistent with the paper's stated random split and does not imply that the paper's own reported
   scores were computed on seen data. It means the released checkpoint cannot be fairly compared with models
   trained on a speaker-disjoint split, so we exclude it from our rankings.
3. A random split places the same speakers in both training and test sets, which likely makes the paper's
   reported scores somewhat optimistic relative to a speaker-disjoint evaluation.

## 4. Best model

**Table 5.** Best systems on MCE test (greedy decoding unless stated), 95% speaker-level CI.

| Model | Clean MER | Paper-style MER |
|---|---|---|
| Qwen3-ASR-1.7B, zero-shot (Q1) | 10.66 (9.25 to 12.34) | 22.73 (21.19 to 24.37) |
| Whisper Large-v3, zero-shot, yue (Z3) | 25.76 (23.79 to 27.88) | 37.45 (35.44 to 39.66) |
| Whisper Medium, paper's recipe (R15) | 9.41 (8.16 to 10.95) | 12.85 (11.63 to 14.27) |
| Whisper Large-v3, LoRA r128 (R11) | 7.52 (6.34 to 8.99) | 11.36 (10.14 to 12.77) |
| Whisper Large-v3, LoRA r128, beam 5 | 7.38 (6.10 to 8.95) | 11.23 (9.91 to 12.77) |
| **Qwen3-ASR-1.7B, LoRA r128 (Q3)** | **6.32 (5.14 to 7.83)** | **10.36 (9.15 to 11.79)** |
| Qwen3-ASR-1.7B, LoRA r128, + Common Voice (Q4) | [pending] | [pending] |

Findings:

1. **Q3 is the best system**: 6.32 clean / 10.36 paper-style MER. It beats Large-v3 LoRA by 1.19 clean
   (CI 0.90 to 1.48), even when Large-v3 uses beam search (1.05, CI 0.64 to 1.57). It also beats Medium on the
   paper's recipe by 3.08 (CI 2.72 to 3.46).
2. Fine-tuning helps Qwen3-ASR substantially: 4.34 clean and 12.36 paper-style points over zero-shot.
3. Q3's paper-style MER (10.36) is lower than every fine-tuned result reported in the original paper (best
   14.28), on a stricter, speaker-disjoint test set.

## Limitations

- Most configurations were trained once. Seed variation is being measured for R14 and R15 [pending].
- The original Medium and Large recipes were not released. We assume the released Small recipe.
- Common Voice results use a 2,000-clip sample of the 5,604-clip test set.
- The quirk test shows exposure of the released checkpoint to our test clips. It cannot show which clips the
  original paper used for its own test set. We asked the authors for their split.
