# ASTRAL V5.5 — esferas de temas, desktop e GitHub

## Windows 10/11 x86-64
Extraia **todo** o ZIP em uma pasta nova. Abra `ASTRAL.exe`, `ABRIR_ASTRAL.exe` ou `INSTALAR_ASTRAL.exe`. Todos são o mesmo bootstrapper nativo, com o ícone original e subsistema Windows GUI. `ABRIR_ASTRAL_CELULAR.exe` inicia o modo Connect. Se já houver instalação atualizada em `%LOCALAPPDATA%\Programs\ASTRAL`, abre diretamente o aplicativo. Uma versão antiga recebe a confirmação gráfica de atualização. Caso contrário, a janela nativa solicita Sim/Não e mostra o progresso por etapas. A primeira instalação requer internet para baixar componentes oficiais, criar ambiente Python e compilar a aplicação desktop. A janela do aplicativo usa WebView, sem navegador externo.

Os BATs usam caminho absoluto baseado na própria pasta, diretório de trabalho explícito, verificação de existência e diagnóstico imediato de erro. Um BAT pode piscar o CMD por associação do Windows; os EXEs são a opção sem console. A versão 5.4 não inicia o assistente por script PowerShell e não modifica políticas de execução. PowerShell continua sendo usado para funções específicas do sistema, como validação Authenticode do WebView2 e criação de atalhos. Os erros do bootstrapper são apresentados em janela e registrados em `%LOCALAPPDATA%\ASTRAL-build\startup.log` ou em `jobs\install-*\install.log`.

O aplicativo final fica em `%LOCALAPPDATA%\Programs\ASTRAL\ASTRAL.exe` com sua pasta `_internal`. O assistente preserva instalações incompletas antes da substituição, e não remove os dados pessoais em `~/.astral`. Uma instalação existente da V5.7.1 é reutilizada; versões anteriores recebem confirmação de atualização. A pasta extraída já contém os EXEs de inicialização com ícone; não copie o EXE final instalado isoladamente.

O bootstrapper foi compilado e seus recursos verificados, mas não foi executado em Windows real neste ambiente. Ele ainda não possui assinatura digital. Não desative o Defender/SmartScreen. A alternativa de distribuição convencional está nas receitas Inno Setup e no workflow `Build ASTRAL desktop`; a compilação do pacote convencional e assinatura de código permanecem dependentes de Windows e do certificado do publicador. Consulte `docs/PUBLICACAO_WINDOWS_SEGURA.md` no repositório completo.

## macOS e Linux
Abra `INSTALAR_ASTRAL.app` no Finder ou `INSTALAR_ASTRAL_LINUX` (Linux x86-64); há também os scripts `.command` e `.sh`. O instalador gráfico usa Python 3.11+ com Tk e componentes do sistema já disponíveis. Pode requerer libGL/XCB/Qt ou bibliotecas de GUI em Linux. O macOS necessita de permissões conforme as políticas de Gatekeeper; o bundle não está assinado/notarizado. Se o aplicativo atualizado existir em local padrão, abre diretamente. Senão, apresenta confirmação e gera o executável na máquina. Não testado em macOS ou em desktop Linux real. As receitas de EXE Inno Setup, DEB e DMG de distribuição permanecem em `distribuicao/` e não são binários prontos.

## Publicação
Extraia diretamente na raiz do repositório, preserve `.github` e `.nojekyll`. Em Settings → Pages → Source, selecione **GitHub Actions**. O workflow publica `index.html`, `download.html`, manifesto, Service Worker e `site/`. A página de download aponta para `site/publico/ASTRAL_para_PC.zip`, que contém os mesmos instaladores e lançadores da raiz. Não publique dados, certificados, logs ou backups pessoais. A versão de celular funciona no navegador com armazenamento individual; a primeira carga web requer CDN Pyodide. ASTRAL Connect pela internet requer configuração VPN/HTTPS segura. Não abra portas diretamente no roteador.

## Organização
- `ASTRAL_PC/`: motor, interface desktop e Connect.
- `site/`: versão pública e pacotes.
- `distribuicao/`: assistente, código do launcher, receitas de compilação.
- `docs/`, `testes/`: histórico e testes; `legado/`: versões anteriores não publicadas.

