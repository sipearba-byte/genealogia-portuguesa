#!/usr/bin/env python3
"""Destaques de uma árvore para contar à pessoa: progresso por geração e factos curiosos.

Uso: python3 destaques_familia.py arvore.json --raiz <id> [--anterior arvore-de-antes.json]

Só conta antepassados da raiz e deixa de fora quem pode estar vivo. Cada destaque sai dos
dados do ficheiro: quem não é firme vem marcado, e nada aqui é prova.
"""
import argparse
import re
from collections import Counter

from auditoria_arvore import ano, antepassados, carregar
from gerar_arvore_html import GRUPOS, contar_por_grau, graus_por_pessoa, possivelmente_vivo, texto_por_grau

POSSES = re.compile(r"testament|invent[aá]ri|partilh|escritura|\bdote\b|morgad|institui\w* de capela", re.I)


def geracoes(pessoas, raiz):
    """Geração mais próxima em que cada antepassado aparece, e lugares preenchidos por geração."""
    geracao, lugares, nivel, g = {}, Counter(), [raiz], 0
    while nivel and g < 40:
        g += 1
        seguinte = []
        for pid in nivel:
            for campo in ("pai", "mae"):
                ref = pessoas[pid].get(campo)
                if ref in pessoas and pessoas[pid].get(f"certeza_{campo}") != "refut":
                    geracao.setdefault(ref, g)
                    lugares[g] += 1
                    seguinte.append(ref)
        nivel = seguinte
    return geracao, lugares


def destaques(pessoas, raiz):
    graus = graus_por_pessoa(pessoas, raiz)
    mortos = [i for i in graus if not possivelmente_vivo(pessoas[i], pessoas)]

    def nome(pid):
        marca = "" if graus[pid] == 0 else f" [{GRUPOS[graus[pid]]}]"
        return f"{pessoas[pid].get('nome', pid)}{marca}"

    def ano_de(pid, campo):
        return ano(pessoas[pid].get(campo))[0]

    saida = []
    datados = [i for i in mortos if ano_de(i, "nascimento")]
    registos = []  # o registo mais antigo pode ser um casamento ou um óbito, sem data de nascimento
    for i in mortos:
        for tipo, a in ([("nascimento", ano_de(i, "nascimento")), ("óbito", ano_de(i, "obito"))] +
                        [("casamento", ano(c)[0]) for c in pessoas[i].get("casamento") or []]):
            if a:
                registos.append((a, tipo, i))
    if registos:
        a, tipo, i = min(registos, key=lambda r: r[0])
        saida.append(f"A data mais antiga da árvore: {tipo} de {nome(i)}, em {a}.")

    conjunto = set(mortos)  # procurar numa lista torna-se lento em árvores muito grandes
    filhos = Counter()
    for q in pessoas.values():
        casal = (q.get("pai"), q.get("mae"))
        if casal[0] in conjunto and casal[1] in conjunto and not possivelmente_vivo(q, pessoas):
            filhos[casal] += 1
    if filhos and filhos.most_common(1)[0][1] >= 3:
        (p, m), n = filhos.most_common(1)[0]
        saida.append(f"O casal com mais filhos registados na árvore: {nome(p)} e {nome(m)}, {n} filhos.")

    def certo(pid, campo):  # «depois de 2001» ou «c. 1900» não dão uma idade
        a, aproximado = ano(pessoas[pid].get(campo))
        return None if aproximado else a

    idades, vidas = {}, {}
    for i in datados:
        n = ano_de(i, "nascimento")
        casamentos = [a for a in (ano(c)[0] for c in pessoas[i].get("casamento") or []) if a]
        if casamentos and 12 <= min(casamentos) - n <= 80:
            idades[i] = min(casamentos) - n
        o = certo(i, "obito")
        if o and certo(i, "nascimento") and 0 <= o - n <= 110:
            vidas[i] = o - n
    if idades:
        a, b = min(idades, key=idades.get), max(idades, key=idades.get)
        saida.append(f"Casou mais cedo: {nome(a)}, com cerca de {idades[a]} anos.")
        if b != a:
            saida.append(f"Casou mais tarde pela primeira vez: {nome(b)}, com cerca de {idades[b]} anos.")
    if vidas:
        i = max(vidas, key=vidas.get)
        saida.append(f"Viveu mais tempo: {nome(i)}, cerca de {vidas[i]} anos.")

    repetidos = [i for i in mortos if len(pessoas[i].get("casamento") or []) > 1]
    if repetidos:
        saida.append(f"{len(repetidos)} casaram mais do que uma vez, por exemplo {nome(repetidos[0])}.")

    vezes = antepassados(pessoas, raiz)
    cruzados = [i for i in mortos if vezes.get(i, 0) > 1]
    if cruzados:
        i = max(cruzados, key=vezes.get)
        saida.append(f"Parentes casaram entre si: {nome(i)} aparece {vezes[i]} vezes na árvore.")

    posses = [i for i in mortos
              if POSSES.search(" ".join([str(pessoas[i].get("notas", ""))] +
                                        [str(f.get("texto", "")) for f in pessoas[i].get("factos") or []]))]
    if posses:
        saida.append(f"Há papéis sobre bens (testamento, inventário, dote ou escritura) para ler ou contar de "
                     f"{len(posses)}, por exemplo {nome(posses[0])}.")

    for rotulo, chave in (("Ofícios", "oficio"), ("Terras de nascimento", "local")):
        contagem = Counter()
        for i in mortos:
            v = pessoas[i].get("oficio") if chave == "oficio" else (pessoas[i].get("nascimento") or {}).get("local") \
                if isinstance(pessoas[i].get("nascimento"), dict) else None
            if v:
                contagem[v] += 1
        if contagem and contagem.most_common(1)[0][1] > 1:
            saida.append(f"{rotulo} mais frequentes: " + ", ".join(f"{k} ({n})" for k, n in contagem.most_common(5) if n > 1) + ".")

    com_historia = sum(1 for i in mortos if pessoas[i].get("curiosidades"))
    return saida, com_historia, len(mortos)


