# Publicação Windows segura — ASTRAL

Um aviso de aplicativo desconhecido / publicador não identificado não equivale automaticamente a detecção de malware. O SmartScreen usa reputação do hash e do publicador. Um arquivo recém-compilado, inclusive assinado, pode ainda receber aviso. Não desative o Defender/SmartScreen, não remova as marcações de origem da internet, não instale certificados de confiança improvisados e não use exceções de antivírus.

## Forma recomendada de distribuir
1. Compilar a aplicação em ambiente Windows controlado usando o workflow `Build ASTRAL desktop`, que usa PyInstaller e Inno Setup para produzir `ASTRAL-win32-x86_64.exe` (quando a máquina de build for x86-64). A execução do workflow exige GitHub Actions habilitado. Os binários ficam nos artefatos da execução, não automaticamente na página pública.
2. Usar certificado Authenticode de assinatura de código válido ou serviço de assinatura confiável associado à identidade real do publicador. A assinatura deve ser aplicada aos executáveis do projeto antes da publicação, incluindo o aplicativo interno e o instalador final. Usar um timestamp confiável. Guardar chaves privadas fora do GitHub e do ZIP. Não há certificado disponível nesta revisão.
3. Validar assinatura e hash SHA-256, testar uma instalação limpa em Windows com Defender ativo e publicar somente a versão aprovada. O instalador convencional elimina a necessidade de baixar Python e compilar ASTRAL no computador do visitante; WebView2 pode continuar sendo requisito.
4. Se o Defender identificar um malware pelo nome, interromper a execução e investigar a detecção. Se a análise confirmar falso positivo, submeter o arquivo ao portal oficial da Microsoft para análise. Não contornar a detecção.

Referências oficiais:
- https://learn.microsoft.com/pt-br/windows/apps/package-and-deploy/smartscreen-reputation
- https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool
- https://www.microsoft.com/en-us/wdsi/filesubmission

A Microsoft Store também oferece distribuição com assinatura gerenciada pela Microsoft. A aplicação ainda não foi submetida à Store. Nenhuma destas opções garante que todo aviso de segurança de terceiros desaparecerá.
