"""Content of the paper, as (role, text) blocks, for building the Google Doc in IEEE/ICASSP style.

Roles: title, author, affil, abstract, index, h1 (numbered section), h2 (numbered subsection),
h1u (unnumbered section), body, ph (placeholder: what to write), cap (table caption, table follows),
ref (reference entry).
"""

BLOCKS = [
    ("title", "Cantonese-English Code-Switching ASR with Parameter-Efficient Fine-Tuning of Speech LLMs"),
    ("author", "Ziyue Fang"),
    ("affil", "Columbia University, New York, NY, USA"),
    ("abstract", "Hong Kong speech mixes Cantonese and English within single sentences, and general-purpose "
                 "recognisers handle it poorly: zero-shot Whisper models score 26 to 42% mixed error rate (MER) on "
                 "the MCE code-switching corpus. We fine-tune the Qwen3-ASR speech LLM with "
                 "low-rank adaptation (LoRA) on a speaker-disjoint split of MCE and reach 6.32% clean MER "
                 "(10.36% paper-style), lower than every published MCE result. [One sentence on the ablations.] "
                 "Within Whisper, larger models are better under matched training, contrary to prior work. "
                 "[Closing sentence.]"),
    ("index", "speech recognition, code-switching, Cantonese, speech LLM, parameter-efficient fine-tuning"),

    ("h1", "Introduction"),
    ("ph", "[Why Cantonese-English code-switching matters in Hong Kong, and why it is hard for ASR: mixed "
           "scripts, written vs spoken Cantonese, little labelled data.]"),
    ("ph", "[Prior work: Whisper-MCE fine-tuned Whisper on MCE and reported 14.28% MER for Small, with larger "
           "models doing worse. Speech LLMs such as Qwen3-ASR support Cantonese but have not been adapted to "
           "code-switching.]"),
    ("body", "This paper makes three contributions. First, a LoRA-tuned Qwen3-ASR-1.7B that reaches 6.32% clean "
             "MER on a speaker-disjoint MCE test set, the best reported result on MCE. Second, a stricter "
             "evaluation protocol: a speaker-disjoint split, clean and paper-style MER, and speaker-level "
             "bootstrap confidence intervals. Third, an analysis of what drives accuracy: model family, model "
             "size, adapter design, training recipe and extra data."),

    ("h1", "Related Work"),
    ("h2", "Code-Switching Speech Recognition"),
    ("ph", "[Code-switching ASR in general; Mandarin-English corpora (SEAME, ASCEND); Cantonese resources "
           "(Common Voice zh-HK, MCE).]"),
    ("h2", "Fine-Tuning Whisper"),
    ("ph", "[Whisper; full fine-tuning vs LoRA; Whisper-MCE.]"),
    ("h2", "Speech LLMs and Parameter-Efficient Fine-Tuning"),
    ("ph", "[Speech LLMs (Qwen-Audio, Qwen3-ASR); LoRA; prior PEFT results for ASR.]"),

    ("h1", "Data and Evaluation"),
    ("h2", "Dataset and Split"),
    ("body", "MCE contains 14,051 clips of read Cantonese-English code-switching speech. We split it by speaker "
             "into 11,381 training, 1,265 development and 1,405 test clips (159 test speakers). No test sentence "
             "occurs in the training set. A random split, as used in prior work, places the same speakers in "
             "training and test and makes scores optimistic."),
    ("h2", "Extra Data"),
    ("body", "For the data experiments we add Common Voice [5] zh-HK v27 train and development (14,056 clips) to "
             "training. Development and test data remain MCE only."),
    ("h2", "Metrics"),
    ("body", "Mixed error rate (MER) counts each Chinese character and each English word as one token. Clean MER "
             "maps text to one script, lowercases it and removes punctuation, so it measures recognition. "
             "Paper-style MER scores the raw text, as in prior work, and also penalises formatting and script "
             "choice. [Give the formula.]"),
    ("h2", "Statistical Testing"),
    ("body", "We report 95% bootstrap confidence intervals [6] from 10,000 draws resampled over speakers. A "
             "comparison is significant when the interval of the paired difference excludes zero. Checkpoints are "
             "selected on the development set, and each system is scored on the test set once."),

    ("h1", "Models and Training"),
    ("h2", "Speech LLM: Qwen3-ASR"),
    ("ph", "[Architecture: audio encoder and language model; 0.6B and 1.7B sizes [3].]"),
    ("body", "We apply LoRA [4] with rank 128 (alpha 256, dropout 0.05) to the attention and MLP projections of "
             "both the audio encoder and the language model. Training uses learning rate 1e-4, three epochs, "
             "effective batch 16, 8-bit AdamW and bf16, keeping the epoch with the lowest development MER."),
    ("h2", "Whisper Baselines"),
    ("body", "We fine-tune Whisper [1] Small, Medium and Large-v3. Full fine-tuning uses either our recipe "
             "(learning rate 1e-5) or the recipe recovered from the released Whisper-MCE checkpoint [2] (learning "
             "rate 1e-4, 500 warmup steps, linear decay, 1,000 steps, effective batch 64). LoRA runs use ranks 8, "
             "32 and 128."),
    ("h2", "Hardware"),
    ("ph", "[Single RTX 4070 (12 GB) for most runs; Google Cloud L4 for long Medium runs; training times.]"),

    ("h1", "Results"),
    ("body", "LoRA-tuned Qwen3-ASR-1.7B is the best system (Table I). It improves on Whisper Large-v3 with LoRA "
             "by 1.19 clean MER points (CI 0.90 to 1.48), and by 1.05 (CI 0.64 to 1.57) when Large-v3 uses beam "
             "search. Zero-shot Qwen3-ASR-1.7B already outperforms fine-tuned Whisper Small, and LoRA adds a "
             "further 4.34 clean and 12.36 paper-style points."),
    ("cap", "Table I. MCE test MER (%) with 95% speaker-level confidence intervals. Greedy decoding unless stated."),

    ("h1", "Analysis"),
    ("h2", "Adapting the Speech LLM"),
    ("cap", "Table II. Qwen3-ASR ablations. Each run changes one setting of the best system."),
    ("ph", "[Does speech-LLM size matter; is a smaller adapter enough; does the audio encoder need adapting; "
           "does extra Cantonese data help.]"),
    ("h2", "Model Size Within Whisper"),
    ("body", "Prior work reported that fine-tuned Small (14.28) outperforms Medium (19.51). Under matched "
             "training, Medium is better than Small with both recipes we tried (Table III). With the prior "
             "work's recipe, our Small (15.39) reproduces the reported 14.28, while our Medium (12.85) is 6.7 "
             "points better than reported. Medium was still improving at step 1,000."),
    ("cap", "Table III. Small vs Medium under two recipes. Positive differences mean Medium is better."),
    ("h2", "Training Recipe and Adapters for Whisper"),
    ("body", "For Medium, LoRA matches or beats full fine-tuning, and higher rank helps (8 < 32 < 128). "
             "Learning rate 1e-4 beats 5e-5 for LoRA. SpecAugment did not help, and beam search gives a small "
             "gain. [Optional table, or move to an appendix.]"),
    ("h2", "Extra Data: Common Voice zh-HK"),
    ("body", "Adding Common Voice to Whisper Small did not help on MCE: 11.97 vs 11.42 clean MER, a difference "
             "that is not significant (CI -1.74 to 0.37). Training was unstable around the learning-rate peak. "
             "[Qwen result.]"),
    ("h2", "Error Analysis"),
    ("ph", "[Where the best system still fails: English words, written vs spoken Cantonese forms, named "
           "entities. Two or three examples.]"),

    ("h1", "Comparison with Prior Work"),
    ("body", "The released Whisper-MCE Small scores 5.98 clean MER on our test set. Because prior work used a "
             "random split, we tested whether this checkpoint had been trained on our test clips. It reproduces "
             "reference tokens that no unseen model produces at 20.8% (CI 15.7 to 27.4), against 2.5% (CI 1.6 to "
             "3.8) for an identically trained model on our split, and at 29.2% vs 1.6% for tokens that occur in "
             "no other clip by the same speaker. Where the speaker deviates from the written prompt, it writes "
             "the prompt text at 21.7% of positions, against 4.3%."),
    ("body", "This follows from the random split and does not imply that prior work's own scores used seen data. "
             "It does mean the released checkpoint cannot be ranked against systems trained on a speaker-disjoint "
             "split, so we compare against the reported numbers only."),

    ("h1", "Conclusion"),
    ("ph", "[Restate the best result and the findings a reader should remember. Limitations: single seeds for "
           "most runs, read speech only, unreleased Medium and Large recipes. Recommend speaker-disjoint and "
           "released splits with confidence intervals for future MCE work.]"),

    ("h1u", "References"),
    ("ref", "[1] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, “Robust speech "
            "recognition via large-scale weak supervision,” in Proc. ICML, 2023."),
    ("ref", "[2] P. Xie and K. Chen, “Developing a multilingual dataset and evaluation metrics for "
            "code-switching: A focus on Hong Kong’s polylingual dynamics,” arXiv:2310.17953."),
    ("ref", "[3] Qwen Team, “Qwen3-ASR” [check full title], arXiv:2601.21337, 2026."),
    ("ref", "[4] E. J. Hu et al., “LoRA: Low-rank adaptation of large language models,” in Proc. ICLR, 2022."),
    ("ref", "[5] R. Ardila et al., “Common Voice: A massively-multilingual speech corpus,” in Proc. LREC, 2020."),
    ("ref", "[6] M. Bisani and H. Ney, “Bootstrap estimates for confidence intervals in ASR performance "
            "evaluation,” in Proc. ICASSP, 2004."),
]

