#!/usr/bin/env python3
"""Realça a escrita nítida e apaga manchas desfocadas, como a tinta que passa do verso.

A tinta que atravessa o papel espalha-se e fica desfocada; a da própria face tem bordos
mais definidos. O filtro guarda só o pormenor fino. Não precisa da imagem das costas.
É uma ajuda de leitura: confirma sempre no original, e não a dês ao leitor automático.

Uso: python realcar_nitidez.py entrada.jpg saida.png [--raio 2.0] [--ganho 4.0] [--escala 3]
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter


def realcar(imagem, raio=2.0, ganho=4.0, escala=3):
    """Devolve uma imagem em cinzentos, `escala` vezes maior, com o pormenor fino realçado."""
    g = imagem.convert("L")
    g = g.resize((g.width * escala, g.height * escala), Image.BICUBIC)
    a = np.asarray(g, np.float32)
    pequeno = g.resize((max(1, g.width // 12), max(1, g.height // 12)), Image.BOX)
    papel = pequeno.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    papel = np.asarray(papel.resize(g.size, Image.BILINEAR), np.float32)
    densidade = np.clip(-np.log(np.clip((a + 1) / (papel + 1), 0.02, 1)), 0, None)
    em_bytes = Image.fromarray(np.clip(densidade * 100, 0, 255).astype(np.uint8))
    fundo = np.asarray(em_bytes.filter(ImageFilter.GaussianBlur(raio * escala)), np.float32) / 100
    fino = np.clip(densidade - fundo, 0, None)
    return Image.fromarray(np.clip(235 * np.exp(-fino * ganho), 0, 255).astype(np.uint8))


def main(argv=None):
    p = argparse.ArgumentParser(description="Realça traços nítidos sobre tinta desfocada.")
    p.add_argument("entrada")
    p.add_argument("saida")
    p.add_argument("--raio", type=float, default=2.0)
    p.add_argument("--ganho", type=float, default=4.0)
    p.add_argument("--escala", type=int, default=3)
    o = p.parse_args(argv)
    realcar(Image.open(o.entrada), o.raio, o.ganho, o.escala).save(o.saida)
    print(f"Gravado {o.saida}.")


if __name__ == "__main__":
    main()
