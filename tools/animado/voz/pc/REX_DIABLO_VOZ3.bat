@echo off
chcp 65001 >nul
title REX voz de diablo v3
cd /d "%~dp0"
.venv\Scripts\python voz_rex_diablo3.py > voz_rex_diablo3.log 2>&1
type voz_rex_diablo3.log
timeout /t 5 >nul
