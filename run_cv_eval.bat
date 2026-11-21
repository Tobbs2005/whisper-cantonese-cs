@echo off
rem Score the paper's released Small (P1), our R1 Small and zero-shot Whisper Small on Common Voice zh-HK samples.
rem Question: was the released checkpoint trained on Common Voice? (train/dev clips much easier than test/other)
cd /d D:\whisper-cantonese-cs
set "PY=D:\conda-envs\whisper-cs\python.exe"
set "HF_HOME=D:\hf_home"
set "TEMP=D:\tmp"
set "TMP=D:\tmp"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set "LOG=logs\CV_eval.log"
echo === CV eval started %date% %time% >> %LOG%
for %%S in (train dev test other) do (
  "%PY%" scripts\evaluate.py --model D:\external\whisper_mce_small_safe --name CV_P1_%%S --manifest data\manifests\cv_zhHK\%%S_sample.jsonl >> %LOG% 2>&1
  "%PY%" scripts\evaluate.py --model runs\R1_small_full\best --name CV_R1_%%S --manifest data\manifests\cv_zhHK\%%S_sample.jsonl >> %LOG% 2>&1
  "%PY%" scripts\evaluate.py --model openai/whisper-small --name CV_R0a_%%S --manifest data\manifests\cv_zhHK\%%S_sample.jsonl >> %LOG% 2>&1
)
echo === CV eval finished %date% %time% >> %LOG%
