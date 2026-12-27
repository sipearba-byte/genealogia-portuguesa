#!/usr/bin/env python3
"""Atenua a tinta que passa do verso de uma folha, usando a imagem da própria página de trás.

Uso:
    python remover_verso.py frente.jpg verso.jpg saida.png [--recorte-frente x0,y0,x1,y1]
                                                           [--recorte-verso x0,y0,x1,y1]

"frente" é a página que queres ler; "verso" é a imagem das costas da MESMA folha (num livro,
normalmente a imagem seguinte para um fólio recto e a anterior para um fólio verso). Os recortes,
em frações de 0 a 1, servem para imagens com duas páginas (ex.: 0.5,0,1,1 é a metade direita) e
devem deixar as duas imagens a mostrar a mesma folha.

O verso é espelhado, alinhado (rotação, escala, desvio e depois pequenos blocos) e subtrai-se uma
parte da sua tinta. Quando a tinta do verso é tão escura que o alinhamento normal falha, tenta um
modo forte, que alinha pelas manchas em blocos pequenos e apaga mais. Se o alinhamento não for de confiança, a imagem sai sem alterações. A saída é
uma AJUDA de leitura. Ler sempre ao lado do original e nunca dar um nome como certo só pela imagem limpa.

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
QUALIDADE_MINIMA = 0.12    # por bloco
QUALIDADE_FOLHA = 0.19     # abaixo disto o alinhamento da folha não é de confiança
LARGURA_BUSCA = 900
ANGULOS = (-2.0, -1.25, -0.5, 0.0, 0.5, 1.25, 2.0)
ESCALAS = (0.95, 0.975, 1.0, 1.025, 1.05)
FORCA = 0.5                # parte da tinta do verso que se subtrai
# Modo forte: a tinta do verso ficou tão escura como a da frente, ou mais (manchas negras).
ANGULOS_FORTE = (-2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0)
ESCALAS_FORTE = (0.97, 0.985, 1.0, 1.015, 1.03)
QUALIDADE_FORTE = 0.35
QUALIDADE_FORTE_COM_ACORDO = 0.22   # chega se os dois modos encontrarem o mesmo alinhamento
BLOCO_FORTE = 192
FORCA_FORTE = 0.8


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


def alinhar_folha(frente, verso, forte=False):
    """Procura a rotação, a escala e o desvio que sobrepõem o verso (já espelhado) à frente.

    Trabalha em imagens reduzidas. Devolve (qualidade, ângulo, escala, dy, dx), com o desvio
    em pixéis da imagem original. Duas fotografias da mesma folha raramente ficam direitas:
    sem a rotação e a escala, o desvio sozinho falha.
    """
    f = min(1.0, LARGURA_BUSCA / frente.width)
    tam = (max(1, round(frente.width * f)), max(1, round(frente.height * f)))
    a, _ = tinta(frente.resize(tam, Image.LANCZOS))
    a = np.where(a > 90, a, 0) if forte else np.where(a < 90, a, 0)
    pequeno = verso.resize(tam, Image.LANCZOS)
    melhor = (0.0, 0.0, 1.0, 0, 0)
    for angulo in ANGULOS_FORTE if forte else ANGULOS:
        for escala in ESCALAS_FORTE if forte else ESCALAS:
            b, _ = tinta(transformar(pequeno, angulo, escala))
            dy, dx, q = desvio(a, np.where(b > (90 if forte else 50), b, 0))
            if q > melhor[0]:
                melhor = (q, angulo, escala, round(dy / f), round(dx / f))
    return melhor


def transformar(imagem, angulo, escala):
    """Roda e redimensiona à volta do centro, mantendo o tamanho e o fundo com a cor do papel."""
    papel = int(np.percentile(np.asarray(imagem), 80))
    if angulo:
        imagem = imagem.rotate(angulo, Image.BILINEAR, fillcolor=papel)
    if escala == 1.0:
        return imagem
    nova = imagem.resize((round(imagem.width * escala), round(imagem.height * escala)), Image.BILINEAR)
    tela = Image.new("L", imagem.size, papel)
    tela.paste(nova, ((imagem.width - nova.width) // 2, (imagem.height - nova.height) // 2))
    return tela


def limpar(frente, verso):
    """Recebe duas imagens PIL; devolve (imagem limpa em cinzentos, fração de blocos alinhados).

    Se não conseguir alinhar o verso com confiança, devolve a frente sem alterações e 0.
    """
    frente = frente.convert("L")
    verso = verso.convert("L").transpose(Image.Transpose.FLIP_LEFT_RIGHT).resize(frente.size)
    normal = alinhar_folha(frente, verso)
    q, angulo, escala, gy, gx = normal
    if q < QUALIDADE_FOLHA:
        return limpar_forte(frente, verso, normal)

    a, papel = tinta(frente)
    b, _ = tinta(transformar(verso, angulo, escala))
    b = deslocar(b, gy, gx)
    a_fraca = np.where(a < 90, a, 0)        # o que passou do verso é fraco na frente
    b_forte = np.where(b > 50, b, 0)        # e forte no verso
    altura, largura = a.shape
    lado = min(BLOCO, altura, largura)

    soma = np.zeros_like(a)
    pesos = np.zeros_like(a)
    janela = (np.outer(np.hanning(lado), np.hanning(lado)) + 1e-3).astype(np.float32)
    bons = total = 0
    for y in inicios(altura, lado):
        for x in inicios(largura, lado):
            dy, dx, qb = desvio(a_fraca[y:y + lado, x:x + lado], b_forte[y:y + lado, x:x + lado])
            total += 1
            if qb < QUALIDADE_MINIMA or max(abs(dy), abs(dx)) > DESVIO_MAXIMO:
                dy = dx = 0
            else:
                bons += 1
            soma[y:y + lado, x:x + lado] += deslocar(b[y:y + lado, x:x + lado], dy, dx) * janela
            pesos[y:y + lado, x:x + lado] += janela
    alinhado = soma / np.maximum(pesos, 1e-6)

    # subtrair só uma parte da tinta do verso, em vez de apagar: não corta os traços da frente
    saida = np.asarray(frente, np.float32) + FORCA * alinhado * (a < papel)
    saida = np.where(a < papel, np.minimum(saida, papel), np.asarray(frente, np.float32))
    return Image.fromarray(np.clip(saida, 0, 255).astype(np.uint8)), bons / total


def mesmo_alinhamento(a, b):
    """Dois resultados de alinhar_folha que apontam para o mesmo sítio."""
    return abs(a[1] - b[1]) <= 0.75 and abs(a[3] - b[3]) <= 8 and abs(a[4] - b[4]) <= 8


def limpar_forte(frente, verso, normal):
    """Para quando o verso domina a frente: alinha pelas manchas escuras, em blocos pequenos.

    Recebe o verso já espelhado. Apaga mais do que o modo normal, por isso também come
    traços da frente onde se cruzam com os do verso: serve só para ler ao lado do original.
    """
    forte = alinhar_folha(frente, verso, forte=True)
    q, angulo, escala, gy, gx = forte
    if q < QUALIDADE_FORTE and not (q >= QUALIDADE_FORTE_COM_ACORDO and mesmo_alinhamento(normal, forte)):
        return frente, 0.0

    a, papel = tinta(frente)
    b, _ = tinta(transformar(verso, angulo, escala))
    b = deslocar(b, gy, gx)
    a_forte = np.where(a > 90, a, 0)
    b_forte = np.where(b > 90, b, 0)
    altura, largura = a.shape
    lado = min(BLOCO_FORTE, altura, largura)

    soma = np.zeros_like(a)
    pesos = np.zeros_like(a)
    janela = (np.outer(np.hanning(lado), np.hanning(lado)) + 1e-3).astype(np.float32)
    bons = total = 0
    for y in inicios(altura, lado):
        for x in inicios(largura, lado):
            dy, dx, qb = desvio(a_forte[y:y + lado, x:x + lado], b_forte[y:y + lado, x:x + lado])
            total += 1
            if qb < QUALIDADE_MINIMA * 2 or max(abs(dy), abs(dx)) > 12:
                dy = dx = 0
            else:
                bons += 1
            soma[y:y + lado, x:x + lado] += deslocar(b[y:y + lado, x:x + lado], dy, dx) * janela
            pesos[y:y + lado, x:x + lado] += janela
    alinhado = Image.fromarray(np.clip(soma / np.maximum(pesos, 1e-6), 0, 255).astype(np.uint8))
    alinhado = np.asarray(alinhado.filter(ImageFilter.GaussianBlur(1.2)), np.float32)

    original = np.asarray(frente, np.float32)
    saida = original + FORCA_FORTE * np.clip(alinhado - 15, 0, None)
    saida = np.where(a > 0, np.minimum(saida, papel), original)
    return Image.fromarray(np.clip(saida, 0, 255).astype(np.uint8)), bons / total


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
    if alinhados == 0:
        print("AVISO: não consegui alinhar o verso. A imagem saiu sem alterações.")
    elif alinhados < 0.3:
        print("AVISO: pouco alinhamento. Confirma que o verso é mesmo as costas desta folha.")


if __name__ == "__main__":
    main()
