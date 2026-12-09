# ASTRAL 5.5 — seletor de paletas

- Dez esferas antes de Ambientes, com seleção instantânea, indicação de tema ativo, nome acessível, navegação por teclado e rolagem horizontal no celular. Seletor textual mantido.
- O tema padrão é Observatório (roxo e dourado); novos Branco e ouro e Neon (ciano/magenta), além das sete paletas anteriores restantes.
- Variáveis CSS globais para superfícies, cartões, títulos, menus, painéis, entradas, mensagens e controles; diagramas com cores semânticas, QR codes e exportações mantêm suas cores próprias.
- Armazenamento local com a mesma chave de preferências anterior, restauração validada e sincronização entre abas via evento storage. Perfil WebView local não privado para preservar preferências entre sessões. Cache PWA atualizado.
- O instalador gráfico Windows foi recompilado para detectar a presença dos recursos da V5.5 e oferecer atualização de uma versão anterior, preservando seus dados. Scripts POSIX também verificam os recursos da versão. A atualização é feita com confirmação e não desativa proteções do sistema.

## Verificações executadas
- 150 combinações: 10 temas × 3 interfaces distribuídas × 5 dimensões de tela. Chromium headless renderizou o HTML/CSS/JS reais, com fragmento inicial do motor Python e fixture de armazenamento simulado, sem navegação HTTP/Pyodide. Testados clique, seleção, contraste dos elementos principais, restauração simulada e limites da faixa superior.
- 43 testes Python de regressão, 9 verificações de modelos gráficos, Web Worker simulado e sintaxe JS.
- 1.000.000 verificações da bancada determinística estrutural (rotas, isolamento modelado, lógica angular e pacotes internos); não são instalações reais nem agentes autônomos.
- Compilação cruzada dos quatro bootstrapppers Windows GUI e seis ícones verificados. Não houve execução em Windows real, teste físico de celular ou assinatura digital.

A primeira instalação/atualização pode exigir internet e preparação local das dependências, como na V5.4. Feche o aplicativo antigo e abra ASTRAL.exe da nova pasta. Os mapas armazenados em ~/.astral não são substituídos. O seletor aplica cores da interface, não altera os cálculos ou as cores simbólicas de relatórios e mapas exportados.
