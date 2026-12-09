# V5.2 — execução desktop
- Lançadores da raiz detectam instalação nativa padrão; fallback instala cópia por usuário e venv, com autorização e Python existente.
- WebView substitui navegador externo; servidor fica na interface loopback. Connect continua opcional.
- Ícone original convertido para ICO e ICNS; receitas de build e atalhos atualizados. Atalho na pasta é gerado quando possível (Windows .lnk, Unix script pelo bootstrap).
- Não há binários compilados nesta entrega. Python, acesso à internet e dependências de GUI podem ser necessários. Não houve teste GUI ou instalação física; os ícones de janela/taskbar nativos dependem da compilação e do SO.
- HTML, JSON, MD e arquivos de dados não são lançadores; não devem executar instalações. A página GitHub continua web.
- Testes: 34 métodos Python, 9 verificações gráficas, Worker simulado, sintaxe shell e integridade ZIP. Não se trata de validação de instalação real.
