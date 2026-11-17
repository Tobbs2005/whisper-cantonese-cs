@echo off
rem Training runs (Phases 1 and 2, about 30-35 h). Skips anything already finished.
call "%~dp0run_replication.bat" train
