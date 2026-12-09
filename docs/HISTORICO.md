# ASTRAL V3 — incremento de desenvolvimento

## Executar
- PC Windows: extraia `ASTRAL_PC`, abra `ABRIR_ASTRAL.bat` (Python 3.9+ instalado).
- Linux/macOS: entre na pasta ASTRAL_PC e rode `python3 ASTRAL_PC.py`.
- Celular vinculado: `python3 ASTRAL_PC.py --celular` (ou BAT correspondente). Mesmo Wi-Fi de confiança, QR e PIN por abertura. O protocolo original é HTTP local, não é seguro para expor na internet. Não redirecione portas do roteador.
- Site: publique o conteúdo de GITHUB_ASTRAL_CELULAR no GitHub Pages. Dados via IndexedDB; não há sincronização automática com PC.
- PROGRAMA_V1 preserva o lançador original que depende do núcleo externo não incluído. Para execução independente use ASTRAL_PC.

## Implementado nesta entrega
Laboratório V3 com harmônicos 1–360, pontos médios, distâncias angulares, antíscios, contra-antíscios, dracônico, concentração harmônica 1–32, dispersão de intervalos. Roda ilustrativa calculada com os dados do mapa ativo e exportação JSON. Diálogo responsivo, manifesto sem restrição de orientação, ícone e service worker experimental no site; correção da fila de pedidos que ficava bloqueada após uma falha. Downloads portáteis atualizados.

## Verificação realizada
10.000 casos sintéticos de geometria (limites, quantidade de pares, nodo dracônico, concentração); integração com cadastro fictício e mapa natal pelo API Python; compilação Python e sintaxe JS. Não foi executado teste visual de navegador ou dispositivo físico. Os 10.000 testes não validam astrologia nem abrangem todo o aplicativo.

## Ainda não implementado ou validado
Instaladores nativos sem Python para Windows, Linux e macOS; conexão remota pela internet com TLS e túnel seguro; todos os 30 motores experimentais; aprendizado estatístico, novos temas completos, backup/restauração do navegador, worker de cálculo, gestos avançados e auditoria completa. PWA offline depende de cache efetivamente preenchido, não testado no navegador. PIN local foi preservado e não revalidado de ponta a ponta. O ícone é novo e provisório. Dados pessoais e backups históricos do RAR não são incluídos no pacote de distribuição. Arquivo original não modificado. Nenhuma publicação externa efetuada.

## V3.2 — segunda leva
Na barra superior, abra Cruzamentos V3.2, selecione 1 a 12 mapas e ajuste harmônico e eixo. Exportação JSON disponível. M03, M05, M08, M14, M19, M20, M23, M25, M26 e M30 são implementações iniciais descritivas; o controle uniforme simplificado não valida astrologia. M30 coordena somente os componentes implementados. Oito paletas selecionáveis via variáveis CSS, preferência local; componentes com cores fixas ainda exigem revisão visual. Pacotes internos do site atualizados. Testes: 2.000 cenários sintéticos (invariância por rotação, distâncias e limites), integração API com dois mapas fictícios, sintaxe JS e compilação Python. Não houve teste visual, teste físico, publicação ou novos instaladores. Backup/restauração, worker, conexão segura remota e demais motores continuam pendentes.

## V3.3 — terceira leva
Abra **Tempo e família V3.3** na barra superior. M02 amostra trânsitos sobre pontos natais às 12 UTC durante 1–31 dias, com aspectos maiores e orbe de 2°. M12/M29 comparam três horários de nascimento (original e ±1–120 minutos). M04 compara conjunções do mesmo ponto entre 2–12 mapas selecionados pelo usuário, sem inferir parentesco. M21 permite registrar, excluir e cruzar acontecimentos informados com amostras de trânsitos; até 1.000 registros, cruzamento dos primeiros 30 de um mapa. O diário usa o armazenamento existente: IndexedDB no site e arquivos locais no PC. Exportação JSON do último resultado; não é backup integral nem restauração. As operações são descritivas e não comprovam previsões. Exclusão de pessoa retira seus eventos do diário ativo; cópias .bak e exportações anteriores podem conservar dados. Datas suportadas nos novos cálculos: 1900–2050. Seis testes automatizados passaram, incluindo 1.000 comparações geométricas sintéticas, mudança de data, diário e validação de entrada. Não houve execução visual em navegador ou dispositivos físicos. Instaladores nativos, conexão remota segura, backup/restauração integral e motores restantes ainda pendentes.

## V3.4 — Ciclos e tradições
- Botão Ciclos e tradições V3.4: comparação tropical/sideral, BaZi e numerologia; grafo de correspondências, diferenças de signos, redes de dispositores tradicionais, mapas alternativos de data/hora na mesma localização e busca de recorrência angular com autocorrelação.
- Ciclos: 2–730 dias, passo de 1–30 dias, amostras às 12 UTC. As métricas não são evidências preditivas.
- Backup JSON dos oito nomes de arquivos pessoais conhecidos, mediante confirmação; restauração ainda não implementada. Não inclui grafo externo, preferências de tema nem arquivos arbitrários.
- Testes: 12 métodos unittest aprovados, incluindo 360 casos de rede e 1000 casos familiares anteriores; sintaxe JS e compilação Python dos módulos alterados. Não houve teste em navegador físico, nem criação de instaladores nativos ou conexão segura via internet.


