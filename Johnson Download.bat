@echo off
title Johnson Download
cd /d "%~dp0"
python johnson_download.py
if errorlevel 1 (
    echo.
    echo Une erreur est survenue. Verifiez que Python est installe
    echo et lancez : pip install -r requirements.txt
    pause
)
