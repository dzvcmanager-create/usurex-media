@echo off
chcp 65001 >nul
title Creativo corto 2 - voz
cd /d "%~dp0"
echo Generando voz... no cierres esta ventana.
.venv\Scripts\python voz_billy_corto2.py > voz_billy_corto2.log 2>&1
type voz_billy_corto2.log
echo Listo. Avisale a Claude.
timeout /t 5 >nul
