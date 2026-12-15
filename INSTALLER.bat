@echo off
title Installation de Johnson Download
cd /d "%~dp0"
echo ================================================
echo    Installation de Johnson Download
echo ================================================
echo.

echo [1/5] Recherche de Python...
call :detect_python
if defined PYEXE goto python_ok

echo       Python n'est pas installe sur cet ordinateur.
echo.
set /p RESP="      Installer Python automatiquement (environ 25 Mo) ? [O/N] : "
if /i not "%RESP%"=="O" goto python_manual

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0installer_python.ps1"
call :detect_python
if defined PYEXE goto python_ok

echo.
echo ERREUR : Python reste introuvable apres l'installation.
echo Fermez cette fenetre, puis relancez INSTALLER.bat.
echo Si le probleme continue : https://www.python.org/downloads/
pause
exit /b 1

:python_manual
echo.
echo       Installez Python vous-meme : https://www.python.org/downloads/
echo       (cochez "Add python.exe to PATH") puis relancez INSTALLER.bat
start https://www.python.org/downloads/
pause
exit /b 1

:python_ok
echo       Python trouve : %PYEXE%

set "DEST=%LOCALAPPDATA%\Johnson Download"

echo.
echo [2/5] Copie des fichiers vers :
echo       %DEST%
if not exist "%DEST%" mkdir "%DEST%"
robocopy "%~dp0." "%DEST%" /E /XD .git __pycache__ /XF INSTALLER.bat DESINSTALLER.bat >nul
if errorlevel 8 (
    echo ERREUR : la copie des fichiers a echoue.
    pause
    exit /b 1
)

echo.
echo [3/5] Installation des composants (internet requis)...
"%PYEXE%" -m pip install -r "%DEST%\requirements.txt"
if errorlevel 1 (
    echo ERREUR : l'installation des composants a echoue. Verifiez votre connexion.
    pause
    exit /b 1
)

echo.
echo [4/5] Creation des raccourcis (Bureau + menu Demarrer)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0creer_raccourci.ps1" -InstallDir "%DEST%" -PythonExe "%PYEXE%"
if errorlevel 1 (
    echo ERREUR : impossible de creer le raccourci.
    pause
    exit /b 1
)

echo.
echo [5/5] FFmpeg (necessaire pour la conversion MP3 et la meilleure qualite video)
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
exit /b 0

:detect_python
set "PYEXE="
rem 1. Lanceur Windows "py"
where py >nul 2>nul
if not errorlevel 1 (
    for /f "delims=" %%i in ('py -3 -c "import sys;print(sys.executable)" 2^>nul') do if not defined PYEXE set "PYEXE=%%i"
)
rem 2. "python" dans le PATH (en ignorant le faux python du Microsoft Store)
if not defined PYEXE (
    for /f "delims=" %%i in ('where python 2^>nul') do (
        echo %%i | find /i "WindowsApps" >nul
        if errorlevel 1 if not defined PYEXE set "PYEXE=%%i"
    )
)
rem 3. Emplacements habituels (Python installe mais absent du PATH)
if not defined PYEXE (
    for /d %%d in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%d\python.exe" set "PYEXE=%%d\python.exe"
)
if not defined PYEXE (
    for /d %%d in ("%ProgramFiles%\Python3*") do if exist "%%d\python.exe" set "PYEXE=%%d\python.exe"
)
exit /b 0
