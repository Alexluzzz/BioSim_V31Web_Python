@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo BioSim V31 - Servidor de calculos Python
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    py app.py
) else (
    python app.py
)
pause
