@echo off
title Desinstallation de Johnson Download
set "DEST=%LOCALAPPDATA%\Johnson Download"
echo Cette action supprime Johnson Download et ses raccourcis.
echo (Vos fichiers telecharges ne sont PAS supprimes.)
set /p RESP="Continuer ? [O/N] : "
if /i not "%RESP%"=="O" exit /b 0
powershell -NoProfile -Command "Remove-Item ([IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'Johnson Download.lnk')) -ErrorAction SilentlyContinue; Remove-Item ([IO.Path]::Combine([Environment]::GetFolderPath('Programs'),'Johnson Download.lnk')) -ErrorAction SilentlyContinue"
if exist "%DEST%" rmdir /s /q "%DEST%"
echo Desinstallation terminee.
pause
