# Data

## MCE (real speech)

- Source: [Whisper-MCE repo](https://github.com/Shelton1013/Whisper_MCE), [Google Drive zip](https://drive.google.com/file/d/1CFgHxTzYBKnIkRVBdCwlJXahZq3Zi87B/view?usp=sharing) (3.0 GB).
- License: research use only. The audio is never committed or re-uploaded; `data/raw/` is git-ignored.
- Get it: `python scripts/download_mce.py`, then `python scripts/prepare_data.py`.

What's inside (checked Nov 2026):

- 159 speaker folders `Audio/<k>_MCE/<k>_<i>.wav`, 16 kHz mono, 14,051 clips, 34.8 h, average 9 s, max 19.6 s.
- `Text/data_<k>.csv` (GB18030 encoded): columns `Topic, Instance`; row `i` is the transcript of `<k>_<i>.wav`.
- Speaker 85 has a transcript CSV but no audio, so it is skipped.
- Transcripts mix Traditional and Simplified characters (some speakers wrote Simplified), so MER converts both
  reference and hypothesis to Simplified before scoring (`--script s`).

## Splits (`data/manifests/`, committed)

The paper "randomly sampled all audio files and divided them into training and testing sets in a 9:1 ratio" (31.3 h train),
without publishing the split. We do the same with seed 42, then hold out 10% of train as dev:

| File | Clips | Hours | Use |
|---|---|---|---|
| train.jsonl | 11,381 | 28.2 | training |
| dev.jsonl | 1,265 | 3.1 | choosing LR, rank, best epoch |
| test.jsonl | 1,405 | 3.5 | scored once per final model |
| train_full.jsonl | 12,646 | 31.3 | train + dev = the paper's training size |

The split is random by clip, like the paper, so every speaker appears in train and test.
`speaker_split/` holds a speaker-disjoint version (16 unseen test speakers) for an optional generalization check.

Transcripts are not committed (MCE is research use only): run `python scripts/restore_text.py` after
downloading the dataset to add the `text` field back to every manifest.

## Synthetic (Phase 3)

`data/synthetic/` (git-ignored) will hold CosyVoice audio; its manifests go to `data/manifests/synth_1x.jsonl` and
`synth_2x_extra.jsonl` in the same JSONL format: `{"id", "speaker", "audio", "text", "duration"}`.
