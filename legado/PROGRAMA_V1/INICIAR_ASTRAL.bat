@echo off
chcp 65001 >nul
set PY=C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\.venv\Scripts\python.exe
echo ASTRAL V1 - mapa astral (cartao, roda, matriz, ficha, PDF, WhatsApp e mais, em 3 modos)
echo.
"%PY%" -X utf8 "%~dp0astral.py" %*
echo.
pause
