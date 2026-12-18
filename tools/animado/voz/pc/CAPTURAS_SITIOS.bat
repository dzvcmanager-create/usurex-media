@echo off
chcp 65001 >nul
title Capturas de sitios para el anuncio
cd /d "%~dp0"
if not exist capturas mkdir capturas
set EDGE="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not exist %EDGE% set EDGE="C:\Program Files\Microsoft\Edge\Application\msedge.exe"
echo Sacando capturas... no cierres esta ventana.
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --force-device-scale-factor=2 --window-size=430,3200 --user-agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" --screenshot="%~dp0capturas\ethovinea_movil.png" https://ethovinea.cl/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --window-size=1440,3600 --screenshot="%~dp0capturas\ethovinea_pc.png" https://ethovinea.cl/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --force-device-scale-factor=2 --window-size=430,3200 --user-agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" --screenshot="%~dp0capturas\uxmed_movil.png" https://www.uxmed.cl/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --window-size=1440,3600 --screenshot="%~dp0capturas\uxmed_pc.png" https://www.uxmed.cl/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --force-device-scale-factor=2 --window-size=430,3200 --user-agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" --screenshot="%~dp0capturas\rockyblues_movil.png" https://rocky-blues.pages.dev/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --window-size=1440,3600 --screenshot="%~dp0capturas\rockyblues_pc.png" https://rocky-blues.pages.dev/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --force-device-scale-factor=2 --window-size=430,3200 --user-agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" --screenshot="%~dp0capturas\usurex_movil.png" https://usurex.cl/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --window-size=1440,3600 --screenshot="%~dp0capturas\usurex_pc.png" https://usurex.cl/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --force-device-scale-factor=2 --window-size=430,3200 --user-agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" --screenshot="%~dp0capturas\intotherock_movil.png" https://intotherock.cl/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --window-size=1440,3600 --screenshot="%~dp0capturas\intotherock_pc.png" https://intotherock.cl/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --force-device-scale-factor=2 --window-size=430,3200 --user-agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" --screenshot="%~dp0capturas\artemar_movil.png" https://artemar.cl/
%EDGE% --headless=new --disable-gpu --hide-scrollbars --user-data-dir="%TEMP%\edgecap" --virtual-time-budget=12000 --window-size=1440,3600 --screenshot="%~dp0capturas\artemar_pc.png" https://artemar.cl/
dir capturas > capturas\lista.txt
echo Listo. Avisale a Claude.
timeout /t 3 >nul
