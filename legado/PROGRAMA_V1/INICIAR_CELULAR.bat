@echo off
chcp 65001 >nul
rem ASTRAL no CELULAR: o programa roda neste computador e o celular abre a tela pelo wi-fi de casa (com PIN). Janela preta = mostra endereco e PIN.
echo ASTRAL - acesso pelo celular (mesmo wi-fi do computador)
echo O endereco e o PIN aparecem abaixo e ficam salvos em DADOS\CELULAR_ENDERECO.txt. Deixe esta janela aberta enquanto usar.
echo Se o Windows perguntar sobre o Firewall, permita apenas em "Rede privada".
echo.
"%~dp0..\..\_COMUM\_NUCLEO_ROBOS\.venv\Scripts\python.exe" -X utf8 "%~dp0main.py" --celular
pause
