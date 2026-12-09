@echo off
setlocal
set "ASTRAL_EXE=%~dp0INSTALAR_ASTRAL.exe"
if not exist "%ASTRAL_EXE%" goto missing
start "" /d "%~dp0." "%ASTRAL_EXE%" --celular %*
if errorlevel 1 goto failed
exit /b 0
:missing
set "ASTRAL_ERROR=INSTALAR_ASTRAL.exe nao encontrado. Extraia o ZIP completo antes de abrir."
goto report
:failed
set "ASTRAL_ERROR=O Windows nao iniciou INSTALAR_ASTRAL.exe. Verifique o aviso de seguranca e o arquivo extraido."
:report
if not exist "%LOCALAPPDATA%\ASTRAL-build" mkdir "%LOCALAPPDATA%\ASTRAL-build" 2>nul
>>"%LOCALAPPDATA%\ASTRAL-build\startup.log" echo %DATE% %TIME% %ASTRAL_ERROR%
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -NonInteractive -Command "Add-Type -AssemblyName System.Windows.Forms; [void][System.Windows.Forms.MessageBox]::Show($env:ASTRAL_ERROR,'ASTRAL - inicializacao',0,16)"
if errorlevel 1 echo %ASTRAL_ERROR%
exit /b 1
