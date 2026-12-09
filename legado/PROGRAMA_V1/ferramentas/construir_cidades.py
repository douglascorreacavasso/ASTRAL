# -*- coding: utf-8 -*-
"""ASTRAL · monta o arquivo LOCAL de cidades (astral/municipios_br.json) a partir da planilha pública
kelvins/municipios-brasileiros (5.570 municípios do IBGE com latitude e longitude). Roda UMA vez; o programa só lê o JSON.
A zona de fuso (tzdb) vem da UF, como na própria tzdb: ver comentários do arquivo 'southamerica' da IANA.
Uso: python construir_cidades.py municipios.csv municipios_br.json"""
import csv, json, sys

UF = {11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA", 16: "AP", 17: "TO", 21: "MA", 22: "PI", 23: "CE", 24: "RN", 25: "PB", 26: "PE",
      27: "AL", 28: "SE", 29: "BA", 31: "MG", 32: "ES", 33: "RJ", 35: "SP", 41: "PR", 42: "SC", 43: "RS", 50: "MS", 51: "MT", 52: "GO", 53: "DF"}
ZONA_UF = {"RO": "Porto_Velho", "AC": "Rio_Branco", "AM": "Manaus", "RR": "Boa_Vista", "PA": "Belem", "AP": "Belem", "TO": "Araguaina",
           "MA": "Fortaleza", "PI": "Fortaleza", "CE": "Fortaleza", "RN": "Fortaleza", "PB": "Fortaleza", "PE": "Recife", "AL": "Maceio",
           "SE": "Maceio", "BA": "Bahia", "MS": "Campo_Grande", "MT": "Cuiaba"}


def main(ent, sai):
    out = []
    with open(ent, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            uf = UF[int(r["codigo_uf"])]
            zona = ZONA_UF.get(uf, "Sao_Paulo")
            if uf == "AM" and r["fuso_horario"] == "America/Rio_Branco":
                zona = "Eirunepe"            # oeste do Amazonas (UTC−5)
            if r["fuso_horario"] == "America/Noronha":
                zona = "Noronha"
            out.append([r["nome"], uf, round(float(r["latitude"]), 4), round(float(r["longitude"]), 4), "America/" + zona, int(r["capital"])])
    out.sort(key=lambda x: (x[0], x[1]))
    with open(sai, "w", encoding="utf-8") as f:
        json.dump({"fonte": "IBGE via github.com/kelvins/municipios-brasileiros (baixado em 19/11/2026); zona pela UF (tzdb)",
                   "colunas": ["nome", "uf", "lat", "lon", "zona", "capital"], "cidades": out}, f, ensure_ascii=False, separators=(",", ":"))
    print(len(out), "municípios")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
