# -*- coding: utf-8 -*-
"""ASTRAL · monta astral/eventos_mega.json (concurso e data de cada sorteio da Mega-Sena) a partir da planilha que o doug já tem no PC
(projeto Mega-Sena). Só lê; NÃO copia as dezenas: a estatística da Mega fica com o MCR/SUTIL. Roda UMA vez (e de novo quando quiser atualizar).
Uso: python construir_mega.py <mega_historico_completo.xlsx> <saida.json>"""
import datetime, json, sys
import openpyxl


def main(ent, sai):
    wb = openpyxl.load_workbook(ent, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    linhas = ws.iter_rows(values_only=True)
    cab = [str(c) for c in next(linhas)]
    ic, idt = cab.index("Concurso"), cab.index("Data Sorteio")
    out = []
    for r in linhas:
        if r[ic] is None or r[idt] is None:
            continue
        d = r[idt]
        if isinstance(d, str):
            d = datetime.date.fromisoformat(d[:10])
        elif isinstance(d, datetime.datetime):
            d = d.date()
        out.append([int(r[ic]), d.isoformat()])
    out.sort()
    with open(sai, "w", encoding="utf-8") as f:
        json.dump({"fonte": f"planilha local do doug ({ent}), lida em {datetime.date.today():%d/%m/%Y}; só concurso e data",
                   "sorteios": out}, f, ensure_ascii=False, separators=(",", ":"))
    print(len(out), "sorteios;", out[0], "...", out[-1])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
