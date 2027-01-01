#!/usr/bin/env python3
"""Corta uma página manuscrita em pedaços que a IA lê sem os reduzir.

Uso: python3 cortar_pagina.py pagina.jpg saida.jpg [--limite 2576|1568] [--sobreposicao 0.1]

Os modelos de IA reduzem as imagens grandes antes de as ver, e a letra fica mais pequena.
Cada pedaço sai no tamanho original, dentro do limite do modelo, com uma faixa repetida
entre pedaços vizinhos para nenhuma linha se perder no corte.
--limite 2576 serve os modelos Claude recentes; 1568, os antigos.
Precisa de Pillow. Confirma sempre o que leres na imagem inteira.
"""

import argparse
import math
import os

from PIL import Image

PECAS = {2576: 4784, 1568: 1568}  # lado maior em píxeis -> orçamento de quadrados de 28 px


def cabe(largura, altura, limite):
    return (max(largura, altura) <= limite
            and math.ceil(largura / 28) * math.ceil(altura / 28) <= PECAS[limite])


def posicoes(total, peca, sobreposicao):
    if peca >= total:
        return [0]
    passo = max(1, round(peca * (1 - sobreposicao)))
    n = math.ceil((total - peca) / passo) + 1
    return [round(i * (total - peca) / (n - 1)) for i in range(n)]


def caixas(largura, altura, limite=2576, sobreposicao=0.1):
    if cabe(largura, altura, limite):
        return [(0, 0, largura, altura)]
    colunas = 1
    while True:
        pl = largura if colunas == 1 else math.ceil(largura / (colunas - (colunas - 1) * sobreposicao))
        pa = min(limite, PECAS[limite] // math.ceil(pl / 28) * 28)
        # ponytail: tiras mais baixas que um quarto da largura cortam poucas linhas; parte em colunas
        if pl <= limite and pa >= min(altura, pl // 4):
            break
        colunas += 1
    pa = min(pa, altura)
    return [(x, y, x + pl, y + pa)
            for x in posicoes(largura, pl, sobreposicao)
            for y in posicoes(altura, pa, sobreposicao)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pagina")
    ap.add_argument("saida")
    ap.add_argument("--limite", type=int, choices=sorted(PECAS), default=2576)
    ap.add_argument("--sobreposicao", type=float, default=0.1)
    a = ap.parse_args()
    if not 0 <= a.sobreposicao < 0.5:
        ap.error("A sobreposição fica entre 0 e 0,5.")
    base, ext = os.path.splitext(a.saida)
    with Image.open(a.pagina) as im:
        im = im.convert("RGB")
        for n, caixa in enumerate(caixas(*im.size, a.limite, a.sobreposicao), 1):
            destino = f"{base}-{n}{ext}"
            if os.path.abspath(destino) == os.path.abspath(a.pagina):
                ap.error("A saída não pode ter o nome da página.")
            im.crop(caixa).save(destino, quality=95)
            print(f"Escrito: {destino}")


if __name__ == "__main__":
    main()
