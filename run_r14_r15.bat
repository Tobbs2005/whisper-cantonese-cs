@echo off
rem Paper-recipe replication: Small (R14) then Medium (R15).
cd /d "%~dp0"
call run_r14.bat
call run_r15.bat
