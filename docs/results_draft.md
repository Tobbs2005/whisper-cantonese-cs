# Cantonese-English Code-Switching ASR with Parameter-Efficient Fine-Tuning of Speech LLMs

## Results (draft)

Status: draft for Ziyue Fang's write-up. All runs are finished (Nov 27). Sources: `results/bootstrap.md`, `results/quirk_check.md`,
`results/*/checkpoint_scores.json`, `results/P1_paper_small_released/NOTES.md`.

### Setup in brief

- **Data.** MCE (14,051 clips). Our split is random by clip (seed 42), like prior work's 9:1 split: 11,381 train,
  1,265 dev, 1,405 test. All 159 test speakers also appear in training. MCE sentences are unique (14,048 of
  14,051), so no test sentence appears in the training set. Prior work did not release its split.
- **Metric.** Mixed error rate (MER): each Chinese character and each English word is one token. *Clean MER*
  (one script, lowercased, punctuation removed) measures recognition. *Paper-style MER* (raw text, as scored
  by Whisper-MCE) also penalises formatting and script choice.
- **Uncertainty.** 95% bootstrap confidence intervals (10,000 draws) resampled over speakers. A comparison
  counts as significant when the interval of the paired difference excludes zero.
- **Selection.** Checkpoints are always picked on the MCE dev set. The test set is used once per system.

---

## 1. Main results

**Table 1.** MCE test MER (%), 95% speaker-level CI. Greedy decoding unless stated.

| Model | Params | Adaptation | Clean MER | Paper-style MER |
|---|---|---|---|---|
| Whisper Small | 244M | zero-shot | 41.94 (39.40 to 44.81) | 51.49 (48.99 to 54.31) |
| Whisper Medium | 769M | zero-shot | 40.45 (38.10 to 43.12) | 48.68 (46.49 to 51.08) |
| Whisper Large-v3 (yue) | 1.55B | zero-shot | 25.76 (23.79 to 27.88) | 37.45 (35.44 to 39.66) |
| Qwen3-ASR-0.6B | 0.6B | zero-shot | 13.86 (12.26 to 15.66) | 28.72 (27.17 to 30.39) |
| Qwen3-ASR-1.7B | 1.7B | zero-shot | 10.66 (9.25 to 12.34) | 22.73 (21.19 to 24.37) |
| Whisper Small (R14) | 244M | full fine-tune | 11.42 (9.99 to 13.08) | 15.39 (13.94 to 17.00) |
| Whisper Medium (R15) | 769M | full fine-tune | 9.41 (8.16 to 10.95) | 12.85 (11.63 to 14.27) |
| Whisper Medium (R6b) | 769M | LoRA r128 | 8.26 (6.99 to 9.82) | 13.89 (12.54 to 15.41) |
| Whisper Large-v3 (R11) | 1.55B | LoRA r128 | 7.52 (6.34 to 8.99) | 11.36 (10.14 to 12.77) |
| Whisper Large-v3 (R11), beam 5 | 1.55B | LoRA r128 | 7.38 (6.10 to 8.95) | 11.23 (9.91 to 12.77) |
| Qwen3-ASR-0.6B (Q5) | 0.6B | LoRA r128 | 7.21 (5.99 to 8.74) | 11.25 (10.01 to 12.71) |
| Qwen3-ASR-1.7B (Q3), LR 1e-4 | 1.7B | LoRA r128 | 6.32 (5.14 to 7.83) | 10.36 (9.15 to 11.79) |
| Qwen3-ASR-1.7B (Q10), LR 2.5e-5 | 1.7B | LoRA r128 | 6.20 (5.00 to 7.72) | 10.08 (8.85 to 11.54) |
| Qwen3-ASR-1.7B + Common Voice (Q4) | 1.7B | LoRA r128 | 6.18 (4.99 to 7.70) | 9.88 (8.69 to 11.33) |
| **Qwen3-ASR-1.7B (Q10), beam 5** | 1.7B | **LoRA r128** | **5.76 (4.61 to 7.26)** | **9.54 (8.38 to 10.98)** |
| *Whisper-MCE (prior work), best reported* | 244M | full fine-tune | n/a | *14.28* (random split) |

Findings:

