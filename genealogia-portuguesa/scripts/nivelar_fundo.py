#!/usr/bin/env python3
"""Nivela o fundo de uma página manuscrita e reforça tinta desbotada.

Uso:
    python nivelar_fundo.py pagina.jpg saida.png

Usa o canal azul (onde a tinta castanha se vê melhor), retira o tom do papel e estica o
contraste. É uma AJUDA de leitura para tinta esbatida e papel manchado. Numa página já legível
quase não muda o resultado. Ler sempre ao lado do original.

Requer numpy e Pillow (pip install numpy pillow).
"""
import argparse
import sys

try:
    import numpy as np
    from PIL import Image, ImageFilter
except ImportError:  # pragma: no cover
    sys.exit("Faltam bibliotecas: pip install numpy pillow")


def nivelar(imagem):
    """Recebe uma imagem PIL; devolve-a em cinzentos, com o papel branco e a tinta reforçada."""
    azul = imagem.convert("RGB").split()[2]
    meio = azul.resize((max(1, azul.width // 2), max(1, azul.height // 2)))
    papel = meio.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(10))
    papel = np.asarray(papel.resize(azul.size), np.float32)
    tinta = np.clip(papel - np.asarray(azul, np.float32), 0, None)
    tinta *= 200 / max(1.0, float(np.percentile(tinta, 99)))
    return Image.fromarray(np.clip(255 - tinta, 0, 255).astype(np.uint8))


def main(argv=None):
    p = argparse.ArgumentParser(description="Nivela o fundo e reforça tinta desbotada.")
    p.add_argument("pagina")
    p.add_argument("saida")
    o = p.parse_args(argv)
    nivelar(Image.open(o.pagina)).save(o.saida)
    print(f"Gravado {o.saida}.")


if __name__ == "__main__":
    main()
