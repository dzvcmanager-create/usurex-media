@echo off
chcp 65001 >nul
title REX voz de diablo v2
cd /d "%~dp0"
.venv\Scripts\python voz_rex_diablo2.py > voz_rex_diablo2.log 2>&1
type voz_rex_diablo2.log
timeout /t 5 >nul