1. **LoRA-tuned Qwen3-ASR-1.7B is the best system**: 5.76 clean / 9.54 paper-style MER (Q10, LR 2.5e-5 picked
   on dev, beam 5).
   - With beam search on both, it beats Whisper Large-v3 LoRA by 1.61 clean MER (CI 1.24 to 2.10) and 1.68
     paper-style (CI 1.19 to 2.29). With greedy decoding on both, by 1.32 (CI 0.98 to 1.66).
   - It beats the best full fine-tuned Whisper (Medium, R15) by 3.21 (CI 2.81 to 3.61), both greedy.
   - Beam search adds 0.44 clean (CI 0.22 to 0.70) over greedy. Q10 beam 5 beats Q3 beam 5 (6.05) by 0.29
     (CI 0.13 to 0.47).
2. **The speech LLM starts far ahead.** Zero-shot Qwen3-ASR-1.7B (10.66) is already better than fine-tuned
   Whisper Small. LoRA still adds 4.47 clean (CI 3.91 to 5.05) and 12.64 paper-style points.
3. **Lower than every prior result.** The best paper-style MER (9.54) is 33% below the best published
   Whisper-MCE result (14.28), under the same kind of split (random by clip, test speakers seen in training).

## 2. Parameter-efficient fine-tuning of the speech LLM

**Table 2a.** Learning rate (1.7B, LoRA r128, 3 epochs, greedy). The rate was picked by best dev MER.

| Run | Learning rate | Best dev MER | Test clean / paper-style |
|---|---|---|---|
| Q9 | 2e-4 | 7.43 | 7.27 / 11.28 |
| Q3 | 1e-4 | 6.40 | 6.32 / 10.36 |
| Q8 | 5e-5 | 6.33 | 6.09 / 10.03 |
| **Q10** | **2.5e-5** | **6.11** | 6.20 / 10.08 |

Paired test differences (clean, CI): 2e-4 to 1e-4 +0.95 (0.62 to 1.28); 1e-4 to 5e-5 +0.23 (0.06 to 0.41);
5e-5 to 2.5e-5 -0.11 (-0.37 to 0.13, not significant); 1e-4 to 2.5e-5 +0.13 (-0.14 to 0.38, not significant).

**Table 2b.** Qwen3-ASR ablations (MCE test, greedy). All differ from Q10 in one setting and use its learning
rate (2.5e-5). Positive differences mean Q10 is better.

| Run | Change from Q10 | Best dev MER | Clean / paper-style MER | Clean diff (CI) | Paper-style diff (CI) |
|---|---|---|---|---|---|
| Q10 | none (1.7B, LoRA r128, audio encoder + LLM) | 6.11 | 6.20 / 10.08 | | |
| Q5 | 0.6B model | 7.38 | 7.21 / 11.25 | +1.01 (0.71 to 1.32) | +1.17 (0.83 to 1.52) |
| Q7 | LoRA on the language model only (audio encoder frozen) | 6.77 | 6.66 / 10.55 | +0.46 (0.19 to 0.75) | +0.47 (0.16 to 0.78) |
| Q6 | LoRA rank 32 | 6.29 | 6.21 / 10.29 | +0.01 (-0.25 to 0.24) | +0.21 (-0.06 to 0.46) |
| Q4 | + Common Voice zh-HK train and dev (14,056 clips) | 6.11 | 6.18 / 9.88 | -0.02 (-0.27 to 0.21) | -0.20 (-0.52 to 0.11) |

Findings:

1. **Model size matters.** 1.7B beats 0.6B by 1.01 after LoRA, and by 3.19 zero-shot (CI 2.63 to 3.80).
   LoRA helps the 0.6B model more (+6.65, CI 5.85 to 7.50) but does not close the gap.
2. **The audio encoder needs adapting.** Freezing it costs 0.46 clean MER: the model must adapt how it hears
   code-switched speech, not only how it writes it.
3. **Rank 32 is enough.** It ties rank 128 on clean MER with a quarter of the adapter size (peak GPU memory
   6.7 GB vs 7.6 GB).
4. **Common Voice does not help** on MCE, matching the Whisper Small result (Section 3.3).
5. **Learning rate.** 2e-4 is clearly too high. Any rate from 2.5e-5 to 5e-5 works equally well on test; dev
   picked 2.5e-5.

## 3. Analysis with Whisper baselines

### 3.1 Model size: larger is better under matched training