## V3.5
Sete motores iniciais M06/M10/M11/M16/M24/M27/M28, integrados ao painel Laboratório V3.5. M11 compara horários com ascendente alvo informado; não determina hora verdadeira. M24 compara contagens de aspectos. M28 guarda avaliações locais. O motor mestre ainda utiliza a implementação geométrica V3.2. Restauração integral, exportação do novo feedback no backup e visualizações avançadas pendentes. Teste de integração das oito operações com dois mapas fictícios e validação JSON; sintaxe JS verificada.

## V3.6 — Central experimental
Abra **Central V3.6** e selecione mapas e data. O novo orquestrador cataloga M01–M30, roda análises compatíveis com o contexto e informa explicitamente as demais. No teste com dois mapas fictícios, 24 motores analíticos executaram; M10/M11/M13/M21/M28 permanecem nos painéis específicos. M30 é o coordenador, não uma evidência independente. Resultados em painéis expansíveis, tabelas de até 100 linhas para séries/pares/padrões e JSON completo. Exportação de backup V3.4 agora inclui feedback_v35.json. Restauração ainda não implementada. Testes: integração com dois mapas, 30 entradas no catálogo, serialização JSON estrita, 12 métodos de regressão e sintaxe JS. Sem teste visual em navegador, instaladores nativos ou conexão segura pela internet; gráficos e gestos avançados continuam pendentes.

## V3.7 — Visualizações da central
Abra Central V3.7, selecione mapas e data, execute e expanda os motores. M04/M05/M19: matrizes simétricas; M02/M07/M22/M03: séries; M15: rede de regências. Controles +/−/Restaurar, seleção de elementos por clique ou teclado, rolagem e tentativa de gesto de pinça em dispositivos compatíveis. Dados originais, tabelas e JSON preservados. Cores das matrizes são relativas ao maior valor observado, não indicam compatibilidade. O cache PWA e o ZIP portátil interno foram atualizados. Nove verificações Node dos modelos gráficos e 12 testes Python de regressão aprovados. Sem teste de renderização em navegador, gestos em aparelho físico ou instaladores nativos. Restauração e conexão remota segura ainda pendentes. Não houve publicação externa.

## V3.8 — infraestrutura
- Dados e backup V3.8: exportação e prévia de importação, validação de estrutura, identificadores, coordenadas, preferências, pesos e feedback, confirmação por hash, cópia anterior e rollback em exceções de escrita. Substitui apenas os arquivos presentes; não é uma mesclagem de registros. Backup não inclui grafo externo. Validação de subestruturas históricas é parcial; não há garantia de recuperação em queda de energia. No navegador, persistência depende de IndexedDB e da sincronização bem-sucedida.
- Preferências locais de tema, modo e balões incluídas na exportação da interface. Cópia anterior também oferecida para download antes de restaurar.
- Página de download com pacote portátil real para os três sistemas (Python necessário). Workflow PyInstaller para gerar distribuições ZIP por sistema; não executado, não é instalador nativo nem assinatura de código. Dados do futuro binário em ~/.astral.
- PIN: cookie com duração reduzida a 12 horas e contador reiniciado após bloqueio. Rede local HTTP continua sem criptografia; não expor ao roteador. Não é conexão remota pela internet.
- Testes: 18 métodos Python (incluindo seis novos de backup), nove verificações gráficas anteriores, sintaxe e integridade de ZIP. Sem testes físicos ou de navegador. Web Worker e instaladores finais pendentes.

## V3.9 — Processamento em segundo plano
- A versão pública usa um Web Worker dedicado para inicialização do Pyodide, chamadas Python e sincronização IDBFS. As operações continuam serializadas. A interface recebe mensagens de fase (não porcentagens estimadas).
- A Central V3.9, nas três interfaces, permite descartar o resultado de uma investigação em execução. Não interrompe a operação Python nem libera a fila antecipadamente.
- Atualização de cache PWA e controle de falhas do worker; limpeza local aguarda a fila, desmonta IDBFS e solicita exclusão do banco.
- Testes: 18 métodos Python, nove verificações gráficas, teste Node com runtime Python simulado para ordem da fila, persistência e respostas. Sintaxe JS conferida. O Pyodide real em worker, IDBFS em múltiplas abas, desempenho em aparelhos físicos e comportamento offline ainda precisam de testes em navegador. Não há fallback automático para execução na thread principal. Sem cache novo de cálculos, binários compilados ou túnel remoto nesta etapa.

