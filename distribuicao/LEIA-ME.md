# Instalação e compilação V5.3

Para usuários, os lançadores estão na raiz. Windows: `INSTALAR_ASTRAL.exe` (compilado em PE32+ GUI, x86-64, com ICO original). macOS: `INSTALAR_ASTRAL.app`; Linux: `INSTALAR_ASTRAL_LINUX` (ELF x86-64). O instalador Windows usa WinForms e instala/gera o aplicativo após confirmação. A instalação inicial requer internet. O binário final ASTRAL.exe é criado no dispositivo; não está compilado dentro do ZIP. macOS e Linux precisam de Python 3.11+ com Tk.

Para desenvolvedores, `python distribuicao/build.py` executa a receita de empacotamento com PyInstaller no sistema-alvo. O workflow GitHub Actions manual ou por tag v* gera artefatos para as plataformas. As receitas Inno Setup, DEB e DMG não foram executadas neste ambiente. Os binários não estão assinados. `distribuicao/windows/BUILD.md` documenta a compilação reproduzível do lançador e a validação do ícone.

Dados de binários ficam em ~/.astral. Não exponha a porta HTTP do modo celular na internet. Não publique dados pessoais.
