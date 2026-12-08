# Cantonese-English Code-Switching ASR with Parameter-Efficient Fine-Tuning of Speech LLMs

Ziyue Fang, Columbia University. STAT UN3108 Applied Deep Learning and AI, final project, Fall 2026.

Report: [`report/group_topic_2page_report.pdf`](report/group_topic_2page_report.pdf) · Slides: [`poster/Ziyue_Fang_final_project_slides.pdf`](poster/Ziyue_Fang_final_project_slides.pdf)

## 1. Introduction

In Hong Kong, people switch between Cantonese and English inside a single sentence: "我聽日要 present 個 project"
("I have to present the project tomorrow"). This is called code-switching. Speech recognizers handle it badly:
Whisper Large-v3 gets about one token in four wrong on this kind of speech, zero-shot.

This project starts from a published result on the [MCE dataset](https://github.com/Shelton1013/Whisper_MCE)
(Whisper-MCE, Xie and Chen) and asks two questions:

1. Does their main claim reproduce: after fine-tuning, Whisper Small beats the larger Whisper Medium? If not, is
   Medium's loss caused by the model itself or by how it was trained?
2. Can a speech LLM (Qwen3-ASR) adapted with LoRA, a parameter-efficient method that trains a small fraction of the
   weights, beat every fine-tuned Whisper model?

Short answers: smaller was never better. The published result comes from training (most likely their Medium was
trained past its best epoch), not from model size. With training controlled, every step up in size lowers
the error, and LoRA-tuned
Qwen3-ASR-1.7B is the best system we trained, with 5.76 clean MER and 9.54 paper-style MER on the MCE test set.

## 2. Live demo

[`scripts/demo.py`](scripts/demo.py) opens a web page (Gradio). You record or upload a Cantonese-English sentence,
press **Transcribe**, and see two transcripts side by side:

- **Before:** Whisper Large-v3 zero-shot with the Cantonese token, greedy decoding, exactly as scored in the report.
- **After:** our best model, Qwen3-ASR-1.7B + LoRA (run Q10, epoch 2), beam search with 5 beams.

Backup clips from the MCE test set (where Whisper goes wrong and our model is exactly right) are one click away, in
case the microphone or room audio fails.

```bash
run_demo.bat              # Windows: local page at http://127.0.0.1:7860
run_demo.bat --share      # also a temporary public link (gradio.live), e.g. to present from another laptop
python scripts/demo.py --cpu   # no GPU: works, but takes several seconds per sentence
```

Needs about 8 GB of GPU memory and 10 to 30 seconds to load; then about 3 seconds per sentence. The LoRA adapter
(`runs/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5/epoch-2`, 750 MB) is not in the repository; train it with
`configs/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5.yaml` (Section 6). The backup clips need your own copy of MCE.
Presenting notes and a checklist are in [`docs/DEMO.md`](docs/DEMO.md).

There is also a web version: a static page in [`web/`](web/) hosted on Vercel at https://whisper-cantonese-cs-web.vercel.app, which sends audio to the models
running on the GPU PC (`scripts/demo_api.py`) through a Cloudflare tunnel. `scripts/start_web_demo.ps1` starts both;
see [`web/README.md`](web/README.md).

## 3. Chosen result

Whisper-MCE reports that fine-tuned **Whisper Small (14.28 MER) outperforms Whisper Medium (19.51 MER)** on MCE, a
surprising result since larger Whisper models are normally better. We re-trained both sizes on a matching split,
with our own recipe and with the recipe recovered from the authors' released Small checkpoint, and scored them with
speaker-level confidence intervals.

- Our Small with the paper's recipe scores 15.39 paper-style MER. Their 14.28 lies inside our interval
  (13.94 to 17.00), so **the Small result reproduces**.
- Our Medium scores 12.85, 6.7 points better than their 19.51, and Medium beats Small under every recipe and seed
  we tried. So **the Small-beats-Medium claim does not reproduce**.
- **Model or training?** Trained the same way and stopped at its best epoch (chosen on dev), Medium beats Small
  under every recipe and seed we tried, so the model is not the problem.
- **Which part of training? How long.** Training past the best epoch makes both sizes worse: validation loss is
  lowest at epoch 2 and then rises while training loss keeps falling (0.39 to 0.04). Our Medium scores 16.36 at
  its best epoch but 18.77 at its last, right next to their 19.51. Small trained to the end also gets worse
  (19.61 to 23.53) and still loses to Medium at the same epoch, so the published gap needs unequal stopping
  points: their released Small trained only about 1.3 epochs. Most of Medium's drop is formatting and script
  (paper-style +2.41) rather than recognition (clean +1.00). Their Medium recipe was never released, so this is
  the likely explanation, not proof.

## 4. GitHub contents

```
README.md       this file
LICENSE         MIT
report/         group_topic_2page_report.pdf (the 2-page report)
poster/         Ziyue_Fang_final_project_slides.pdf (the presentation slides)
docs/           DEMO.md (demo notes), results_draft.md (all tables and findings)
configs/        one YAML per training run (R* = Whisper, Q* = Qwen3-ASR)
data/           manifests/ (train/dev/test splits, no MCE transcripts), README with dataset notes
src/            code: textnorm.py (MER tokenization), mer.py (scoring), data.py, modeling.py
scripts/        code: training, evaluation, scoring, bootstrap, data preparation, demo
results/        metrics.json per run, worst20.jsonl error samples, bootstrap.md (all confidence intervals)
*.bat           the Windows job queues used to run the experiments
```

## 5. Re-implementation details

- **Data.** MCE: 14,051 read clips (34.8 h) from 159 speakers. Like Whisper-MCE, we split randomly by clip, 9:1
  train/test, with seed 42, then hold out 10% of train as dev: 11,381 / 1,265 / 1,405 clips. MCE sentences are
  unique, so no test sentence appears in training. Prior work did not release its split. A speaker-disjoint split
  (`data/manifests/speaker_split/`) is included for a harder check.
- **Metric.** Mixed error rate (MER): each Chinese character and each English word counts as one token.
  *Clean MER* lowercases, removes punctuation and converts all Chinese to one script, so it measures recognition.
  *Paper-style MER* scores the raw text, as Whisper-MCE did, so it also counts formatting and script choice.
- **Whisper.** Small, Medium and Large-v3, with full fine-tuning and LoRA (Hugging Face `transformers` and `peft`).
  The paper's recipe, recovered from the released Small checkpoint: LR 1e-4, 500 warmup steps, linear decay,
  1,000 steps, effective batch 64.
- **Qwen3-ASR.** Qwen3-ASR-1.7B and 0.6B with LoRA rank 128 on both the audio encoder and the language model,
  3 epochs, learning rate picked on dev (2.5e-5 out of 2e-4, 1e-4, 5e-5, 2.5e-5).
- **Selection and uncertainty.** Checkpoints are always picked on dev; the test set is scored once per system.
  95% confidence intervals come from a speaker-level bootstrap (10,000 draws). A difference counts only when the
  interval of the paired difference excludes zero.
- **Hardware.** One RTX 4070 Super (12 GB) on Windows. 8-bit optimizers (`bitsandbytes`) keep Medium and
  Large-v3 within memory.

## 6. Reproduction steps

MCE is for research use only, so this repository does **not** include its audio or transcripts. The manifests list
clip IDs, speakers, topics and durations, and a script adds the transcripts back from your own copy.

```bash
# 1. Data
python scripts/download_mce.py     # downloads the MCE zip from the authors' Google Drive link (3.0 GB)
python scripts/restore_text.py     # adds the transcripts to data/manifests/*.jsonl
# (scripts/prepare_data.py rebuilds the splits from scratch with the same seed)

# 2. Environments: one for Whisper and scoring, one for Qwen3-ASR (qwen-asr pins its own transformers)
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt bitsandbytes          # Whisper + scoring (setup_env.ps1 on Windows)
pip install qwen-asr peft bitsandbytes pyyaml         # Qwen3-ASR, in a separate environment

# 3. Whisper: train, pick the best checkpoint on dev, score the test set
python scripts/train.py configs/R14_small_paper_recipe.yaml
python scripts/evaluate.py --model openai/whisper-small --name R0a          # zero-shot

# 4. Qwen3-ASR + LoRA (Qwen environment), then score with the Whisper environment
python scripts/train_qwen3asr.py configs/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5.yaml
python scripts/score_hyps.py results/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5
python scripts/eval_qwen3asr.py --name Q1_qwen3asr-1.7b_yue --language Cantonese     # zero-shot
python scripts/eval_qwen3asr_adapter.py --adapter runs/Q10_qwen3asr-1.7b_lora_r128_lr2.5e-5/epoch-2 --name Q10_beam5 --beams 5

# 5. Confidence intervals for every run and comparison
python scripts/bootstrap.py
```

Runs resume automatically from their last checkpoint.

## 7. Results / insights

MCE test set, 1,405 clips. All 95% intervals are in [`results/bootstrap.md`](results/bootstrap.md); every table and
finding is in [`docs/results_draft.md`](docs/results_draft.md).

| Model | Adaptation | Clean MER | Paper-style MER |
|---|---|---|---|
| Whisper Small | zero-shot | 41.94 | 51.49 |
| Whisper Medium | zero-shot | 40.45 | 48.68 |
| Whisper Large-v3 (Cantonese token) | zero-shot | 25.76 | 37.45 |
| Qwen3-ASR-1.7B | zero-shot | 10.66 | 22.73 |
| Whisper Small | full fine-tune (paper's recipe) | 11.42 | 15.39 |
| Whisper Medium | full fine-tune (paper's recipe) | 9.41 | 12.85 |
| Whisper Medium | LoRA r128 | 8.26 | 13.89 |
| Whisper Large-v3 | LoRA r128 | 7.52 | 11.36 |
| Qwen3-ASR-1.7B | LoRA r128 | 6.20 | 10.08 |
| **Qwen3-ASR-1.7B, beam 5** | **LoRA r128** | **5.76** | **9.54** |
| *Whisper-MCE (prior work), best reported* | *full fine-tune* | *n/a* | *14.28* |

What we learned:

1. **The speech LLM starts far ahead and stays ahead.** Zero-shot Qwen3-ASR-1.7B (10.66) already beats fine-tuned
   Whisper Small. LoRA adds another 4.47 points, and the result beats Whisper Large-v3 LoRA by 1.61 clean MER
   (CI 1.24 to 2.10), both with beam search.
2. **Bigger is better when training is matched.** Medium beats Small, Large-v3 beats Medium, and Qwen 1.7B beats
   0.6B by 1.01 after LoRA.
3. **Training length, not size, explains the published result.** Picking the checkpoint on dev instead of training
   to the end is worth about 2.4 paper-style points for Medium. For Small, the learning rate alone moves clean MER
   by 3.33 points.
4. **The audio encoder needs adapting.** LoRA on the language model only costs 0.46 clean MER: the model has to
   change how it hears code-switched speech, not only how it writes it. Rank 32 ties rank 128, and adding Common
   Voice zh-HK data does not help.
5. **Two metrics tell different stories.** Some changes (like the paper's recipe for Medium) mainly improve
   formatting and script choice (paper-style MER), not recognition (clean MER). Report both.

## 8. Conclusion

A speech LLM adapted with LoRA, training a small fraction of its weights on one 12 GB GPU, recognizes
Cantonese-English code-switched speech better than every fully fine-tuned Whisper model we trained: 9.54
paper-style MER, 33% below the best published Whisper-MCE result (14.28) under the same kind of split. The prior
claim that Whisper Small beats Medium does not hold: smaller was never better; their Medium was most likely trained too long.

Limits: most configurations were trained once (seed variation is about 0.2 to 0.6 clean MER); the test speakers
also appear in training, as in prior work; prior work's split and Medium recipe were not released, so training length
is the likely cause, not proven; and MCE is read speech, so spontaneous conversation is untested. Next steps: a
speaker-disjoint test, conversational code-switched speech, and a smaller streaming model for live captions.

## 9. References

1. Xie and Chen. Developing a multilingual dataset and evaluation metrics for code-switching: A focus on Hong Kong's
   polylingual dynamics. [arXiv:2310.17953](https://arxiv.org/abs/2310.17953), 2025. (MCE dataset and
   Whisper-MCE.)
2. Radford et al. Robust speech recognition via large-scale weak supervision. ICML 2023. (Whisper,
   [arXiv:2212.04356](https://arxiv.org/abs/2212.04356).)
3. Qwen Team. Qwen3-ASR technical report. [arXiv:2601.21337](https://arxiv.org/abs/2601.21337), 2026.
   Model: [huggingface.co/Qwen/Qwen3-ASR-1.7B](https://huggingface.co/Qwen/Qwen3-ASR-1.7B).
4. Hu et al. LoRA: Low-rank adaptation of large language models. ICLR 2022.
   ([arXiv:2106.09685](https://arxiv.org/abs/2106.09685).)
5. Ardila et al. Common Voice: A massively-multilingual speech corpus.
   [arXiv:1912.06670](https://arxiv.org/abs/1912.06670), 2020.

## 10. Acknowledgements

The MCE dataset and Whisper-MCE are by Xie and Chen. Qwen3-ASR is by the Qwen team; Whisper is by OpenAI. Training
uses Hugging Face `transformers` and `peft`, and `bitsandbytes`. Thanks to the course staff, Chen Wang, Kenta
Takatsu and Irene Chang.
