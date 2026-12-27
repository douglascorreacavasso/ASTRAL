# Windows — ASTRAL 5.7.1
O EXE inicial é um bootstrapper nativo Go PE32+ Windows GUI (x86-64), com MessageBoxW, janela Win32 e barra de progresso. Não depende mais de Setup.ps1, nem usa alteração de política PowerShell. A primeira instalação ainda baixa componentes oficiais e compila o aplicativo local com PyInstaller; o executável instalado é distinto do bootstrapper. PowerShell é utilizado apenas para a verificação Authenticode do WebView2, criação de atalhos e diagnóstico dos BATs, sem contornar políticas do Windows.

## Reproduzir o bootstrapper
Em Windows, com Go e Python, execute a partir da raiz do repositório:
```
python scripts/build_bootstrap_celestial.py CAMINHO_GO.exe PASTA_NOVA_DE_BUILD
```
O script compila exclusivamente main.go, adiciona os nove recursos ICO via API Win32 e verifica o PE. O antigo objeto COFF permanece no histórico; não é usado por este fluxo.
Distribuir a mesma compilação nos aliases ASTRAL.exe, ABRIR_ASTRAL.exe e ABRIR_ASTRAL_CELULAR.exe. O último seleciona Connect automaticamente pelo nome. O argumento `--self-test-gui` testa somente a janela e barra de progresso no Windows, sem downloads nem instalação; o workflow inclui sua execução. Os EXEs devem ser assinados pelo publicador antes da distribuição pública; os atuais são não assinados.

## Distribuição convencional recomendada
Executar no Windows o workflow `Build ASTRAL desktop` no GitHub ou `python distribuicao/build.py` após preparar Python e Inno Setup. A receita `windows.iss` gera instalador convencional com aplicativo pré-compilado, evitando gerar o aplicativo no PC de cada usuário. O workflow inclui SHA-256. Assinar com certificado válido antes de publicar; consulte `docs/PUBLICACAO_WINDOWS_SEGURA.md`. Nenhum certificado está incluído no ZIP. A compilação Windows 5.7.1 é verificada pelos recibos da release.

O lançador verifica a versão exata em `release-version.txt` e arquivo `celestial-glass.webp` na instalação antes de abrir o aplicativo. Uma versão anterior recebe a confirmação gráfica de atualização.
