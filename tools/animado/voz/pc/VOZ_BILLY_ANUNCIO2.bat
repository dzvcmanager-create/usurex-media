@echo off
chcp 65001 >nul
title Voz de Billy - Anuncio Ganador
cd /d "%~dp0"
echo Generando... no cierres esta ventana.
.venv\Scripts\python voz_billy_anuncio2.py > voz_billy_anuncio2.log 2>&1
type voz_billy_anuncio2.log
echo Listo. Avisale a Claude.
pause
