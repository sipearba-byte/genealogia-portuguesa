#!/usr/bin/env python3
"""Compara duas árvores (a tua e a de um primo, ou uma versão nova): o que há de novo e o que não bate.

Uso: comparar_arvores.py minha.json outra.json

Não muda nenhum ficheiro. Junta as pessoas pelo nome (aceitando grafias antigas) e pelo ano de
nascimento com 2 anos de folga; é uma sugestão, confirma sempre pelos pais. Quem pode estar vivo
não aparece. Para ficheiros GEDCOM, converte primeiro com gedcom_para_json.py.
"""
import argparse
import re

from gerar_arvore_html import ler, possivelmente_vivo
from grafias import chave

CAMPOS = (("nascimento", "data"), ("nascimento", "local"), ("obito", "data"), ("obito", "local"))


def _ano(p):
    m = re.search(r"\d{4}", str((p.get("nascimento") or {}).get("data", "")))
    return int(m.group()) if m else None


def _frase(p, pessoas):
    pais = [pessoas[p[c]].get("nome", "?") for c in ("pai", "mae") if p.get(c) in pessoas]
    return f"{p.get('nome', '?')} ({_ano(p) or 'sem data'})" + (f", de {' e '.join(pais)}" if pais else "")


def comparar(a, b):
    """(pares, só em b, só em a), sem ninguém que possa estar vivo."""
    mortos = lambda d: {i: p for i, p in d.items() if not possivelmente_vivo(p, d)}
    va, vb = mortos(a), mortos(b)
    por_nome = {}
    for i, p in va.items():
        por_nome.setdefault(chave(p.get("nome", "")), []).append(i)
    pares, novos, usados = [], [], set()
    for i, p in vb.items():
        ano = _ano(p)
        cands = [j for j in por_nome.get(chave(p.get("nome", "")), []) if j not in usados
                 and ano and _ano(va[j]) and abs(ano - _ano(va[j])) <= 2]
        if cands:
            j = min(cands, key=lambda j: abs(ano - _ano(va[j])))
            usados.add(j)
            pares.append((va[j], p))
        else:
            novos.append(p)
    return pares, novos, [p for i, p in va.items() if i not in usados]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("minha")
    ap.add_argument("outra")
    args = ap.parse_args()
    a, b = ler(args.minha), ler(args.outra)
    pares, novos, faltam = comparar(a, b)
    print(f"{len(pares)} {'pessoa' if len(pares) == 1 else 'pessoas'} em comum, "
          f"{len(novos)} só na outra, {len(faltam)} só na tua. Quem pode estar vivo fica de fora.")
    print("\nDiferenças nas pessoas em comum:")
    for p, q in pares:
        dif = []
        for grupo, campo in CAMPOS:
            x, y = (p.get(grupo) or {}).get(campo), (q.get(grupo) or {}).get(campo)
            if y and str(x or "") != str(y):
                dif.append(f"{grupo}.{campo}: tua «{x or 'vazio'}», outra «{y}»")
        for c, nome in (("pai", "pai"), ("mae", "mãe")):
            x, y = a.get(p.get(c), {}).get("nome"), b.get(q.get(c), {}).get("nome")
            if y and chave(x or "") != chave(y):
                dif.append(f"{nome}: tua «{x or 'vazio'}», outra «{y}»")
        if dif:
            print(f"- {_frase(p, a)}: " + "; ".join(dif))
    print("\nSó na outra árvore (pistas a confirmar, não factos):")
    for q in novos:
        print(f"- {_frase(q, b)}")


if __name__ == "__main__":
    main()
