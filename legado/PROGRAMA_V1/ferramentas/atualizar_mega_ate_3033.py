# -*- coding: utf-8 -*-
"""ASTRAL · acrescenta em astral/eventos_mega.json os sorteios que faltavam (o arquivo parava no 2929).
Fonte: dados_sena\\saida_tratada.xlsx, aba "Numeros" (concurso e data), a mesma fonte limpa que o MCR usou. Só lê concurso e data;
não copia dezenas. Nunca troca uma data que já estava no arquivo; só acrescenta concursos novos. Backup antes.
Claude, 22/11/2026 (pedido do doug: cruzar o ASTRAL com o MCR, inclusive no grupo 2940–2950)."""
import datetime, json, os, shutil
import openpyxl

AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(AQUI, '..', 'astral', 'eventos_mega.json')
FONTE = r'D:\PROGRAMAS\MY_AI\MEGA SENA\Machine_Learning_MEGA\Machine_Learning_3\Machine_Learning_3\Machine_Learning_2\dados_sena\saida_tratada.xlsx'
bk = ARQ + '.antes_3033_22nov'
if not os.path.exists(bk):
    shutil.copy2(ARQ, bk)
atual = json.load(open(ARQ, encoding='utf-8'))
tem = {c: d for c, d in atual['sorteios']}
ws = openpyxl.load_workbook(FONTE, read_only=True, data_only=True)['Numeros']
cab = None
novos = 0
for r in ws.iter_rows(values_only=True):
    if cab is None:
        if r and 'Concurso' in r:
            cab = list(r); ic, idt = cab.index('Concurso'), cab.index('Data Sorteio')
        continue
    if r[ic] is None or r[idt] is None:
        continue
    d = r[idt]
    if isinstance(d, datetime.datetime): d = d.date()
    elif isinstance(d, str):
        d = datetime.datetime.strptime(d[:10], '%d/%m/%Y').date() if '/' in d else datetime.date.fromisoformat(d[:10])
    c = int(r[ic])
    if c not in tem:
        tem[c] = d.isoformat(); novos += 1
atual['sorteios'] = sorted([c, d] for c, d in tem.items())
atual['fonte'] = atual.get('fonte', '') + f' + saida_tratada.xlsx (aba Numeros) em {datetime.date.today():%d/%m/%Y}, {novos} concursos novos'
json.dump(atual, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(novos, 'concursos acrescentados; agora vai até', atual['sorteios'][-1])
