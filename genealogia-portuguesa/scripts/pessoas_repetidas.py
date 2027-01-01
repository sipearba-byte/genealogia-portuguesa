#!/usr/bin/env python3
"""Mostra quem aparece em mais de um assento lido (padrinhos, testemunhas, pais).

Uso: python3 pessoas_repetidas.py pasta_ou_ficheiros_de_assentos…

Lê ficheiros no formato de templates/assento.json. São pistas para distinguir homónimos e achar parentes:
o mesmo nome não prova que é a mesma pessoa.
"""

import json
import os
import re
import sys
import unicodedata

VARIANTES = {"joze": "jose", "souza": "sousa", "anna": "ana", "luiz": "luis", "roza": "rosa",
             "izabel": "isabel", "thereza": "teresa", "theresa": "teresa", "antonia": "antonia",
             "manoel": "manuel", "mathias": "matias", "thome": "tome", "ignacio": "inacio"}


def chave(nome):
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return " ".join(VARIANTES.get(p, p) for p in re.findall(r"[a-z]+", s) if p not in ("de", "da", "do", "dos", "das", "e"))


def repetidos(assentos):
    vistos = {}
    for n, a in enumerate(assentos):
        for p in a.get("pessoas") or []:
            nome = p.get("nome_expandido") or p.get("nome_como_escrito") or ""
            if len(chave(nome).split()) < 2:  # só o nome próprio não distingue ninguém
                continue
            vistos.setdefault(chave(nome), []).append({
                "assento": n, "nome": nome, "papel": p.get("papel", "?"), "tipo": a.get("tipo", "?"),
                "data": (a.get("data_evento") or {}).get("valor", ""),
                "freguesia": (a.get("fonte") or {}).get("freguesia", "")})
    out = [{"nome": v[0]["nome"], "vezes": sorted(v, key=lambda x: x["data"])}
           for v in vistos.values() if len({x["assento"] for x in v}) > 1]
    return sorted(out, key=lambda x: -len(x["vezes"]))


def ler_assentos(caminhos):
    for c in caminhos:
        if os.path.isdir(c):
            yield from ler_assentos(sorted(os.path.join(c, f) for f in os.listdir(c) if f.endswith(".json")))
            continue
        with open(c, encoding="utf-8-sig") as f:
            d = json.load(f)
        yield from (d if isinstance(d, list) else [d])


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    achados = repetidos(list(ler_assentos(sys.argv[1:])))
    for x in achados:
        print(f"{x['nome']} ({len(x['vezes'])} vezes)")
        for v in x["vezes"]:
            print(f"   {v['data'] or 'sem data'} {v['freguesia']}: {v['papel']} num {v['tipo']}")
    if not achados:
        print("Ninguém se repete nestes assentos.")
    else:
        print("São pistas: confirma com idade, lugar ou ofício antes de dizer que é a mesma pessoa.")


if __name__ == "__main__":
    main()
