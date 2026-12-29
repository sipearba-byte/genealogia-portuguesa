#!/usr/bin/env python3
"""Sorteia ligações firmes para uma segunda leitura cega.

Uso:
  python amostra_cega.py arvore.json [--n 10] [--semente 1] [--saida pasta]

Escreve dois ficheiros na pasta: `pedido.json` (o que se entrega a quem vai reler: a fonte e a
pessoa do assento, sem os pais que a árvore espera) e `chave.json` (a resposta esperada, que o
leitor NÃO vê). Depois compara-se linha a linha. Só entram ligações `orig`, `prov` ou `prob` com
um facto visto em imagem; as que não têm nenhum são listadas à parte. Os vivos ficam de fora.
"""
import argparse
import json
import os
import random

from gerar_arvore_html import possivelmente_vivo

FIRMES = {"orig", "prov", "prob"}


def amostrar(pessoas, n, semente=None):
    """Devolve (pedido, chave, elos firmes sem assento visto)."""
    candidatos, sem = [], []
    for pid, p in pessoas.items():
        if possivelmente_vivo(p, pessoas):
            continue
        for campo in ("pai", "mae"):
            ref = p.get(campo)
            if ref not in pessoas or p.get(f"certeza_{campo}") not in FIRMES:
                continue
            if possivelmente_vivo(pessoas[ref], pessoas):
                continue
            vistos = [f for f in p.get("factos", []) if f.get("nivel") == "imagem" and f.get("fonte")]
            if vistos:
                candidatos.append((pid, campo, vistos))
            else:
                sem.append((pid, campo))
    sorteio = random.Random(semente)
    pedido, chave = [], []
    for i, (pid, campo, vistos) in enumerate(sorteio.sample(candidatos, min(n, len(candidatos))), 1):
        f = sorteio.choice(vistos)
        p = pessoas[pid]
        pedido.append({"n": i, "fonte": f["fonte"], "assento": f.get("tipo", ""), "data": f.get("data", ""),
                       "pessoa": p.get("nome", ""),
                       "ler": f"o nome {'do pai' if campo == 'pai' else 'da mãe'}, como está escrito no assento"})
        chave.append({"n": i, "id": pid, "campo": campo, "esperado": pessoas[p[campo]].get("nome", "")})
    return pedido, chave, sem


def main():
    ap = argparse.ArgumentParser(description="Sorteia ligações firmes para uma segunda leitura cega.")
    ap.add_argument("json")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--semente", type=int)
    ap.add_argument("--saida", default="amostra")
    a = ap.parse_args()
    with open(a.json, encoding="utf-8") as fh:
        dados = json.load(fh)
    if isinstance(dados, dict):
        if "pessoas" not in dados:
            raise SystemExit('O ficheiro tem de ser uma lista de pessoas ou {"pessoas": [...]}; cada pessoa com "id".')
        dados = dados["pessoas"]
    pedido, chave, sem = amostrar({p["id"]: p for p in dados}, a.n, a.semente)
    os.makedirs(a.saida, exist_ok=True)
    for nome, conteudo in (("pedido.json", pedido), ("chave.json", chave)):
        with open(os.path.join(a.saida, nome), "w", encoding="utf-8") as fh:
            json.dump(conteudo, fh, ensure_ascii=False, indent=2)
    print(f"{len(pedido)} ligações sorteadas em {a.saida}/. Entrega só o pedido.json a quem vai reler.")
    print("Quem relê não pode ter visto a árvore nem a chave: usa um leitor que não tenha trabalhado nela.")
    if sem:
        print(f"Atenção: {len(sem)} ligações firmes sem nenhum assento visto em imagem:")
        for pid, campo in sem[:10]:
            print(f"  {pid} ({campo})")
        if len(sem) > 10:
            print(f"  … mais {len(sem) - 10}, todas em {a.saida}/sem-imagem.json")
        with open(os.path.join(a.saida, "sem-imagem.json"), "w", encoding="utf-8") as fh:
            json.dump([{"pessoa": p, "campo": c} for p, c in sem], fh, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
