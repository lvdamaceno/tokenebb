@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY="
py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY python --version >nul 2>nul && set "PY=python"
if defined PY goto instalar

echo O Tokentide precisa do Python, que não está instalado.
echo Tokentide needs Python, which is not installed.
echo.
where winget >nul 2>nul || goto manual
set /p OK="Instalar o Python agora? / Install Python now? (S/Y = sim/yes) "
if /i not "%OK%"=="S" if /i not "%OK%"=="Y" goto manual
winget install -e --id Python.Python.3.13
echo.
echo Feche esta janela e abra Instalar-Windows.cmd de novo.
echo Close this window and open Instalar-Windows.cmd again.
goto fim

:manual
echo Baixe em / Download from: https://www.python.org/downloads/
start "" https://www.python.org/downloads/
goto fim

:instalar
%PY% instalar.py
if errorlevel 1 goto fim
echo.
echo Pronto / Done: http://127.0.0.1:8765
start "" http://127.0.0.1:8765

:fim
pause
