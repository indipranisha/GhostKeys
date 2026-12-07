@echo off
setlocal
set "GHOSTKEYS_INSTALL_SCRIPT=%~dp0install.ps1"
where git.exe >nul 2>&1
if errorlevel 1 (
  echo Install Git from git-scm.com, then run this installer again.
  goto failed
)
if not exist "%LOCALAPPDATA%\GhostKeys\Sources" mkdir "%LOCALAPPDATA%\GhostKeys\Sources"
if errorlevel 1 goto failed
:choose_source
set "GHOSTKEYS_SOURCE=%LOCALAPPDATA%\GhostKeys\Sources\receiver-windows-%RANDOM%-%RANDOM%"
if exist "%GHOSTKEYS_SOURCE%" goto choose_source
git -c credential.helper= -c http.https://github.com/.extraHeader= clone --branch receiver-windows --single-branch --depth 1 https://github.com/indipranisha/GhostKeys.git "%GHOSTKEYS_SOURCE%"
if errorlevel 1 goto failed
set "GHOSTKEYS_INSTALL_SCRIPT=%GHOSTKEYS_SOURCE%\install.ps1"
:install
if not exist "%GHOSTKEYS_INSTALL_SCRIPT%" (
  echo GhostKeys installer files are missing. Extract the complete archive and retry.
  goto failed
)
powershell -NoProfile -Command "$p=[Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent(); if ($p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {exit 0} else {exit 1}"
if errorlevel 1 goto elevate
powershell -NoProfile -ExecutionPolicy Bypass -File "%GHOSTKEYS_INSTALL_SCRIPT%"
set "GHOSTKEYS_EXIT=%ERRORLEVEL%"
goto done
:elevate
powershell -NoProfile -ExecutionPolicy Bypass -Command "$a='-NoProfile -ExecutionPolicy Bypass -File '+[char]34+$env:GHOSTKEYS_INSTALL_SCRIPT+[char]34; try {$p=Start-Process -FilePath 'powershell.exe' -ArgumentList $a -Verb RunAs -Wait -PassThru; exit $p.ExitCode} catch {Write-Error $_; exit 1}"
set "GHOSTKEYS_EXIT=%ERRORLEVEL%"
goto done
:failed
set "GHOSTKEYS_EXIT=1"
:done
if not "%GHOSTKEYS_EXIT%"=="0" echo GhostKeys installation failed with exit code %GHOSTKEYS_EXIT%.
if not defined CI pause
exit /b %GHOSTKEYS_EXIT%
