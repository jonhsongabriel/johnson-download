@echo off
title Johnson Download
python "d:\logiciel de telechangement\johnson_download.py"
if errorlevel 1 (
    echo.
    echo Une erreur est survenue. Verifiez que Python est installe.
    pause
)
