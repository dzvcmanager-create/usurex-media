@echo off
chcp 65001 >nul
title Fotos del sitio en tamano celular
cd /d "%~dp0"
.venv\Scripts\python grabar_sitio.py ethovinea --fotos > grabar_fotos.log 2>&1
type grabar_fotos.log
echo Listo. Avisale a Claude.
timeout /t 4 >nul
