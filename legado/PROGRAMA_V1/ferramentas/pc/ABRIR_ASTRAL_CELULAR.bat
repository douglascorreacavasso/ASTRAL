@echo off
chcp 65001 >nul
title ASTRAL - computador + celular (PIN novo a cada abertura)
cd /d "%~dp0"
echo ASTRAL com acesso pelo celular (mesmo wi-fi do computador).
echo A janela mostra o endereco e o PIN; na Ajuda do ASTRAL aparece o QR para apontar a camera do celular.
echo Se o Windows perguntar sobre o Firewall, permita apenas em "Rede privada". Nao abra essa porta no roteador.
echo.
where python >nul 2>nul
if errorlevel 1 (
  where py >nul 2>nul
  if errorlevel 1 (
    echo O ASTRAL precisa do Python 3.9 ou mais novo. Baixe em https://www.python.org/downloads/
    echo e marque "Add Python to PATH" na instalacao. Depois abra este arquivo de novo.
    pause
    exit /b 1
  )
  py -3 -X utf8 ASTRAL_PC.py --celular
) else (
  python -X utf8 ASTRAL_PC.py --celular
)
pause
