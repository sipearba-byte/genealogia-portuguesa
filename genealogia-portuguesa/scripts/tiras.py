#!/usr/bin/env python3
"""Junta o mesmo recorte de várias imagens numa folha, para folhear um livro sem índice mais depressa.

Uso: python3 tiras.py folha.jpg imagem1.jpg imagem2.jpg … [--caixa 0,0,0.25,1] [--por-folha 4]

A caixa é em frações da imagem (esquerda, cima, direita, baixo); por exemplo, só a margem com os nomes.
Com muitas imagens por folha o texto fica pequeno demais para ler. Confirma sempre o achado na imagem inteira.
Precisa de Pillow. Usa só imagens que já tens e que o arquivo te deixa descarregar.
"""

import argparse
import os

from PIL import Image, ImageDraw


def folhas(imagens, saida, caixa=(0, 0, 0.25, 1), por_folha=4):
    base, ext = os.path.splitext(saida)
    saidas = []
    for i in range(0, len(imagens), por_folha):
        tiras = []
        for nome in imagens[i:i + por_folha]:
            with Image.open(nome) as im:
                w, h = im.size
                recorte = im.convert("RGB").crop((round(caixa[0] * w), round(caixa[1] * h),
                                                  round(caixa[2] * w), round(caixa[3] * h)))
            tiras.append((os.path.basename(nome), recorte))
        largura = max(t.width for _, t in tiras)
        folha = Image.new("RGB", (largura * len(tiras), max(t.height for _, t in tiras) + 20), "white")
        desenho = ImageDraw.Draw(folha)
        for n, (nome, t) in enumerate(tiras):
            folha.paste(t, (n * largura, 20))
            desenho.text((n * largura + 4, 4), nome, fill="black")
            desenho.line([(n * largura, 0), (n * largura, folha.height)], fill="red")
        destino = saida if len(imagens) <= por_folha else f"{base}-{len(saidas) + 1}{ext}"
        folha.save(destino)
        saidas.append(destino)
    return saidas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("saida")
    ap.add_argument("imagens", nargs="+")
    ap.add_argument("--caixa", default="0,0,0.25,1")
    ap.add_argument("--por-folha", type=int, default=4)
    a = ap.parse_args()
    caixa = tuple(float(x) for x in a.caixa.split(","))
    if len(caixa) != 4 or not (0 <= caixa[0] < caixa[2] <= 1 and 0 <= caixa[1] < caixa[3] <= 1) or a.por_folha < 1:
        ap.error("A caixa são quatro frações entre 0 e 1: esquerda,cima,direita,baixo.")
    if os.path.abspath(a.saida) in {os.path.abspath(i) for i in a.imagens}:
        ap.error("A folha não pode ter o nome de uma das imagens.")
    for s in folhas(a.imagens, a.saida, caixa, a.por_folha):
        print(f"Folha escrita: {s}")


if __name__ == "__main__":
    main()
