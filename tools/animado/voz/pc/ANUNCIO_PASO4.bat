@echo off
chcp 65001 >nul
title Anuncio - capturas y voz
cd /d "%~dp0"
call CAPTURAS_SITIOS.bat
echo Generando voz...
.venv\Scripts\python voz_billy_anuncio4.py > voz_billy_anuncio4.log 2>&1
type voz_billy_anuncio4.log
echo Listo. Avisale a Claude.
pause
