# ASTRAL 5.7 — Vidro celestial

Refinamento visual original renderizado em Blender local com uma thread e paleta CIS. Preserva a lua e os anéis, acrescenta vidro de transmissão real e geometria chanfrada aos assets, além de 320 partículas do céu estático. O efeito ambiental tem pulsação gradual de 9 segundos, removida em prefers-reduced-motion e na impressão. Não utiliza áudio, dados pessoais ou recursos gráficos baixados.

Os 10 temas anteriores continuam selecionáveis; as cores semânticas, cálculos astrológicos e controles foram preservados. O QA local de origem passou 96/96 verificações no navegador real com backend ASTRAL, três resoluções e pessoas fictícias; os resultados são leitura simbólica, não probabilidade ou previsão comprovada.

A release Windows convencional é produzida por PyInstaller e Inno Setup, usa a versão 5.7.0 no marcador da interface e nove tamanhos de ícone. O bootstrap identifica a versão exata. O teste de arquivo congelado, recursos de ícone, hashes e regressão da release são registrados separadamente. Não distribuir sem conferir os recibos e a origem do instalador.

## Validação final Windows
- Lua original mais larga em vidro âmbar luminoso, mantendo aro e estrelas; variante C de contraste amostrado 11,1:1 a 16 e 32 px, 11,3:1 a 48 px. PNG, ICO com nove dimensões e ICNS espelhados.
- Moldura nativa redimensionável restaurada: minimizar, maximizar/restaurar e fechar são botões do sistema, não controles HTML; regiões Win32 de arraste e oito bordas/cantos verificadas. Em Windows 10 com tema clássico, a cor da barra nativa depende do sistema. Região arredondada aplicada na janela restaurada, retirada ao maximizar.
- QA nativo real de fonte: 32/32 verificações em WebView2, três larguras, HWND e comandos do sistema, HICON real; sem injeção global de mouse. QA do executável congelado: 36/36 verificações aprovadas, incluindo recursos ICO, mapas fictícios, HTTP e shell nativa.
- Instalador convencional 5.7: ASTRAL_5.7_Instalar_Windows_x64.exe; SHA-256 95a55aa1ccb22ebcf77a8b5fcaa01ee79565bb784a83a46debe934fabbbd2bf6.
- Executável desktop congelado SHA-256 a14e59c1373bbf0fdc60db41777349f89e0f00584c7f25b0dbc253493601d7d4. Bootstrap SHA-256 7cc22ae7dd83910b06fd693edfab7ea5970e6755ea4999501c3b9a09937abbd7.
- O instalador convencional ainda não foi executado sobre a instalação pessoal nesta validação do candidato. Nenhuma informação pessoal foi incluída. Mac/Linux não testados neste host.
