@echo off
rem R15 (Medium, paper recipe) first, then resume R16 and score checkpoints.
call D:\whisper-cantonese-cs\run_r15.bat
call D:\whisper-cantonese-cs\run_r16_post.bat
