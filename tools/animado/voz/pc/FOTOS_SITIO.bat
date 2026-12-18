@echo off
chcp 65001 >nul
title Fotos del sitio en tamano celular
cd /d "%~dp0"
.venv\Scripts\python grabar_sitio.py rockyblues --fotos > grabar_fotos_rb2.log 2>&1
type grabar_fotos_rb2.log
echo Listo. Avisale a Claude.
timeout /t 4 >nul
