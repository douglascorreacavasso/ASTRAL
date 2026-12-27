@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 exit /b 1
py -3 "%~dp0distribuicao\build.py"
exit /b %ERRORLEVEL%
