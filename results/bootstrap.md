# Bootstrap 95% confidence intervals (test set: 1405 clips, 159 speakers, 10,000 draws)

## Each run

| Run | Clean MER | 95% CI (clips) | 95% CI (speakers) | Paper-style MER | 95% CI (clips) | 95% CI (speakers) |
|---|---|---|---|---|---|---|
| R0a | 41.94 | 39.95 to 44.25 | 39.40 to 44.81 | 51.49 | 49.57 to 53.78 | 48.99 to 54.31 |
| R0b | 40.45 | 38.56 to 42.69 | 38.10 to 43.12 | 48.68 | 47.01 to 50.65 | 46.49 to 51.08 |
| R1_small_full | 14.76 | 13.10 to 16.78 | 12.62 to 17.30 | 19.61 | 18.11 to 21.42 | 17.55 to 21.99 |
| R3_small_lora | 15.67 | 13.80 to 17.89 | 13.11 to 18.92 | 20.09 | 18.26 to 22.26 | 17.55 to 23.26 |
| R2_medium_full | 8.98 | 8.27 to 9.75 | 7.69 to 10.52 | 16.36 | 15.56 to 17.20 | 14.89 to 18.02 |
| R2b_medium_lora | 8.71 | 8.00 to 9.47 | 7.42 to 10.27 | 15.48 | 14.70 to 16.30 | 14.04 to 17.09 |
| R4_medium_lora_lr5e-5 | 9.76 | 8.62 to 11.27 | 8.11 to 11.80 | 17.74 | 16.59 to 19.17 | 15.98 to 19.77 |
| R6a_medium_lora_r8 | 9.61 | 8.81 to 10.49 | 8.19 to 11.27 | 17.22 | 16.35 to 18.12 | 15.66 to 18.93 |
| R6b_medium_lora_r128 | 8.26 | 7.56 to 9.01 | 6.99 to 9.82 | 13.89 | 13.14 to 14.67 | 12.54 to 15.41 |
| B1_R6b_beam5 | 7.80 | 7.05 to 8.64 | 6.52 to 9.36 | 12.96 | 12.07 to 14.04 | 11.56 to 14.60 |
| Z3_large-v3_yue | 25.76 | 24.26 to 27.34 | 23.79 to 27.88 | 37.45 | 36.01 to 39.01 | 35.44 to 39.66 |
| R11_large-v3_lora_r128 | 7.52 | 6.85 to 8.24 | 6.34 to 8.99 | 11.36 | 10.65 to 12.10 | 10.14 to 12.77 |
| R11_beam5 | 7.38 | 6.58 to 8.30 | 6.10 to 8.95 | 11.23 | 10.39 to 12.20 | 9.91 to 12.77 |
| R12_medium_full_specaug | 9.42 | 8.45 to 10.61 | 7.92 to 11.25 | 16.41 | 15.41 to 17.55 | 14.81 to 18.26 |
| R2_epoch5_last | 9.98 | 8.77 to 11.73 | 8.23 to 12.14 | 18.77 | 17.52 to 20.48 | 16.91 to 21.00 |
| Q1_qwen3asr-1.7b_yue | 10.66 | 9.89 to 11.47 | 9.25 to 12.34 | 22.73 | 21.84 to 23.64 | 21.19 to 24.37 |
| Q3_qwen3asr-1.7b_lora_r128 | 6.32 | 5.66 to 7.05 | 5.14 to 7.83 | 10.36 | 9.67 to 11.10 | 9.15 to 11.79 |
| P1_paper_small_released | 5.98 | 5.27 to 6.75 | 4.83 to 7.40 | 8.94 | 8.20 to 9.73 | 7.77 to 10.35 |
| R14_small_paper_recipe | 11.42 | 10.54 to 12.40 | 9.99 to 13.08 | 15.39 | 14.51 to 16.35 | 13.94 to 17.00 |
| R15_medium_paper_recipe | 9.41 | 8.71 to 10.15 | 8.16 to 10.95 | 12.85 | 12.14 to 13.59 | 11.63 to 14.27 |
| R16_small_paper_recipe_mce_cv | 11.97 | 10.82 to 13.42 | 10.25 to 14.05 | 16.11 | 15.01 to 17.42 | 14.42 to 18.11 |
| R14s2_small_paper_recipe_seed2 | 10.87 | 10.12 to 11.67 | 9.53 to 12.46 | 14.86 | 14.08 to 15.65 | 13.52 to 16.38 |
| B2_Q3_greedy_bs8 | 6.30 | 5.63 to 7.03 | 5.11 to 7.81 | 10.35 | 9.65 to 11.09 | 9.14 to 11.79 |
| B3_Q3_beam5 | 6.05 | 5.39 to 6.77 | 4.87 to 7.57 | 10.05 | 9.38 to 10.79 | 8.84 to 11.51 |
| R15s2_medium_paper_recipe_seed2 | 9.26 | 8.56 to 10.00 | 8.02 to 10.77 | 12.98 | 12.27 to 13.73 | 11.76 to 14.39 |
| Q8_qwen3asr-1.7b_lora_r128_lr5e-5 | 6.09 | 5.43 to 6.81 | 4.89 to 7.60 | 10.03 | 9.35 to 10.76 | 8.82 to 11.49 |
| Q9_qwen3asr-1.7b_lora_r128_lr2e-4 | 7.27 | 6.57 to 8.03 | 6.03 to 8.83 | 11.28 | 10.56 to 12.05 | 10.01 to 12.79 |
| Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | 6.20 | 5.51 to 6.95 | 5.00 to 7.72 | 10.08 | 9.38 to 10.84 | 8.85 to 11.54 |
| Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5_beam5 | 5.76 | 5.11 to 6.47 | 4.61 to 7.26 | 9.54 | 8.87 to 10.27 | 8.38 to 10.98 |
| Q4_qwen3asr-1.7b_lora_r128_mce_cv | 6.18 | 5.53 to 6.91 | 4.99 to 7.70 | 9.88 | 9.21 to 10.61 | 8.69 to 11.33 |
| Q1s_qwen3asr-0.6b_yue | 13.86 | 13.00 to 14.76 | 12.26 to 15.66 | 28.72 | 27.79 to 29.66 | 27.17 to 30.39 |
| Q5_qwen3asr-0.6b_lora_r128 | 7.21 | 6.53 to 7.95 | 5.99 to 8.74 | 11.25 | 10.54 to 11.99 | 10.01 to 12.71 |
| Q6_qwen3asr-1.7b_lora_r32 | 6.21 | 5.55 to 6.93 | 5.01 to 7.72 | 10.29 | 9.60 to 11.03 | 9.07 to 11.75 |
| Q7_qwen3asr-1.7b_lora_r128_llm_only | 6.66 | 5.97 to 7.41 | 5.42 to 8.23 | 10.55 | 9.83 to 11.30 | 9.31 to 12.02 |

