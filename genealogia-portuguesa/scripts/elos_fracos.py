#!/usr/bin/env python3
"""Pesa os elos fracos de uma árvore: quantos antepassados dependem de cada um.

Uso: python elos_fracos.py arvore.json --raiz ID [--max N] [--incluir-sem-grau]

Para cada ligação filho → pai/mãe com grau fraco (indice, hip, duv), conta
quantos antepassados da raiz deixariam de estar ligados se essa ligação caísse.
Quem continua ligado por outro caminho (colapso de árvore) não conta.
Ligações 'refut' não entram na árvore. Prova primeiro os elos do topo da lista.

Formato: o mesmo de auditoria_arvore.py (lista de pessoas ou {"pessoas": [...]}).
Só usa a biblioteca padrão.
"""
import json
import sys

from gerar_arvore_html import indexar

FRACOS = {"indice", "hip", "duv"}
CAMPOS = ("pai", "mae")


def carregar(caminho):
    with open(caminho, encoding="utf-8") as f:
        dados = json.load(f)
    if isinstance(dados, dict):
        if "pessoas" not in dados:
            raise SystemExit('O ficheiro tem de ser uma lista de pessoas ou {"pessoas": [...]}; cada pessoa com "id".')
        dados = dados["pessoas"]
    return indexar(dados)


def _ligacoes(pessoas, pid):
    p = pessoas.get(pid, {})
    for campo in CAMPOS:
        ref = p.get(campo)
        if ref in pessoas and p.get(f"certeza_{campo}") != "refut":
            yield campo, ref


def _acima(pessoas, raiz, cortar=None):
    """Conjunto de antepassados de `raiz`, ignorando a ligação `cortar` = (filho, campo)."""
    vistos, pilha = set(), [raiz]
    while pilha:
        atual = pilha.pop()
        for campo, ref in _ligacoes(pessoas, atual):
            if (atual, campo) == cortar or ref in vistos:
                continue
            vistos.add(ref)
            pilha.append(ref)
    return vistos


def total_antepassados(pessoas, raiz):
    return len(_acima(pessoas, raiz))


def pesar(pessoas, raiz, fracos=FRACOS):
    """Lista de elos fracos acima de `raiz`, do mais pesado para o mais leve."""
    todos = _acima(pessoas, raiz)
    resultado = []
    for filho in sorted(todos | {raiz}):
        for campo, ref in _ligacoes(pessoas, filho):
            cert = pessoas[filho].get(f"certeza_{campo}")
            if cert not in fracos:
                continue
            perdidos = todos - _acima(pessoas, raiz, cortar=(filho, campo))
            resultado.append({"filho": filho, "campo": campo, "ref": ref,
                              "certeza": cert, "dependem": len(perdidos),
                              "perdidos": perdidos})
    resultado.sort(key=lambda x: (-x["dependem"], x["filho"], x["campo"]))
    return resultado


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    opts = {a for a in argv if a.startswith("--")}
    raiz = maximo = None
    if "--raiz" in argv:
        i = argv.index("--raiz")
        raiz = argv[i + 1] if i + 1 < len(argv) else None
        args = [a for a in args if a != raiz]
    if "--max" in argv:
        i = argv.index("--max")
        maximo = int(argv[i + 1])
        args = [a for a in args if a != argv[i + 1]]
    if len(args) != 1 or not raiz:
        print(__doc__)
        return 1
    pessoas = carregar(args[0])
    if raiz not in pessoas:
        print(f"A raiz '{raiz}' não existe no ficheiro.", file=sys.stderr)
        return 2
    fracos = FRACOS | ({None} if "--incluir-sem-grau" in opts else set())
    total = total_antepassados(pessoas, raiz)
    elos = pesar(pessoas, raiz, fracos)
    nome = pessoas[raiz].get("nome", "")
    print(f"Antepassados de {raiz} ({nome}): {total}")
    print(f"Elos fracos ({', '.join(sorted(str(f) for f in fracos))}): {len(elos)}")
    if total:
        afetados = len(set().union(set(), *(e["perdidos"] for e in elos)))
        print(f"Antepassados que dependem de pelo menos um elo fraco: {afetados} "
              f"({round(100 * afetados / total)}%)\n")
    for e in elos[:maximo] if maximo else elos:
        quem = pessoas[e["filho"]].get("nome", "")
        lado = "pai" if e["campo"] == "pai" else "mãe"
        print(f"  {e['dependem']:5d} {'depende' if e['dependem'] == 1 else 'dependem'} de: {e['filho']} ({quem}) → {lado} {e['ref']}"
              f" [{e['certeza'] or 'sem grau'}]")
    if not elos:
        print("Nenhum elo fraco acima desta pessoa.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
