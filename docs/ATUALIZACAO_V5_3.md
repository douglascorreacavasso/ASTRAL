# V5.3 — correção da instalação gráfica

## Implementado
- Instalador Windows `INSTALAR_ASTRAL.exe` realmente compilado com Go para x86-64, subsistema gráfico, ICO original incorporado e verificado nos seis tamanhos. Invoca WinForms por processo PowerShell oculto. Não há confirmação no CMD.
- Confirmação gráfica Sim/Não, progresso por marcos reais de instalação, tratamento de falhas e logs. O BAT apenas encaminha ao EXE. O CMD pode piscar brevemente quando um BAT é aberto pelo Explorador; o EXE direto evita isso.
- Verifica instalação nativa existente antes de solicitar consentimento. Prepara Python e WebView2 somente quando necessário, valida o SHA-256 publicado do Python e Authenticode do WebView2, instala dependências e compila ASTRAL.exe com PyInstaller no dispositivo. Não altera permanentemente a política de execução PowerShell.
- Instala em pasta do usuário, tenta criar atalhos e lançador na pasta de origem, não remove dados pessoais. Proteção contra duas instalações simultâneas no Windows.
- Lançador macOS .app com ICNS e Linux ELF, com interface de instalação Tk quando os pré-requisitos existem. As receitas de empacotamento nativo permanecem disponíveis.
- Recriação do pacote público para computador, atualização das instruções do site, manutenção do index.html e workflows na raiz.

## Verificações realizadas neste ambiente
- 40 testes Python (34 anteriores e 6 novos testes estáticos do contrato do instalador).
- 9 verificações dos modelos gráficos; Web Worker simulado aprovado; sintaxe JS e shell validada.
- PE x86-64, subsistema GUI, grupo de ícones e seis imagens internas comparadas byte a byte com ICO original; ELF x86-64 e estrutura Info.plist inspecionados.
- 1.000.000 casos determinísticos de auditoria estrutural: 250.000 rotas públicas, 250.000 modelo de isolamento, 250.000 invariantes do motor angular e 250.000 URLs do Web Worker. 65 referências. Não são um milhão de instalações, nem agentes de IA autônomos.
- O ZIP final e o ZIP público foram validados por CRC e consistência dos arquivos; código do motor preservado.

## Bloqueios e limitações
Não há Windows, PowerShell/WinForms de execução, Wine, macOS nem ambiente desktop gráfico real disponível para validar o fluxo visual e a compilação no sistema-alvo. Não foi executado o instalador Python/WebView2, nem o aplicativo final. Os testes novos são estáticos. O EXE gráfico é real, mas não é um pacote MSI/Inno Setup autocontido com todas as dependências; requer internet para a primeira instalação. O aplicativo completo ainda será compilado localmente. O lançador não está assinado digitalmente e pode receber aviso do SmartScreen. macOS/Linux ainda exigem Python 3.11+ com Tk e componentes gráficos. Não há garantia de execução nessas plataformas sem teste real. O progresso é por marcos, não medição exata de bytes. A publicação efetiva não foi realizada. Os testes anteriores de astrologia continuam sendo regressão matemática e não validação preditiva.