Whisper-MCE reported that fine-tuned Small (14.28) outperforms Medium (19.51). We trained both sizes with two
recipes: ours (LR 1e-5, best epoch on dev) and the recipe recovered from the authors' released Small checkpoint
(LR 1e-4, 500 warmup steps, linear decay, 1,000 steps, effective batch 64).

**Table 3.** Small vs Medium. Positive differences mean Medium is better.

| Recipe | Small | Medium | Clean diff (CI) | Paper-style diff (CI) |
|---|---|---|---|---|
| Ours (R1 vs R2) | 14.76 / 19.61 | 8.98 / 16.36 | +5.77 (4.38 to 7.57) | +3.25 (1.77 to 5.00) |
| Paper's (R14 vs R15) | 11.42 / 15.39 | 9.41 / 12.85 | +2.02 (1.49 to 2.65) | +2.54 (2.00 to 3.16) |
| Paper's, seed 2 (R14s2 vs R15s2) | 10.87 / 14.86 | 9.26 / 12.98 | +1.61 (1.27 to 1.96) | +1.87 (1.43 to 2.34) |

Findings:

1. **Medium beats Small under every recipe we tried**, with every interval excluding zero.
2. Within Whisper, the ranking continues upward: Large-v3 LoRA beats Medium LoRA by 0.74 clean
   (CI 0.48 to 1.00).
3. With the paper's recipe, our Small (15.39) reproduces their reported 14.28, which lies inside our interval
   (13.94 to 17.00). Our Medium (12.85) is 6.7 points better than their reported 19.51, so their Medium
   result does not reproduce. Their Medium recipe was not released.
4. Medium was still improving at step 1,000 (dev MER 9.91 at step 900, 9.63 at step 1,000). A fixed
   1,000-step budget therefore favours the smaller model.

### 3.2 Training recipe

**Table 4.** Whisper ablations (MCE test, clean / paper-style MER). Positive differences mean the second
setting is better.

| Comparison | Setting A | Setting B | Clean diff (CI) | Paper-style diff (CI) |
|---|---|---|---|---|
| Small: LR 1e-5 vs paper's LR 1e-4 recipe | 14.76 / 19.61 | 11.42 / 15.39 | +3.33 (1.98 to 5.04) | +4.21 (2.95 to 5.75) |
| Medium: LR 1e-5 vs paper's recipe | 8.98 / 16.36 | 9.41 / 12.85 | -0.42 (-0.77 to -0.07) | +3.50 (2.80 to 4.27) |
| Medium: full fine-tune vs LoRA r32 | 8.98 / 16.36 | 8.71 / 15.48 | +0.27 (0.06 to 0.50) | +0.88 (0.47 to 1.29) |
| Medium: full fine-tune vs LoRA r128 | 8.98 / 16.36 | 8.26 / 13.89 | +0.72 (0.48 to 0.98) | +2.47 (1.99 to 2.96) |
| Medium LoRA: rank 8 vs 32 | 9.61 / 17.22 | 8.71 / 15.48 | +0.90 (0.52 to 1.42) | +1.74 (1.23 to 2.29) |
| Medium LoRA: rank 32 vs 128 | 8.71 / 15.48 | 8.26 / 13.89 | +0.45 (0.22 to 0.69) | +1.59 (1.21 to 1.98) |
| Medium LoRA: LR 5e-5 vs 1e-4 | 9.76 / 17.74 | 8.71 / 15.48 | +1.05 (0.33 to 2.37) | +2.26 (1.48 to 3.55) |
| Medium full: no SpecAugment vs SpecAugment | 8.98 / 16.36 | 9.42 / 16.41 | -0.44 (-1.41 to 0.12) | -0.05 (-1.00 to 0.59) |
| Medium LoRA r128: greedy vs beam 5 | 8.26 / 13.89 | 7.80 / 12.96 | +0.46 (0.18 to 0.68) | +0.93 (0.28 to 1.39) |

(CIs are speaker-level, from `results/bootstrap.md`.)

Findings:

1. **LoRA matches or beats full fine-tuning** for Medium, and higher rank helps steadily (8 < 32 < 128).
   This motivates LoRA r128 as the default for the speech LLM.
2. The learning rate matters more than model size for Small: LR 1e-5 undertrains it.
3. For Medium, the paper's recipe mainly improves paper-style MER (formatting and script), not clean MER.
4. SpecAugment did not help. Beam search gives a small, consistent gain.

