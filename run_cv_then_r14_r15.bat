@echo off
rem Common Voice check now, then resume R14 (from its last checkpoint) and R15.
call D:\whisper-cantonese-cs\run_cv_eval.bat
call D:\whisper-cantonese-cs\run_r14_r15.bat
