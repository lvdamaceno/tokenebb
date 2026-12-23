@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul && (py -3 instalar.py) || (python instalar.py)
echo.
echo Painel / Dashboard: http://127.0.0.1:8765
pause
