@echo off
title Johnson Download
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 johnson_download.py
) else (
    python johnson_download.py
)
if errorlevel 1 (
    echo.
    echo Une erreur est survenue. Lancez d'abord INSTALLER.bat
    echo ou verifiez que Python est installe.
    pause
)