def main():
    ap = argparse.ArgumentParser(description="Progresso e destaques de uma árvore.")
    ap.add_argument("json")
    ap.add_argument("--raiz", required=True)
    ap.add_argument("--anterior", help="cópia da árvore de antes, para dizer o que cresceu")
    a = ap.parse_args()
    pessoas = carregar(a.json)
    if a.raiz not in pessoas:
        raise SystemExit(f"A raiz '{a.raiz}' não existe no ficheiro.")

    contas = contar_por_grau(pessoas, a.raiz)
    print(f"Antepassados: {sum(contas.values())} ({texto_por_grau(contas)})")
    if a.anterior:
        antes_pessoas = carregar(a.anterior)
        if a.raiz not in antes_pessoas:
            raise SystemExit(f"A raiz '{a.raiz}' não existe no ficheiro anterior.")
        antes = contar_por_grau(antes_pessoas, a.raiz)
        print("Desde a última vez: " + ", ".join(
            f"{contas[g] - antes[g]:+d} {g}" for g in GRUPOS if contas[g] != antes[g]) if contas != antes
            else "Desde a última vez: a contagem não mudou.")

    geracao, lugares = geracoes(pessoas, a.raiz)
    print("\nLugares preenchidos por geração:")
    for g in sorted(lugares):
        if g <= 8:
            print(f"  {g}.ª: {lugares[g]} de {2 ** g}")
    if geracao:
        print(f"  Geração mais distante: {max(geracao.values())}.ª")

    lista, com_historia, total = destaques(pessoas, a.raiz)
    print("\nPara contar:")
    for linha in lista:
        print(f"- {linha}")
    print(f"\nCom história: {com_historia} de {total} antepassados já falecidos.")


if __name__ == "__main__":
    main()