TABLES = {
    "Table I.": [
        ["Model", "Adaptation", "Clean MER", "Paper-style MER"],
        ["Whisper Small", "zero-shot", "41.94 (39.40–44.81)", "51.49 (48.99–54.31)"],
        ["Whisper Medium", "zero-shot", "40.45 (38.10–43.12)", "48.68 (46.49–51.08)"],
        ["Whisper Large-v3", "zero-shot", "25.76 (23.79–27.88)", "37.45 (35.44–39.66)"],
        ["Qwen3-ASR-0.6B", "zero-shot", "[pending]", "[pending]"],
        ["Qwen3-ASR-1.7B", "zero-shot", "10.66 (9.25–12.34)", "22.73 (21.19–24.37)"],
        ["Whisper Small", "full FT", "11.42 (9.99–13.08)", "15.39 (13.94–17.00)"],
        ["Whisper Medium", "full FT", "9.41 (8.16–10.95)", "12.85 (11.63–14.27)"],
        ["Whisper Medium", "LoRA r128", "8.26 (6.99–9.82)", "13.89 (12.54–15.41)"],
        ["Whisper Large-v3", "LoRA r128", "7.52 (6.34–8.99)", "11.36 (10.14–12.77)"],
        ["Whisper Large-v3, beam 5", "LoRA r128", "7.38 (6.10–8.95)", "11.23 (9.91–12.77)"],
        ["Qwen3-ASR-0.6B", "LoRA r128", "[pending]", "[pending]"],
        ["Qwen3-ASR-1.7B", "LoRA r128", "6.32 (5.14–7.83)", "10.36 (9.15–11.79)"],
        ["Qwen3-ASR-1.7B + Common Voice", "LoRA r128", "[pending]", "[pending]"],
        ["Whisper-MCE Small, reported [2]", "full FT", "n/a", "14.28 (random split)"],
    ],
    "Table II.": [
        ["Change from best system", "Clean", "Paper"],
        ["None (1.7B, LoRA r128, encoder + LLM)", "6.32", "10.36"],
        ["0.6B model", "[pending]", "[pending]"],
        ["LoRA rank 32", "[pending]", "[pending]"],
        ["LoRA on LLM only", "[pending]", "[pending]"],
        ["+ Common Voice zh-HK", "[pending]", "[pending]"],
    ],
    "Table III.": [
        ["Recipe", "Small", "Medium", "Clean diff (CI)", "Paper diff (CI)"],
        ["Ours, LR 1e-5", "14.76 / 19.61", "8.98 / 16.36", "+5.77 (4.38–7.57)", "+3.25 (1.77–5.00)"],
        ["Prior work's", "11.42 / 15.39", "9.41 / 12.85", "+2.02 (1.49–2.65)", "+2.54 (2.00–3.16)"],
        ["Prior work's, seed 2", "[pending]", "[pending]", "[pending]", "[pending]"],
    ],
}
BOLD_ROWS = {"Table I.": [12], "Table II.": [1]}
WIDE = {"Table I.", "Table III."}  # full page width; Table II sits in one column
