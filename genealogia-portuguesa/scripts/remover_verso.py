#!/usr/bin/env python3
"""Atenua a tinta que passa do verso de uma folha, usando a imagem da própria página de trás.

Uso:
    python remover_verso.py frente.jpg verso.jpg saida.png [--recorte-frente x0,y0,x1,y1]
                                                           [--recorte-verso x0,y0,x1,y1]

"frente" é a página que queres ler; "verso" é a imagem das costas da MESMA folha (num livro,
normalmente a imagem seguinte para um fólio recto e a anterior para um fólio verso). Os recortes,
em frações de 0 a 1, servem para imagens com duas páginas (ex.: 0.5,0,1,1 é a metade direita) e
devem deixar as duas imagens a mostrar a mesma folha.

O verso é espelhado, alinhado por pequenos blocos e só se apaga onde a tinta da frente é bem mais
fraca do que a do verso. A saída é uma AJUDA de leitura: traços finos podem desaparecer. Ler sempre
ao lado do original e nunca dar um nome como certo só pela imagem limpa.

Requer numpy e Pillow (pip install numpy pillow).
"""
import argparse
import sys

try:
    import numpy as np
    from PIL import Image, ImageFilter
except ImportError:  # pragma: no cover
    sys.exit("Faltam bibliotecas: pip install numpy pillow")

BLOCO = 512
DESVIO_MAXIMO = 40   # pixéis de ajuste local em relação ao desvio global
QUALIDADE_MINIMA = 0.12


def tinta(cinza):
    """Devolve (quanto cada pixel é mais escuro que o papel, estimativa do papel)."""
    meio = cinza.resize((max(1, cinza.width // 2), max(1, cinza.height // 2)))
    papel = meio.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(8))
    papel = np.asarray(papel.resize(cinza.size), np.float32)
    return np.clip(papel - np.asarray(cinza, np.float32), 0, None), papel


def desvio(a, b):
    """Desvio (dy, dx) a aplicar a b para coincidir com a, e a qualidade (0 a 1)."""
    a = a - a.mean()
    b = b - b.mean()
    tam = (a.shape[0] * 2, a.shape[1] * 2)
    c = np.fft.irfft2(np.fft.rfft2(a, tam) * np.conj(np.fft.rfft2(b, tam)), tam)
    pico = np.unravel_index(np.argmax(c), c.shape)
    dy, dx = (int(p) if p < s else int(p) - 2 * s for p, s in zip(pico, a.shape))
    return dy, dx, float(c[pico] / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


def deslocar(a, dy, dx):
    """Desloca a matriz sem dar a volta nas margens."""
    saida = np.zeros_like(a)
    h, w = a.shape
    if abs(dy) >= h or abs(dx) >= w:
        return saida
    saida[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = \
        a[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)]
    return saida


def inicios(total, bloco):
    passo = max(1, bloco // 2)
    return sorted(set(list(range(0, total - bloco + 1, passo)) + [total - bloco]))


def limpar(frente, verso):
    """Recebe duas imagens PIL; devolve (imagem limpa em cinzentos, fração de blocos alinhados)."""
    frente = frente.convert("L")
    verso = verso.convert("L").transpose(Image.Transpose.FLIP_LEFT_RIGHT).resize(frente.size)
    a, papel = tinta(frente)
    b, _ = tinta(verso)
    a_fraca = np.where(a < 70, a, 0)        # o que passou do verso é fraco na frente
    b_forte = np.where(b > 50, b, 0)        # e forte no verso
    altura, largura = a.shape
    lado = min(BLOCO, altura, largura)

    # desvio global: o melhor bloco da zona central
    candidatos = [
        desvio(a_fraca[y:y + lado, x:x + lado], b_forte[y:y + lado, x:x + lado])
        for y in {min(altura // 3, altura - lado), min(altura // 2, altura - lado)}
        for x in {min(largura // 4, largura - lado), min(largura // 2, largura - lado)}
    ]
    gy, gx, _ = max(candidatos, key=lambda r: r[2])
    b = deslocar(b, gy, gx)
    b_forte = np.where(b > 50, b, 0)

    soma = np.zeros_like(a)
    pesos = np.zeros_like(a)
    janela = (np.outer(np.hanning(lado), np.hanning(lado)) + 1e-3).astype(np.float32)
    bons = total = 0
    for y in inicios(altura, lado):
        for x in inicios(largura, lado):
            dy, dx, q = desvio(a_fraca[y:y + lado, x:x + lado], b_forte[y:y + lado, x:x + lado])
            total += 1
            if q < QUALIDADE_MINIMA or max(abs(dy), abs(dx)) > DESVIO_MAXIMO:
                dy = dx = 0
            else:
                bons += 1
            soma[y:y + lado, x:x + lado] += deslocar(b[y:y + lado, x:x + lado], dy, dx) * janela
            pesos[y:y + lado, x:x + lado] += janela
    alinhado = soma / np.maximum(pesos, 1e-6)
    alinhado = Image.fromarray(np.clip(alinhado, 0, 255).astype(np.uint8))
    alinhado = np.asarray(alinhado.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1)), np.float32)

    apagar = (alinhado > 35) & (a < alinhado * 0.8)
    saida = np.where(apagar, papel, np.asarray(frente, np.float32))
    return Image.fromarray(saida.astype(np.uint8)), bons / total


def recortar(imagem, texto):
    if not texto:
        return imagem
    x0, y0, x1, y1 = (float(v) for v in texto.split(","))
    w, h = imagem.size
    return imagem.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))


def main(argv=None):
    p = argparse.ArgumentParser(description="Atenua a tinta que passa do verso.")
    p.add_argument("frente")
    p.add_argument("verso")
    p.add_argument("saida")
    p.add_argument("--recorte-frente")
    p.add_argument("--recorte-verso")
    o = p.parse_args(argv)
    limpa, alinhados = limpar(
        recortar(Image.open(o.frente), o.recorte_frente),
        recortar(Image.open(o.verso), o.recorte_verso),
    )
    limpa.save(o.saida)
    print(f"Gravado {o.saida}. Blocos alinhados com o verso: {alinhados:.0%}.")
    if alinhados < 0.3:
        print("AVISO: pouco alinhamento. Confirma que o verso é mesmo as costas desta folha.")


if __name__ == "__main__":
    main()
