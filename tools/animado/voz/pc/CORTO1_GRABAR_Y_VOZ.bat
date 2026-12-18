@echo off
chcp 65001 >nul
title Creativo corto - grabar sitio y voz
cd /d "%~dp0"
echo Grabando sitio... no cierres esta ventana.
.venv\Scripts\python grabar_sitio.py ethovinea > grabar_sitio.log 2>&1
type grabar_sitio.log
echo Generando voz...
.venv\Scripts\python voz_billy_corto1.py > voz_billy_corto1.log 2>&1
type voz_billy_corto1.log
echo Listo. Avisale a Claude.
pause