## V5.5 — Esferas de temas
A barra superior recebeu dez esferas: Observatório (roxo e dourado, padrão), Branco e ouro, Neon, Nebulosa, Solar, Lunar, Hermético, Esmeralda, Abismo e Rubi. Clique para aplicar imediatamente a paleta; o seletor textual continua disponível. A escolha é armazenada localmente e incluída no backup de preferências. No desktop, a nova distribuição preserva o perfil WebView e verifica a presença dos recursos da V5.5 antes de abrir uma instalação antiga. Feche o ASTRAL instalado e execute o `ASTRAL.exe` da nova pasta extraída; autorize a atualização gráfica se solicitada. A versão pública usa os mesmos temas e cache PWA atualizado. Cores semânticas de diagramas, QR e relatórios exportados permanecem independentes da paleta da interface. Instaladores continuam sem assinatura digital. A atualização local ainda requer as dependências da V5.4 e internet.


## V5.7.1 — Cabeçalho integrado
- Sem barra de título clássica no Windows: três botões fixos, cabeçalho escuro integrado, moldura arredondada e regiões de arraste/redimensionamento nas bordas e cantos nativos.
- Lua C dourada iluminada, vidro e 10 paletas preservados. A abertura no Windows usa a moldura Win32 sem legenda clássica.
- Correções de navegação compacta no desktop, sem alterar a interface móvel.
- Versão exata confirmada pelo marcador local; ver docs/INTEGRATED_R571.md.

## V5.7 — Vidro celestial
- Lua mais larga e anel preservado, reflexos em materiais tridimensionais renderizados localmente em Blender.
- Painéis com superfície vítrea, estrelas suaves e redução de movimento (fundo estático). Todos os dez temas e mapas existentes foram preservados.
- O instalador identifica versão exata 5.7.0 por marcador local e conserva dados do usuário. Consulte docs/CELESTIAL_R57.md.

## V5.6 — Celestial
- Novo formato **Celestial** e **Celestial SVG**, selecionável em Meu mapa e Nós dois, além da exportação. Roda e notas vêm do motor astrológico local; nenhum resultado está fixado no código.
- O design compartilhado de 23 rotas preserva navegação e dez temas. O tema Observatório usa uma imagem real renderizada no Blender, com paletas de referência do CIS. A lua crescente original recebeu acabamento dourado 3D, com nove tamanhos ICO, PNG PWA e ICNS.
- Restaurado o verificador de posições/casas (gabarito do histórico), sem alterar efemérides. A moldura integrada Windows mantém os controles anteriores.
- Testes locais: 69/69 combinações de rota/resolução em servidor real e Edge, 42/42 testes de temas e cartão, 0 erros JS. Cinco testes de exportação Celestial. Os mapas de teste são fictícios; não se publicam dados pessoais.
- Windows: os lançadores da raiz têm ícone verificado. O instalador convencional pode ser compilado com PyInstaller e Inno Setup. Não há assinatura digital. Linux/macOS e PWA real pelo CDN não foram homologados nesta rodada.
- Para voltar à versão anterior, mantenha o instalador/commit anterior e backups de dados; não apague ~/.astral. As alterações de formato são aditivas.
- Astrologia = leitura simbólica, não instrumento científico de previsão ou compatibilidade real.

### Reproduzir a arte
`blender --background --factory-startup --threads 2 --python scripts/render_celestial.py -- pasta-de-saida paleta.json`
Paleta usada em `docs/celestial-palette.json`. O render é local, sem dados pessoais. Para recompilar lançadores Windows: `python scripts/build_bootstrap_celestial.py caminho-do-go.exe pasta-nova`.

## Candidato 5.7.2 — CAIN R24
Consulte [integração CAIN R24 ASTRAL](docs/CAIN-R24-ASTRAL.md). Rotas e desafios de estudo compostos, fallback criativo do gerador misturado, memória CAIN isolada. Este branch não substitui os downloads estáveis 5.7.1 sem homologação.