## Differences (A minus B; positive means B is better)

| Question | A | B | Clean diff | 95% CI (clips) | 95% CI (speakers) | Paper-style diff | 95% CI (clips) | 95% CI (speakers) |
|---|---|---|---|---|---|---|---|---|
| Medium beats Small (both full fine-tune)? The paper's comparison | R1_small_full | R2_medium_full | +5.77 | 4.43 to 7.47 | 4.38 to 7.57 | +3.25 | 1.95 to 4.81 | 1.77 to 5.00 |
| Medium beats Small (both LoRA r32)? | R3_small_lora | R2b_medium_lora | +6.96 | 5.34 to 8.93 | 5.09 to 9.67 | +4.61 | 2.96 to 6.56 | 2.66 to 7.18 |
| Small: full fine-tune vs LoRA | R1_small_full | R3_small_lora | -0.92 | -2.80 to 0.71 | -3.36 to 0.89 | -0.48 | -2.13 to 0.93 | -2.64 to 1.07 |
| Medium: LoRA r32 beats full fine-tune? | R2_medium_full | R2b_medium_lora | +0.27 | 0.06 to 0.49 | 0.06 to 0.50 | +0.88 | 0.51 to 1.24 | 0.47 to 1.29 |
| Medium: LoRA r128 beats full fine-tune? | R2_medium_full | R6b_medium_lora_r128 | +0.72 | 0.49 to 0.97 | 0.48 to 0.98 | +2.47 | 2.05 to 2.90 | 1.99 to 2.96 |
| Rank 128 beats rank 32? | R2b_medium_lora | R6b_medium_lora_r128 | +0.45 | 0.24 to 0.67 | 0.22 to 0.69 | +1.59 | 1.24 to 1.96 | 1.21 to 1.98 |
| Rank 32 beats rank 8? | R6a_medium_lora_r8 | R2b_medium_lora | +0.90 | 0.53 to 1.41 | 0.52 to 1.42 | +1.74 | 1.25 to 2.27 | 1.23 to 2.29 |
| LR 1e-4 beats LR 5e-5? | R4_medium_lora_lr5e-5 | R2b_medium_lora | +1.05 | 0.33 to 2.32 | 0.33 to 2.37 | +2.26 | 1.49 to 3.48 | 1.48 to 3.55 |
| Beam search beats greedy (R6b)? | R6b_medium_lora_r128 | B1_R6b_beam5 | +0.46 | 0.17 to 0.67 | 0.18 to 0.68 | +0.93 | 0.26 to 1.37 | 0.28 to 1.39 |
| Large-v3 beats Medium (both LoRA r128, greedy)? | R6b_medium_lora_r128 | R11_large-v3_lora_r128 | +0.74 | 0.49 to 0.99 | 0.48 to 1.00 | +2.52 | 2.10 to 2.95 | 2.09 to 3.00 |
| Large-v3 beats Medium (both LoRA r128, beam 5)? | B1_R6b_beam5 | R11_beam5 | +0.43 | 0.15 to 0.69 | 0.14 to 0.69 | +1.73 | 1.34 to 2.14 | 1.35 to 2.12 |
| Beam search beats greedy (R11)? | R11_large-v3_lora_r128 | R11_beam5 | +0.14 | -0.31 to 0.42 | -0.33 to 0.45 | +0.14 | -0.40 to 0.47 | -0.41 to 0.49 |
| SpecAugment helps Medium full fine-tune? | R2_medium_full | R12_medium_full_specaug | -0.44 | -1.37 to 0.13 | -1.41 to 0.12 | -0.05 | -0.94 to 0.57 | -1.00 to 0.59 |
| Picking the best epoch on dev beats taking the last (R2)? | R2_epoch5_last | R2_medium_full | +1.00 | 0.24 to 2.32 | 0.24 to 2.32 | +2.42 | 1.60 to 3.75 | 1.59 to 3.76 |
| Fine-tuning helps Qwen3-ASR? | Q1_qwen3asr-1.7b_yue | Q3_qwen3asr-1.7b_lora_r128 | +4.34 | 3.90 to 4.79 | 3.78 to 4.92 | +12.36 | 11.62 to 13.13 | 11.30 to 13.43 |
| Qwen3-ASR LoRA beats Large-v3 LoRA (both greedy)? | R11_large-v3_lora_r128 | Q3_qwen3asr-1.7b_lora_r128 | +1.19 | 0.92 to 1.46 | 0.90 to 1.48 | +1.00 | 0.65 to 1.34 | 0.65 to 1.35 |
| Qwen3-ASR LoRA (greedy) beats Large-v3 LoRA (beam 5)? | R11_beam5 | Q3_qwen3asr-1.7b_lora_r128 | +1.05 | 0.67 to 1.56 | 0.64 to 1.57 | +0.86 | 0.39 to 1.47 | 0.40 to 1.48 |
| Paper's recipe (LR 1e-4, 1000 steps x 64) beats ours for Small (LR 1e-5)? | R1_small_full | R14_small_paper_recipe | +3.33 | 1.98 to 4.96 | 1.98 to 5.04 | +4.21 | 2.97 to 5.68 | 2.95 to 5.75 |
| Small on the paper's recipe beats our Medium full fine-tune? | R2_medium_full | R14_small_paper_recipe | -2.44 | -3.13 to -1.88 | -3.09 to -1.89 | +0.96 | 0.20 to 1.66 | 0.11 to 1.84 |
| Medium beats Small on the paper's recipe? | R14_small_paper_recipe | R15_medium_paper_recipe | +2.02 | 1.49 to 2.68 | 1.49 to 2.65 | +2.54 | 1.99 to 3.19 | 2.00 to 3.16 |
| Paper's recipe beats ours for Medium (LR 1e-4 vs 1e-5)? | R2_medium_full | R15_medium_paper_recipe | -0.42 | -0.74 to -0.10 | -0.77 to -0.07 | +3.50 | 2.98 to 4.04 | 2.80 to 4.27 |
| Q3 still beats Medium on the paper's recipe? | R15_medium_paper_recipe | Q3_qwen3asr-1.7b_lora_r128 | +3.08 | 2.76 to 3.40 | 2.72 to 3.46 | +2.49 | 2.07 to 2.90 | 2.07 to 2.91 |
| Adding Common Voice train+dev helps Small on MCE test? | R14_small_paper_recipe | R16_small_paper_recipe_mce_cv | -0.55 | -1.61 to 0.34 | -1.74 to 0.37 | -0.72 | -1.68 to 0.12 | -1.79 to 0.15 |
| Seed variation: Small, paper recipe, seed 1 vs seed 2 | R14_small_paper_recipe | R14s2_small_paper_recipe_seed2 | +0.55 | 0.03 to 1.22 | 0.06 to 1.20 | +0.54 | 0.02 to 1.18 | 0.06 to 1.13 |
| Beam search beats greedy (Q3, same batch size)? | B2_Q3_greedy_bs8 | B3_Q3_beam5 | +0.25 | 0.14 to 0.36 | 0.13 to 0.39 | +0.30 | 0.14 to 0.45 | 0.12 to 0.49 |
| Q3 beam 5 beats Large-v3 LoRA beam 5? | R11_beam5 | B3_Q3_beam5 | +1.32 | 0.96 to 1.83 | 0.94 to 1.84 | +1.17 | 0.70 to 1.77 | 0.70 to 1.80 |
| Paper's released Small beats Q3 (likely trained on our test clips)? | Q3_qwen3asr-1.7b_lora_r128 | P1_paper_small_released | +0.35 | -0.13 to 0.76 | -0.14 to 0.78 | +1.42 | 0.83 to 1.96 | 0.83 to 1.98 |
| Seed variation: Medium, paper recipe, seed 1 vs seed 2 | R15_medium_paper_recipe | R15s2_medium_paper_recipe_seed2 | +0.15 | -0.11 to 0.40 | -0.11 to 0.42 | -0.13 | -0.45 to 0.19 | -0.45 to 0.20 |
| Qwen LR 1e-4 beats 2e-4? | Q9_qwen3asr-1.7b_lora_r128_lr2e-4 | Q3_qwen3asr-1.7b_lora_r128 | +0.95 | 0.66 to 1.24 | 0.62 to 1.28 | +0.92 | 0.60 to 1.25 | 0.58 to 1.27 |
| Qwen LR 5e-5 beats 1e-4? | Q3_qwen3asr-1.7b_lora_r128 | Q8_qwen3asr-1.7b_lora_r128_lr5e-5 | +0.23 | 0.05 to 0.42 | 0.06 to 0.41 | +0.33 | 0.10 to 0.57 | 0.11 to 0.55 |
| Qwen LR 2.5e-5 beats 5e-5? | Q8_qwen3asr-1.7b_lora_r128_lr5e-5 | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | -0.11 | -0.36 to 0.12 | -0.37 to 0.13 | -0.05 | -0.33 to 0.22 | -0.34 to 0.22 |
| Qwen LR 2.5e-5 (picked on dev) beats 1e-4? | Q3_qwen3asr-1.7b_lora_r128 | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | +0.13 | -0.16 to 0.39 | -0.14 to 0.38 | +0.28 | -0.04 to 0.58 | -0.04 to 0.58 |
| Beam search beats greedy (Q10)? | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5_beam5 | +0.44 | 0.24 to 0.67 | 0.22 to 0.70 | +0.54 | 0.31 to 0.79 | 0.29 to 0.82 |
| Q10 beam 5 beats Q3 beam 5 (new best vs old best)? | B3_Q3_beam5 | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5_beam5 | +0.29 | 0.10 to 0.49 | 0.13 to 0.47 | +0.51 | 0.27 to 0.76 | 0.29 to 0.74 |
| Q10 beam 5 beats Large-v3 LoRA beam 5 (best Qwen vs best Whisper)? | R11_beam5 | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5_beam5 | +1.61 | 1.26 to 2.08 | 1.24 to 2.10 | +1.68 | 1.22 to 2.25 | 1.19 to 2.29 |
| Adding Common Voice train+dev helps Qwen on MCE test? | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | Q4_qwen3asr-1.7b_lora_r128_mce_cv | +0.02 | -0.23 to 0.28 | -0.21 to 0.27 | +0.20 | -0.11 to 0.52 | -0.11 to 0.52 |
| Qwen 1.7B beats 0.6B (both LoRA r128)? | Q5_qwen3asr-0.6b_lora_r128 | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | +1.01 | 0.71 to 1.30 | 0.71 to 1.32 | +1.17 | 0.83 to 1.52 | 0.83 to 1.52 |
| Qwen 1.7B beats 0.6B (both zero-shot)? | Q1s_qwen3asr-0.6b_yue | Q1_qwen3asr-1.7b_yue | +3.19 | 2.74 to 3.63 | 2.63 to 3.80 | +5.99 | 5.23 to 6.74 | 4.99 to 7.02 |
| Fine-tuning helps Qwen 0.6B? | Q1s_qwen3asr-0.6b_yue | Q5_qwen3asr-0.6b_lora_r128 | +6.65 | 6.12 to 7.19 | 5.85 to 7.50 | +17.46 | 16.67 to 18.26 | 16.21 to 18.72 |
| Qwen LoRA rank 128 beats rank 32? | Q6_qwen3asr-1.7b_lora_r32 | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | +0.01 | -0.24 to 0.23 | -0.25 to 0.24 | +0.21 | -0.07 to 0.47 | -0.06 to 0.46 |
| Adapting the audio encoder too beats LLM-only LoRA? | Q7_qwen3asr-1.7b_lora_r128_llm_only | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | +0.46 | 0.19 to 0.72 | 0.19 to 0.75 | +0.47 | 0.17 to 0.76 | 0.16 to 0.78 |
| Medium beats Small on the paper's recipe (seed 2)? | R14s2_small_paper_recipe_seed2 | R15s2_medium_paper_recipe_seed2 | +1.61 | 1.28 to 1.95 | 1.27 to 1.96 | +1.87 | 1.48 to 2.28 | 1.43 to 2.34 |
| Fine-tuning helps Qwen 1.7B (Q10)? | Q1_qwen3asr-1.7b_yue | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | +4.47 | 4.02 to 4.92 | 3.91 to 5.05 | +12.64 | 11.88 to 13.40 | 11.56 to 13.74 |
| Q10 beats Large-v3 LoRA (both greedy)? | R11_large-v3_lora_r128 | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | +1.32 | 1.00 to 1.62 | 0.98 to 1.66 | +1.28 | 0.90 to 1.65 | 0.84 to 1.69 |
| Q10 beats the best full fine-tuned Whisper (Medium, paper recipe)? | R15_medium_paper_recipe | Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5 | +3.21 | 2.85 to 3.56 | 2.81 to 3.61 | +2.77 | 2.34 to 3.18 | 2.30 to 3.23 |
