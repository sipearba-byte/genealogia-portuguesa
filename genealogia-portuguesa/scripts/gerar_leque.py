#!/usr/bin/env python3
"""Árvore em leque, pronta a imprimir: a pessoa de partida no centro e uma coroa por geração.

Uso: gerar_leque.py arvore.json leque.html --raiz <id> [--geracoes 6] [--titulo "..."] [--incluir-vivos]

O pai fica à esquerda e a mãe à direita. A cor de cada casa diz quão segura é a ligação; as casas
vazias são os antepassados por descobrir. Quem pode estar vivo aparece só como «Pessoa viva».
"""
import argparse
import math
import sys

from gerar_arvore_html import ler, possivelmente_vivo
from gerar_livro import GRAUS, SEM_GRAU, anos_de_vida, e, nome

CORES = {"a": "#cfe6c8", "b": "#fbeeb5", "c": "#d6e4f5", "d": "#f6d3c4"}
NEUTRA, VAZIA, VIVA = "#efe6d6", "#ffffff", "#e4e4e4"
CENTRO = 90


def raios(n):
    """(raio de dentro, raio de fora) da coroa da geração n; a partir da 4.ª os nomes vão ao comprido."""
    perto = min(n - 1, 3)
    dentro = CENTRO + 100 * perto + 140 * max(0, n - 4)
    return dentro, dentro + (100 if n <= 3 else 140)


def casas(pessoas, raiz, maximo):
    """{(geração, posição): (id, letra do grau ou None)}; a posição 0 é o pai do pai do pai..."""
    ocupadas = {(0, 0): (raiz, None)}
    for n in range(maximo):
        for i in range(2 ** n):
            if (n, i) not in ocupadas:
                continue
            p = pessoas[ocupadas[(n, i)][0]]
            for lado, c in enumerate(("pai", "mae")):
                x = p.get(c)
                if x in pessoas and p.get(f"certeza_{c}") != "refut":
                    grau = GRAUS.get(p.get(f"certeza_{c}"), SEM_GRAU)
                    ocupadas[(n + 1, 2 * i + lado)] = (x, None if grau == SEM_GRAU else grau[1])
    return ocupadas


def encurtar(texto, largura, letra):
    cabem = max(3, int(largura / (letra * 0.55)))
    if len(texto) <= cabem:
        return texto
    partes = texto.split()
    if len(partes) > 2:
        texto = f"{partes[0]} {partes[-1]}"
    return texto if len(texto) <= cabem else texto[:cabem - 1].rstrip() + "…"


def ponto(raio, graus_):
    a = math.radians(graus_)
    return f"{raio * math.cos(a):.2f},{-raio * math.sin(a):.2f}"


def sector(n, i, cor):
    dentro, fora = raios(n)
    passo = 180 / 2 ** n
    de, ate = 180 - i * passo, 180 - (i + 1) * passo
    grande = 0  # nenhuma casa passa dos 90 graus
    return (f'<path d="M {ponto(fora, de)} A {fora},{fora} 0 {grande} 1 {ponto(fora, ate)} '
            f'L {ponto(dentro, ate)} A {dentro},{dentro} 0 {grande} 0 {ponto(dentro, de)} Z" fill="{cor}"/>')


def texto_da_casa(n, i, linhas):
    dentro, fora = raios(n)
    meio, passo = (dentro + fora) / 2, 180 / 2 ** n
    angulo = 180 - (i + 0.5) * passo
    arco = math.radians(passo) * meio
    if n <= 3:  # ao longo da coroa
        rodar, largura, altura = 90 - angulo, arco - 8, fora - dentro - 8
    else:  # ao comprido, de dentro para fora
        rodar, largura, altura = (-angulo if angulo <= 90 else 180 - angulo), fora - dentro - 8, arco - 2
    letra = max(6.0, min(13.0 if n <= 2 else 11.0 if n <= 4 else 9.0, altura * 0.8))
    if altura < 2.3 * letra:
        linhas = linhas[:1]
    x, y = ponto(meio, angulo).split(",")
    inicio = -(len(linhas) - 1) * letra * 0.6 + letra * 0.35
    corpo = "".join(
        f'<tspan x="0" y="{inicio + k * letra * 1.2:.1f}">{e(encurtar(t, largura, letra))}</tspan>'
        for k, t in enumerate(linhas))
    return f'<text transform="translate({x},{y}) rotate({rodar:.2f})" font-size="{letra:.1f}">{corpo}</text>'