## V4.0 — Navegação consolidada
Menu Ambientes com busca por nome, código de motor e categoria, preservando o modo simples/profissional e os painéis existentes. Atalhos clássicos podem ser reexibidos. As três interfaces e o cache PWA foram atualizados. Não é uma reescrita dos motores. Sem testes físicos, compilação nativa ou túnel remoto.

## V4.1 — Cache de cálculos
- Cache LRU em memória: 256 entradas de posições e 256 de casas, sem arredondamento de chaves, com cópias defensivas dos resultados.
- Funções de limpeza e diagnóstico em efemerides.py. Não persiste dados em disco.
- Pacotes internos e versão de cache PWA atualizados.
- 22 testes Python aprovados (incluindo quatro novos métodos de cache).
- Cancelamento real, proteção entre abas, instaladores e conexão remota segura seguem pendentes; não validado em celular físico.

## V4.2 — Connect
- PIN novo a cada abertura, janela de vinculação de 15 minutos, sessão individual de até 12 horas, máximo de 32 sessões. Cinco erros por IP ou 30 globais em cinco minutos limitam tentativas. Sessões podem ser revogadas pelo painel do PC; POST /sair encerra a sessão individual. Cookies HttpOnly/SameSite=Strict, Secure quando TLS ativo. POST exige Origin correspondente. A rota de informações/revogação do celular permanece exclusiva da porta local.
- Acesso padrão HTTP em rede confiável. Não encaminhar portas do roteador. Acesso à distância exige VPN privada previamente configurada, por exemplo uma rede mesh; não há serviço intermediário incluso. A aplicação aceita endereços privados RFC1918, loopback, CGNAT e ULA. Use `ASTRAL_CONNECT_HOST` com o IPv4 da interface VPN para restringir o bind, e `ASTRAL_CONNECT_URL` para o endereço completo mostrado no QR (incluindo porta). Restringir o firewall aos dispositivos autorizados. O PIN não substitui a autenticação da VPN.
- HTTPS opcional: definir `ASTRAL_TLS_CERT` e `ASTRAL_TLS_KEY` para arquivos PEM válidos; TLS 1.2 ou superior. Configurar `ASTRAL_CONNECT_URL` com URL HTTPS correspondente ao certificado confiável pelo celular. Não ignorar avisos de certificado. Sem certificado, HTTP continua sendo o padrão; use somente uma rede confiável ou VPN criptografada. Não expor à internet pública. Não foi testada uma VPN externa nem o handshake TLS nesta entrega.
- Testes: 27 métodos Python, 9 modelos gráficos e fila de Worker simulado. Cinco testes novos usam servidor HTTP real em loopback com manipulador base fictício. Nenhum teste físico de celular. O lançador legado PROGRAMA_V1 depende da infraestrutura externa e não recebeu o novo gate; use ASTRAL_PC para testar Connect V4.2. Instaladores nativos ainda pendentes.

## V4.3 — distribuição
Receitas de instaladores Inno Setup (Windows), DEB (Linux) e DMG com aplicativo (macOS), além de ZIP portátil compilado. O workflow gera os artefatos no sistema-alvo. Não são instaladores compilados nesta entrega: PyInstaller não está instalado neste ambiente. Assinatura, notarização, instalação real e publicação permanecem pendentes. Dados do executável ficam em ~/.astral, fora da pasta instalada. A versão web continua oferecendo o ZIP com Python.

## V4.4 — Interface mobile
- Controles de toque de 44 px, menus roláveis, áreas seguras, diálogos adaptáveis e redução de movimento.
- Manipulação opcional dos gráficos experimentais: arrasto e pinça; desative para selecionar elementos. Área maior alternável.
- Componentes compartilhados seguem as oito paletas existentes; cor da barra do navegador acompanha o tema.
- Ainda não é uma auditoria visual completa; gestos e layout precisam de validação real em navegador e celulares.

## V4.5 — Auditoria ampliada
Executados 31 métodos unittest, incluindo 12.200 casos novos determinísticos (10.000 distâncias, 1.000 harmônicos, 300 efemérides, 900 casas). As comparações de efemérides e casas usam a mesma implementação sem cache, não uma referência astronômica independente. Nove modelos gráficos e worker simulado também aprovados. Não equivale à bancada proposta de um milhão de casos.

## V5.0 — Consolidação (candidato a lançamento)
Atualização das versões das receitas de distribuição e do download; cache PWA inclui 32 URLs locais (incluindo pacote Python); pacotes internos reconstruídos. Servidor PC rejeita Content-Length inválido, negativo ou acima de 4 MiB em vez de truncar. 31 testes Python, 9 gráficos e worker simulado passaram. Tentativa de teste Chromium bloqueada pelo ambiente (ERR_BLOCKED_BY_ADMINISTRATOR); não há validação visual. PyInstaller indisponível; instaladores nativos não compilados. VPN/TLS externo, Pyodide real, offline integral, cancelamento efetivo, concorrência entre abas, validação em aparelhos físicos e bancada de um milhão de casos permanecem pendentes. Não publicado. Esta versão é candidata a lançamento, não certificada.
