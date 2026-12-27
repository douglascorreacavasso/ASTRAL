# Validação ASTRAL 5.6 — Windows
- 23 rotas reais × três resoluções: 69/69; 42/42 verificações de tema e formato; zero erros JavaScript.
- Regressão Python: 50/50 testes (inclui os cinco novos casos Celestial). Auditoria determinística: 1.000.000 casos de quatro perfis (não é validação astronômica independente).
- Executável Windows R2 compilado: 9/9 tamanhos de ícone presentes no PE, 9/9 no instalador, teste de API congelada e janela real com moldura integrada/ícone ICO aprovado.
- Bootstrap GUI real: saída 0. Instalador executado sem reiniciar; payload de 336 arquivos conferido por SHA-256, dados locais inalterados antes de abrir. Aplicativo aberto, recurso do tema V5.6 HTTP 200.
- Ícone da janela comparado pixel a pixel com ícone instalado a 32 px: MAE 0.0. Notificação de atualização do Shell emitida, sem reiniciar o Explorer.
- Instalador convencional SHA-256: d17f7cd0d1a2eb047f7390ce55a34b6b551d4ebb5b4a971f6080e45ccee9bb0d.
- Executável SHA-256: ad334034a2ac69128d914db51b75d05235a1214db224d8eac5e6b5d08dcae960.
- Os dados de teste são fictícios; não há mapas ou dados particulares no commit. Linux/macOS e execução Pyodide via CDN não foram homologados localmente. A página de download oferece também o pacote fonte; instalador sem assinatura.
