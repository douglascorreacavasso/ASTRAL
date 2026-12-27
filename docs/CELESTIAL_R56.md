# ASTRAL — Celestial R56
Escopo: design de todas as 23 rotas via tema compartilhado, cartão natal/casal/trânsito dinâmico, ícone e arte offline.
Motor: funções ASTRAL preexistentes; novos formatos HTML e SVG. Observatório usa render local Blender (Cycles CPU, 2 threads, 512x512 e 1440x810), cores de referência do CIS. Sem assets externos.
QA: 69/69 rotas em 1440x900, 390x844 e 844x390. 42/42 testes de seleção de tema e cartão; zero falhas JavaScript. Testes com pessoas fictícias. Recuperado c_gabarito do legado após falha real de ImportError na rota Início.
Limitações: teste Edge local não equivale a Pyodide CDN, Linux/macOS ou homologação humana integral; nenhum dado pessoal publicado. O instalador Windows é sem assinatura.

Regressão: 50/50 testes Python passaram em ambiente isolado no Windows. Corrigidos também o contrato do gerador Windows (sem contornar política), o teste de caminho Linux executado no Windows e o verificador de iconografia. A primeira instalação candidata detectou uma incompatibilidade System.Drawing.Icon ao abrir a janela usando PNG; a revisão R2 usa ICO no Windows e foi testada no shell real com o ícone ativo.

Instalador convencional R2: ASTRAL_5.6_Instalar_Windows_x64.exe; SHA-256 d17f7cd0d1a2eb047f7390ce55a34b6b551d4ebb5b4a971f6080e45ccee9bb0d; 9/9 recursos do ícone no instalador e executável, API congelada e shell com ícone testados.
[Galeria das 23 telas (dados fictícios)](visual/ASTRAL-5.6-Galeria-23-Telas.png).