### 3.3 Extra data: Common Voice zh-HK

R16 repeats R14 with Common Voice zh-HK train and dev (14,056 clips) added to training.

**Table 5.** R16 per-checkpoint scores (clean MER).

| Step | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | 900 | 1000 |
|---|---|---|---|---|---|---|---|---|---|---|
| Common Voice test | 25.78 | 17.10 | 39.36 | 19.54 | 30.80 | 30.90 | 18.90 | 16.69 | 15.35 | 14.08 |
| MCE test | 23.87 | 18.08 | 17.84 | 18.64 | 22.45 | 18.19 | 16.36 | 12.97 | 12.06 | 12.38 |

Findings:

1. **Common Voice does not help Whisper Small on MCE**: R16 scores 11.97 / 16.11 against R14's 11.42 / 15.39.
   The difference (-0.55 clean, CI -1.74 to 0.37) is not significant.
2. Selecting the checkpoint by Common Voice test or by MCE dev picks the same step (1,000).
3. Training on the mixed data is unstable around the learning-rate peak (Common Voice test MER 39.36 at step 300).
4. The same holds for the speech LLM: Q4 vs Q10 differs by 0.02 clean (CI -0.27 to 0.21, Table 2b).

Footnote: R16's `best/` model scores 11.97 when evaluated at the end of training and 12.38 when checkpoint-1000
is rescored by `score_checkpoints.py`, likely due to batching differences in generation. Table 5 uses the
second path throughout.

## 4. Comparison with prior work

The released Whisper-MCE Small checkpoint scores 5.98 clean / 8.94 paper-style on our test set, better than
every system above. Because prior work used a random split, we tested whether that checkpoint had been trained
on our test clips.

- **Quirk test.** No MCE test sentence appears in our training data, so a model that has not heard a clip can
  produce a reference token only by recognising it in the audio. We collected 1,550 reference tokens that all
  seven of our fine-tuned models get wrong. The control is R14: same base model and recipe, trained only on our
  split.

**Table 6.** Share of hard reference tokens reproduced (%), 95% speaker-level CI.

| Model | All hard tokens | Tokens the speaker uses in no other clip |
|---|---|---|
| R14 (same model and recipe, our split) | 2.5 (1.6 to 3.8) | 1.6 (0.6 to 2.9) |
| Released Whisper-MCE Small | 20.8 (15.7 to 27.4) | 29.2 (23.7 to 35.4) |

- **Consensus test.** At 954 positions, four strong models that never heard the test clips agree on a token that
  differs from the reference, usually because the speaker deviated from the written prompt. R14 writes the
  reference token at 4.3% of these positions. The released checkpoint writes it at 21.7%.
- **Example (clip 101_18).** The speaker says 憂慮 ("worry"); R14 and Qwen3-ASR both transcribe 憂慮. The
  reference has 擔憂, and the released checkpoint outputs 擔憂, matching the reference exactly.

Findings:

1. The released checkpoint reproduces text that the audio does not support at roughly ten times the rate of an
   identically trained model, indicating it was trained on most of our test clips.
2. This follows from the random split described in prior work. It does not imply that prior work's own reported
   scores were computed on seen data, but it means the released checkpoint cannot be ranked against systems
   trained on our split, whose test clips it has heard. We therefore compare against prior work's reported
   numbers only.
3. The released checkpoint's scores on Common Voice zh-HK (4.06 / 4.54 clean MER on train / dev, 10.17 on test,
   21.57 on "other") are consistent with Common Voice train and dev also having been used in training.

## Limitations

- Most configurations were trained once. Seed variation, measured on the paper's recipe, is 0.55 clean MER
  for Whisper Small (CI 0.06 to 1.20) and 0.15 for Medium (CI -0.11 to 0.42, not significant). Qwen
  differences below about 0.3 should be read with this in mind.
- The learning rate picked on dev (2.5e-5) is not significantly better than 5e-5 on test.
- Prior work's Medium and Large recipes were not released. We assume the released Small recipe.
- Common Voice test results use a 2,000-clip sample of the 5,604-clip test set.
- The quirk test shows the released checkpoint was exposed to our test clips. It cannot reveal prior work's own
  test split. We asked the authors for their split.
- All results are on read speech from one dataset (MCE). Spontaneous conversational speech is untested.
