@echo off
chcp 65001 >nul
title ASTRAL - mapa astral (no seu computador)
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  where py >nul 2>nul
  if errorlevel 1 (
    echo O ASTRAL precisa do Python 3.9 ou mais novo. Baixe em https://www.python.org/downloads/
    echo e marque "Add Python to PATH" na instalacao. Depois abra este arquivo de novo.
    pause
    exit /b 1
  )
  py -3 -X utf8 ASTRAL_PC.py
) else (
  python -X utf8 ASTRAL_PC.py
)
pause
