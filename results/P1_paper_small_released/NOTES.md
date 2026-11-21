# P1: the paper's released Whisper-MCE Small, scored on our test set

Source: whisper_mce_small.zip (2.7 GB) from the Google Drive link in github.com/Shelton1013/Whisper_MCE.
It is a full HF Trainer checkpoint. Weights were loaded with torch.load(weights_only=True) and resaved as safetensors.

Test set (our 1,405 clips): 8.94 paper-style MER, 5.98 clean.

From the released trainer_state.json and training_args.bin (read with pickletools, not executed):
- full fine-tune, LR 1e-4, 500 warmup steps, linear decay, 1,000 steps (1.29 epochs), batch 8 x grad accum 8 = 64
- about 776 steps per epoch x 64 = about 49,700 training examples per epoch (MCE has 14,051 clips in total)
- eval set about 5,593 clips (eval runtime x samples/s), evaluated every 100 steps
- best checkpoint chosen by eval cer_norm (13.62 at step 1000); the paper reports 14.28 MER

Comparison, exact match to the reference including punctuation:
P1 on our test 25.6%, Q3 15.4%, R11 12.7%, R1 3.3%. R1 at epoch 5 on 1,405 of its own training clips: 15.12 paper-style.
