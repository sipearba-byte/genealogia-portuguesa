#!/usr/bin/env python3
"""Calcula o parentesco entre duas pessoas da árvore, como nas dispensas de casamento.

Uso: python3 parentesco.py familia.json ID_A ID_B [--geracoes 8]

O grau canónico antigo conta as gerações de cada lado até ao tronco comum: primos direitos são 2.º grau.
Compara o resultado com o grau escrito na dispensa: se não bater, há uma ligação errada ou falta um caminho.
"""

import argparse

from gerar_arvore_html import ler

PROVADAS = {None, "", "orig", "indice", "prob"}


def _caminhos(pessoas, pid, limite):
    """{antepassado: [(caminho, há ligação por provar)]}; o caminho vai da pessoa até ao antepassado."""
    out = {}
    fila = [((pid,), False)]
    while fila:
        caminho, duvida = fila.pop()
        out.setdefault(caminho[-1], []).append((caminho, duvida))
        if len(caminho) > limite:
            continue
        p = pessoas[caminho[-1]]
        for campo in ("pai", "mae"):
            ref, cert = p.get(campo), p.get(f"certeza_{campo}")
            if ref in pessoas and cert != "refut" and ref not in caminho:
                fila.append((caminho + (ref,), duvida or cert not in PROVADAS))
    return out


def parentescos(pessoas, a, b, limite=8):
    """Uma entrada por par de caminhos que só se encontram no tronco. Marido e mulher contam como um tronco."""
    de_a, de_b = _caminhos(pessoas, a, limite), _caminhos(pessoas, b, limite)
    achados = {}
    for tronco in set(de_a) & set(de_b):
        for ca, da in de_a[tronco]:
            for cb, db in de_b[tronco]:
                if set(ca) & set(cb) != {tronco}:
                    continue
                chave = (ca[:-1], cb[:-1])
                x = achados.setdefault(chave, {"graus": (len(ca) - 1, len(cb) - 1), "tronco": [],
                                               "caminho_a": ca[:-1], "caminho_b": cb[:-1], "por_provar": True})
                x["tronco"].append(tronco)
                x["por_provar"] = x["por_provar"] and (da or db)
    for x in achados.values():
        x["tronco"] = tuple(sorted(x["tronco"]))
    return sorted(achados.values(), key=lambda x: (sum(x["graus"]), x["tronco"]))


def nome_grau(m, n):
    menor, maior = sorted((m, n))
    if not menor:
        return f"linha reta, {maior} gerações"
    return f"{menor}.º grau" if menor == maior else f"{menor}.º com {maior}.º grau"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ficheiro")
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--geracoes", type=int, default=8)
    args = ap.parse_args()
    pessoas = ler(args.ficheiro)
    for pid in (args.a, args.b):
        if pid not in pessoas:
            raise SystemExit(f"Não há ninguém com o id {pid}.")

    def nome(pid):
        return pessoas[pid].get("nome", pid)

    achados = parentescos(pessoas, args.a, args.b, args.geracoes)
    if not achados:
        print(f"Não encontrei tronco comum até {args.geracoes} gerações. Não quer dizer que não sejam parentes.")
        return
    for x in achados:
        aviso = " (passa por ligações por provar)" if x["por_provar"] else ""
        print(f"{nome_grau(*x['graus'])}: tronco {' e '.join(nome(t) for t in x['tronco'])}{aviso}")
        for rotulo, caminho in ((args.a, x["caminho_a"]), (args.b, x["caminho_b"])):
            if caminho:
                print(f"   {' → '.join(nome(i) for i in caminho)}")
    if len(achados) > 1:
        print(f"{len(achados)} caminhos: são parentes por mais de um lado.")


if __name__ == "__main__":
    main()
