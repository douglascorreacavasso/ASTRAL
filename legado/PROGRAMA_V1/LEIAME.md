# ASTRAL V1 (projeto 28)
Programa de mapa astral. Abrir: `ASTRAL.bat` (janela própria). Linha de comando: `INICIAR_ASTRAL.bat` ou `astral.py` (natal, dia, casal, testar, simular, retorno, frase).
Pastas: `astral\` (motor, textos, tradições, dia e hora, formatos, GEP, críticos), `web\` (interface), `DADOS\` (pessoas e retornos, só neste PC), `SAIDA\` (exportações), `ferramentas\` (montadores dos arquivos locais).
Telas: `..\TELAS_V2\NAVEGACAO.md`. Relatórios: `C:\Users\Douglas\Downloads\RELATORIOS_SAIDA_CLAUDE_douglas.cavasso\18NOV_astral_formatos\RELATORIO.md` e `...\19NOV_astral_offline\RELATORIO.md`.

## 19/11/2026 (V2 do cálculo, 100% offline)
- Efemérides: VSOP87D + Meeus (arquivo local `astral\efem_tabelas.json`); conferido com a Swiss Ephemeris: até 0,002° nos planetas.
- Fusos e horário de verão 1931–2019: `astral\fusos_brasil.json` (tzdata 2026.6). Cidades: `astral\municipios_br.json` (5.570 municípios do IBGE).
- 18 formatos de saída nos 3 modos (novos: calendário .ics, AAF, A4, carrossel, linha do tempo, áudio .wav, compatibilidade). PDF funciona mesmo sem reportlab.
- Os três JSON locais são montados UMA vez pelos scripts de `ferramentas\` (o programa nunca baixa nada).
- Testes: `astral.py testar` (23 críticos).

## 20/11/2026 (V3)
- **Nome de registro:** campo novo `--nome-registro`, usado na numerologia.
- **DIA ALVO:** `astral.py alvo --quando DATA [--quando-hora HH:MM]` mostra os cestinhos por área, cada item com horário de início e fim e força. `--dias N` gera o calendário dia a dia.
- **Dois níveis de formato:** `--nivel usuario|profissional|ambos` (o padrão é `ambos`). Na exportação, cada nível vai para a sua subpasta, `usuario\` ou `profissional\`.

## 20/11/2026 (V4)
- **Numerologia completa** no mapa: lições, dívidas, desafios e pináculos.
- **Ano cronológico** (`astral\ano.py`): melhores e piores períodos por área, com o motivo.
- **Astrocartografia** (`astral\lugares.py`).
- **Védica e chinesa** (`astral\oriente.py`):
  - védica: Lahiri, nakshatras e dashas
  - chinesa: Tai Sui, choques e 9 Estrelas Ki
- **Mapa cruzado** (`astral\cruzado.py`).
- **Coisas e eventos** (`astral\coisas.py`):
  - Mega-Sena, com 1º sorteio em 11/03/1996 em Brasília
  - os sorteios ficam em `astral\eventos_mega.json`, montado por `ferramentas\construir_mega.py`
  - é leitura simbólica, não previsão de números
- **Formatos e testes:** 25 formatos (novos: ano, lugares e cruzado). `astral.py testar` roda 32 críticos.

## Comando estável: tabela astrológica dos sorteios da Mega (para o MCR/SUTIL)
```
python astral.py mega-tabela [--inicio 1] [--fim 2929] [--saida E:\pasta\mega_tabela.csv]
```
- Lê só os arquivos locais, sem internet. Não grava nada no grafo nem em `DADOS\`; escreve apenas o arquivo pedido.
- Sem `--saida`, o arquivo vai para `saidas\mega_tabela_AAAAMMDD_HHMMSS.csv`, ou para a pasta da variável `ASTRAL_SAIDA`.
- **CSV:**
  - separador `;`, UTF-8 com BOM (abre certo no Excel), uma linha por concurso
  - ao lado sai um `_meta.json` com versão, colunas, aviso e hora usada
- **JSON:** se `--saida` terminar em `.json`, sai `{"meta": ..., "sorteios": [...]}`.
- **Versão `astral_mega_tabela_v1`, com 39 colunas nesta ordem:**
  - `concurso, data, hora_usada, fuso_usado, jd_ut, dia_semana`
  - `<corpo>_lon` (longitude tropical em graus, de 0 a 360) para sol, lua, mer, ven, mar, jup, sat, ura, net, plu e nod (nó verdadeiro)
  - `<corpo>_signo`, na mesma ordem
  - `lua_fase, lua_fase_angulo, retrogrados` (nomes separados por `|`)
  - `dia_universal, dia_pessoal_mega, ano_pessoal_mega`
  - `aspecto_1, aspecto_2, aspecto_3`: os aspectos mais fortes do céu do sorteio sobre o mapa da Mega, com a força entre parênteses
  - `n_aspectos, nota_simbolica` (nota de 5 a 95)
- **Regra:** nenhum nome ou ordem de coluna muda sem trocar a versão. O teste `c_mega_tabela` vigia isso e confere as posições com a Swiss Ephemeris.
- **Hora:** todas as linhas usam 20:00 de Brasília, já com o horário de verão quando havia. Sorteios antigos podem ter sido em outra hora.
- **Aviso:** é leitura simbólica, não previsão. Nenhum dado desta tabela indica dezenas.
- **Tempo:** os 2.929 sorteios levam cerca de 12 s.

Escrito por Claude em 18, 19, 20 e 21/11/2026 (infraestrutura). Ferramenta de reflexão; não substitui orientação médica, jurídica ou financeira.
