# ASTRAL V5.4 — correção de inicialização Windows

Relato do beta tester: clicar em ASTRAL e ABRIR_ASTRAL fez a janela fechar rapidamente sem abrir o instalador. Também houve aviso de segurança do Windows. A causa exata do bloqueio não foi reproduzida em Windows.

Ações realizadas:
- Reescrito o bootstrapper Windows em Go com MessageBoxW, janela Win32 nativa, barra de progresso, consentimento Sim/Não e tratamento de erros. A abertura da interface deixou de depender do Setup.ps1; o script anterior foi removido da distribuição ativa.
- Quatro EXEs de inicialização na raiz, com ícone original: INSTALAR_ASTRAL.exe, ASTRAL.exe, ABRIR_ASTRAL.exe, ABRIR_ASTRAL_CELULAR.exe. O último seleciona modo Connect pelo nome. Verificação de instalação completa antes de confirmar nova instalação.
- BATs usam caminho relativo à própria localização, diretório de trabalho explícito, validação da existência do EXE e mensagem de erro com registro de diagnóstico. O BAT ainda pode piscar CMD por associação do sistema; para abertura direta sem CMD, usar o EXE.
- Proteção de instalação concorrente por mutex do Windows; liberação pelo sistema ao encerrar. Instalação parcial é preservada antes da substituição, com tentativa de rollback em caso de falha. Dados pessoais não são removidos.
- Download do Python de origem oficial com hash SHA-256 publicado; verificação Authenticode e publicador Microsoft para WebView2; pip usando índice oficial. Nenhuma alteração de política de execução e nenhuma desativação de proteção. PowerShell utilizado para tarefas específicas de sistema e diagnóstico, não para abrir a interface.
- Atualizados site, versão do cache PWA, links de download e ZIP público. Mantida raiz de GitHub Pages.
- Receita Inno Setup para distribuição convencional com aplicação pré-compilada e workflow com smoke test Windows e checksums. A assinatura digital exige certificado real do publicador. A receita não foi compilada nesta etapa.

O EXE inicial continua sendo um bootstrapper: após autorização, a primeira instalação usa internet para preparar bibliotecas e gerar o aplicativo local. Não se confunde com o binário definitivo já instalado. O pacote atual é unsigned; não foi submetido à Microsoft nem escaneado em Windows. Um aviso de segurança não deve ser ignorado. A causa exata do aviso precisa ser distinguida pelo texto exibido. Consulte PUBLICACAO_WINDOWS_SEGURA.md.

Testes: RESULTADO-REGRESSAO-V5_4.txt e RESULTADO-AUDITORIA-V5_4.json.
