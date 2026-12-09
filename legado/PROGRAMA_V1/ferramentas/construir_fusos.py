# -*- coding: utf-8 -*-
"""ASTRAL · monta a tabela LOCAL de fusos e horários de verão (astral/fusos_brasil.json) a partir dos arquivos da tzdb
que vêm no pacote 'tzdata' (PyPI), sem instalar nada: lê os arquivos binários com zoneinfo.ZoneInfo.from_file.
Roda UMA vez. Uso: python construir_fusos.py <pasta tzdata/zoneinfo> <saida.json> <versao>"""
import datetime as dt, json, os, sys
from zoneinfo import ZoneInfo

ZONAS = ["America/Sao_Paulo", "America/Bahia", "America/Fortaleza", "America/Recife", "America/Maceio", "America/Belem", "America/Santarem",
         "America/Araguaina", "America/Cuiaba", "America/Campo_Grande", "America/Manaus", "America/Eirunepe", "America/Porto_Velho",
         "America/Boa_Vista", "America/Rio_Branco", "America/Noronha", "Europe/Lisbon"]
U = dt.timezone.utc
E0 = dt.datetime(1970, 1, 1, tzinfo=U)


def main(pasta, saida, versao):
    out = {"fonte": f"IANA tzdb (pacote tzdata {versao}); instantes UTC em segundos desde 1970 e deslocamento em segundos", "zonas": {"UTC": [[-2208988800, 0]]}}
    for z in ZONAS:
        with open(os.path.join(pasta, *z.split("/")), "rb") as f:
            zi = ZoneInfo.from_file(f, key=z)
        t, fim = dt.datetime(1900, 1, 1, tzinfo=U), dt.datetime(2040, 1, 1, tzinfo=U)
        tr = [[int((t - E0).total_seconds()), int(t.astimezone(zi).utcoffset().total_seconds())]]
        while t < fim:
            t2 = t + dt.timedelta(hours=6)
            o1, o2 = t.astimezone(zi).utcoffset(), t2.astimezone(zi).utcoffset()
            if o1 != o2:
                a, b = t, t2
                while (b - a) > dt.timedelta(seconds=1):
                    m = a + (b - a) / 2
                    if m.astimezone(zi).utcoffset() == o1:
                        a = m
                    else:
                        b = m
                tr.append([int((b.replace(microsecond=0) - E0).total_seconds()), int(o2.total_seconds())])
            t = t2
        out["zonas"][z] = tr
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print({z: len(v) for z, v in out["zonas"].items()})


if __name__ == "__main__":
    main(*sys.argv[1:4])
