@echo off
rem R16 (resumes), then score every checkpoint of R16 (Common Voice test = the paper's selection, and MCE test)
rem and of R14 (MCE test).
cd /d D:\whisper-cantonese-cs
call D:\whisper-cantonese-cs\run_r16.bat
cd /d D:\whisper-cantonese-cs
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
D:\conda-envs\whisper-cs\python.exe scripts\score_checkpoints.py R16_small_paper_recipe_mce_cv cv=data\manifests\cv_zhHK\test_sample.jsonl mce=data\manifests\test.jsonl >> logs\ckpt_scores.log 2>&1
D:\conda-envs\whisper-cs\python.exe scripts\score_checkpoints.py R14_small_paper_recipe mce=data\manifests\test.jsonl >> logs\ckpt_scores.log 2>&1
echo === ckpt scores finished %date% %time% >> logs\ckpt_scores.log
git add -A results && git commit -q -m "Per-checkpoint test scores for R14 and R16"