def gerar(pessoas, raiz, titulo, maximo=6, so_falecidos=True):
    ocupadas = casas(pessoas, raiz, maximo)
    fundo = max(n for n, _ in ocupadas)
    maximo = min(maximo, max(fundo + 1, 2))  # uma coroa vazia mostra o passo seguinte
    vivos = {pid: so_falecidos and possivelmente_vivo(pessoas[pid], pessoas) for pid, _ in ocupadas.values()}
    formas, textos, usados = [], [], set()
    for n in range(1, maximo + 1):
        for i in range(2 ** n):
            if (n, i) not in ocupadas:
                formas.append(sector(n, i, VAZIA))
                continue
            pid, letra = ocupadas[(n, i)]
            p = pessoas[pid]
            if vivos[pid]:
                formas.append(sector(n, i, VIVA))
                textos.append(texto_da_casa(n, i, ["Pessoa viva"]))
                continue
            usados.add(letra)
            formas.append(sector(n, i, CORES.get(letra, NEUTRA)))
            textos.append(texto_da_casa(n, i, [nome(p), anos_de_vida(p)]))
    eu = pessoas[raiz]
    centro = "Pessoa viva" if vivos[raiz] else nome(eu)
    raio = raios(maximo)[1]
    legenda = []
    for rotulo, letra, _ in dict.fromkeys(GRAUS.values()):
        if letra in usados and not any(cor == CORES[letra] for cor, _ in legenda):
            legenda.append((CORES[letra], "Em dúvida ou hipótese" if letra == "d" else rotulo))
    if None in usados:
        legenda.append((NEUTRA, "Ligação sem grau"))
    legenda.append((VAZIA, "Por descobrir"))
    chaves = "".join(f'<span><i style="background:{cor}"></i>{e(r)}</span>' for cor, r in legenda)
    svg = (f'<svg viewBox="{-raio - 5} {-raio - 5} {2 * raio + 10} {raio + CENTRO + 10}" role="img" '
           f'aria-label="{e(titulo)}">{"".join(formas)}'
           f'<circle cx="0" cy="0" r="{CENTRO}" fill="{NEUTRA}"/>{"".join(textos)}'
           f'<text y="8" font-size="14" font-weight="bold">{e(encurtar(centro, 2 * CENTRO - 16, 14))}</text></svg>')
    contadas = sum(1 for n, i in ocupadas if 0 < n <= maximo)
    pagina = (f'<!doctype html><html lang="pt"><meta charset="utf-8">'
              f'<meta name="viewport" content="width=device-width"><title>{e(titulo)}</title><style>'
              "@page{size:A3 landscape;margin:10mm}body{margin:0;padding:12px;font-family:Georgia,serif;"
              "text-align:center;color:#2b2118;-webkit-print-color-adjust:exact;print-color-adjust:exact}"
              "h1{margin:0 0 8px;font-size:24px}svg{width:100%;max-height:82vh}path,circle{stroke:#7a6a55;"
              "stroke-width:1}text{text-anchor:middle;fill:#2b2118}p span{margin:0 10px;white-space:nowrap}"
              "p i{display:inline-block;width:12px;height:12px;border:1px solid #7a6a55;margin-right:4px}"
              f"</style><body><h1>{e(titulo)}</h1>{svg}<p>{chaves}</p>"
              f"<p>{contadas} de {2 ** (maximo + 1) - 2} lugares preenchidos em {maximo} gerações.</p></body></html>")
    return pagina, contadas, maximo


def main():
    ap = argparse.ArgumentParser(description="Gera a árvore em leque em HTML, pronta a imprimir em A3.")
    ap.add_argument("arvore")
    ap.add_argument("saida")
    ap.add_argument("--raiz", required=True)
    ap.add_argument("--geracoes", type=int, default=6, help="de 2 a 7 gerações acima da pessoa de partida")
    ap.add_argument("--titulo", default="A nossa família")
    ap.add_argument("--incluir-vivos", action="store_true")
    a = ap.parse_args()
    pessoas = ler(a.arvore)
    if a.raiz not in pessoas:
        sys.exit(f"Não há ninguém com o id {a.raiz}.")
    pagina, contadas, gens = gerar(pessoas, a.raiz, a.titulo, min(7, max(2, a.geracoes)), not a.incluir_vivos)
    with open(a.saida, "w", encoding="utf-8") as f:
        f.write(pagina)
    print(f"Leque escrito: {a.saida} ({contadas} lugares em {gens} gerações). "
          "Abre no navegador e imprime em A3, ao baixo.")


if __name__ == "__main__":
    main()
