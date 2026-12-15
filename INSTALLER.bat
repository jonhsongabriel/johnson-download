@echo off
title Installation de Johnson Download
cd /d "%~dp0"
echo ================================================
echo    Installation de Johnson Download
echo ================================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo Python n'est pas installe sur cet ordinateur.
    echo.
    echo   1. Telechargez Python : https://www.python.org/downloads/
    echo   2. Pendant l'installation, COCHEZ la case
    echo      "Add python.exe to PATH"  (tres important)
    echo   3. Relancez ensuite ce fichier INSTALLER.bat
    echo.
    start https://www.python.org/downloads/
    pause
    exit /b 1
)

set "DEST=%LOCALAPPDATA%\Johnson Download"

echo [1/4] Copie des fichiers vers :
echo       %DEST%
if not exist "%DEST%" mkdir "%DEST%"
robocopy "%~dp0." "%DEST%" /E /XD .git __pycache__ /XF INSTALLER.bat DESINSTALLER.bat >nul
if errorlevel 8 (
    echo ERREUR : la copie des fichiers a echoue.
    pause
    exit /b 1
)

echo [2/4] Installation des composants Python (internet requis)...
python -m pip install -r "%DEST%\requirements.txt"
if errorlevel 1 (
    echo ERREUR : l'installation des composants a echoue. Verifiez votre connexion.
    pause
    exit /b 1
)

echo [3/4] Creation des raccourcis (Bureau + menu Demarrer)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0creer_raccourci.ps1" -InstallDir "%DEST%"
if errorlevel 1 (
    echo ERREUR : impossible de creer le raccourci.
    pause
    exit /b 1
)

echo.
echo [4/4] FFmpeg (necessaire pour la conversion MP3 et la meilleure qualite video)
set /p RESP="      Installer FFmpeg maintenant (environ 80 Mo) ? [O/N] : "
if /i "%RESP%"=="O" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0installer_ffmpeg.ps1" -InstallDir "%DEST%"
)

echo.
echo ================================================
echo   Installation terminee !
echo   Double-cliquez sur "Johnson Download" sur
echo   votre Bureau pour lancer l'application.
echo ================================================
pause
