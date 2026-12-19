@echo off
chcp 65001 >nul
title REX voz de diablo
cd /d "%~dp0"
.venv\Scripts\python voz_rex_diablo.py > voz_rex_diablo.log 2>&1
type voz_rex_diablo.log
timeout /t 5 >nul
