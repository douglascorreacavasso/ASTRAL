# Windows — ASTRAL 5.5
O EXE inicial é um bootstrapper nativo Go PE32+ Windows GUI (x86-64), com MessageBoxW, janela Win32 e barra de progresso. Não depende mais de Setup.ps1, nem usa alteração de política PowerShell. A primeira instalação ainda baixa componentes oficiais e compila o aplicativo local com PyInstaller; o executável instalado é distinto do bootstrapper. PowerShell é utilizado apenas para a verificação Authenticode do WebView2, criação de atalhos e diagnóstico dos BATs, sem contornar políticas do Windows.

## Reproduzir o bootstrapper
Em ambiente de compilação com Go, clang e Python:
```
cd distribuicao/windows
clang --target=x86_64-windows-gnu -x assembler -c icon_resource.s.txt -o icon_windows_amd64.syso
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 GO111MODULE=off go build -trimpath -ldflags='-H=windowsgui -s -w' -o ../../INSTALAR_ASTRAL.exe .
python verify_icon.py ../../INSTALAR_ASTRAL.exe ../../ASTRAL_PC/web/astral.ico --repair
python verify_icon.py ../../INSTALAR_ASTRAL.exe ../../ASTRAL_PC/web/astral.ico
```
Distribuir a mesma compilação nos aliases ASTRAL.exe, ABRIR_ASTRAL.exe e ABRIR_ASTRAL_CELULAR.exe. O último seleciona Connect automaticamente pelo nome. O argumento `--self-test-gui` testa somente a janela e barra de progresso no Windows, sem downloads nem instalação; o workflow inclui sua execução. Os EXEs devem ser assinados pelo publicador antes da distribuição pública; os atuais são não assinados.

## Distribuição convencional recomendada
Executar no Windows o workflow `Build ASTRAL desktop` no GitHub ou `python distribuicao/build.py` após preparar Python e Inno Setup. A receita `windows.iss` gera instalador convencional com aplicativo pré-compilado, evitando gerar o aplicativo no PC de cada usuário. O workflow inclui SHA-256. Assinar com certificado válido antes de publicar; consulte `docs/PUBLICACAO_WINDOWS_SEGURA.md`. Nenhum certificado está incluído no ZIP. A receita não foi executada no Windows durante esta revisão.

O lançador verifica a presença do arquivo `theme-v55.js` na instalação antes de abrir o aplicativo. Uma versão anterior recebe a confirmação gráfica de atualização.
