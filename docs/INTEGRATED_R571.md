# ASTRAL 5.7.1 — Cabeçalho integrado Windows

Mantém a lua C aprovada, as paletas, o efeito de vidro e os cálculos da 5.7. Remove a legenda clássica do Windows. A moldura nativa retém WS_THICKFRAME e trata WM_NCCALCSIZE, WM_NCHITTEST e WM_GETMINMAXINFO, sem interpor controles HTML nas abas da aplicação. A faixa superior é integrada ao tema, com três botões fixos e área de arraste; bordas de reserva iniciam os gestos nativos ao receber eventos do WebView2. A ponte expõe apenas ações da janela própria.

A validação é feita no backend/WebView2 com dados fictícios e sem instalar na versão produtiva. O marcador de release é 5.7.1. O padrão móvel web não recebe o shell Windows. A release Windows convencional é produzida em ambiente isolado; Linux/macOS não testados neste host.

## Validação Windows 5.7.1
- Cabeçalho integrado escuro, sem WS_CAPTION clássico; WS_THICKFRAME nativo, margem escura no host, recorte arredondado restaurado e área útil correta maximizada. Três controles fixos em 1150/820/570 px; sem overflow global; navegação por teclado e roda funcional.
- QA real de fonte: 8/8 bordas/cantos e arraste por mouse físico na janela isolada (QA6 + QA7), minimização, maximização, restauração e fechamento reais. O canto superior esquerdo foi repetido após perda de foco; prova complementar aprovada. Dados de teste fictícios, sem acesso a mapas pessoais.
- QA congelado: 57/57 verificações executadas aprovadas; recursos ICO, mapa natal/casal, legenda integrada e comportamento Win32, com quaisquer abstenções físicas documentadas no recibo.
- Instalador convencional: ASTRAL_5.7.1_Instalar_Windows_x64.exe; SHA-256 74e64d718fce97829ac69302c220b2c34d4872e71bef28e7e3f353368c8c0f55. Desktop congelado SHA-256 f1718fe283007d8e60d621d039704f8f0830955da7dcb1c9ab2731c512d0e55b; bootstrap SHA-256 e53a08b7f857297bdfc8397f5092a98e199b8b7dc6952082b1f90a4683cefdc1.
- Instalador ainda não executado sobre o programa pessoal nesta homologação. Linux/macOS não testados no host.
