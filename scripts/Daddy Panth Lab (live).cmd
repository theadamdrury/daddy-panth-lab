@echo off
title Daddy Panth Link
rem Opens Daddy Panth Lab and starts the champ-select Link.
rem After the one-time setup the Link runs as a background task (no Windows prompt)
rem and this window closes by itself; otherwise the Link runs in this window: close it to stop.
if exist "%~dp0daddy-panth-lab.html" (
  start "" "%~dp0daddy-panth-lab.html"
) else if exist "%~dp0..\releases\daddy-panth-lab.html" (
  start "" "%~dp0..\releases\daddy-panth-lab.html"
) else if exist "%~dp0Daddy Panth Lab v3.html" (
  start "" "%~dp0Daddy Panth Lab v3.html"
) else (
  echo Could not find daddy-panth-lab.html. Put this launcher next to the built HTML, or in scripts/ with releases/ beside it.
  pause
  exit /b 1
)
schtasks /query /tn "Daddy Panth Link" >nul 2>&1
if not errorlevel 1 (
  schtasks /run /tn "Daddy Panth Link" >nul 2>&1
  exit /b 0
)
if exist "%~dp0DaddyPanthLink.ps1" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0DaddyPanthLink.ps1"
) else if exist "%~dp0..\link\DaddyPanthLink.ps1" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0..\link\DaddyPanthLink.ps1"
) else if exist "%~dp0Daddy Panth Link\DaddyPanthLink.ps1" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Daddy Panth Link\DaddyPanthLink.ps1"
) else (
  echo Could not find DaddyPanthLink.ps1
  pause
  exit /b 1
)
