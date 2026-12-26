#!/usr/bin/env python3
"""Lê uma página manuscrita três vezes com o kraken e marca as palavras em que as leituras discordam.

Uso:
    python ler_com_duvidas.py pagina.jpg TraPrInq.mlmodel [saida.txt]

Cada linha sai como o kraken a leu no tamanho original. As palavras que mudam quando a mesma linha
é lida maior ou menor saem com «?» no fim: confirma-as na imagem. Uma palavra sem «?» ainda pode
estar errada, sobretudo nomes. Nunca tratar o texto como prova sem ver o assento.

Requer kraken (pip install kraken) e o modelo descarregado. Corre no computador; nada é enviado.
"""
import argparse
import unicodedata

ESCALAS = (1.0, 1.3, 0.8)


def simplificar(palavra):
    """Compara sem acentos, pontuação nem maiúsculas, e com as letras antigas equivalentes."""
    s = unicodedata.normalize("NFKD", palavra.lower())
    s = "".join(c for c in s if c.isalnum())
    return s.replace("v", "u").replace("y", "i").replace("j", "i")


def marcar(base, outras):
    """Devolve a linha base com «?» nas palavras que não aparecem em todas as outras leituras."""
    conjuntos = [{simplificar(p) for p in linha.split()} for linha in outras]
    saida = []
    for palavra in base.split():
        chave = simplificar(palavra)
        certa = not chave or all(chave in c for c in conjuntos)
        saida.append(palavra if certa else palavra + "?")
    return " ".join(saida)


def ler(caminho, modelo):
    """Devolve, para cada escala, a lista de linhas lidas, com os mesmos cortes de linha."""
    from PIL import Image
    from kraken import blla, rpred
    from kraken.containers import BaselineLine, Segmentation
    from kraken.lib import models

    imagem = Image.open(caminho).convert("RGB")
    cortes = blla.segment(imagem)
    rede = models.load_any(modelo)
    leituras = []
    for escala in ESCALAS:
        grande = imagem if escala == 1.0 else imagem.resize(
            (round(imagem.width * escala), round(imagem.height * escala)), Image.LANCZOS)

        def pontos(lista):
            return [(min(grande.width - 1, max(0, int(x * escala))),
                     min(grande.height - 1, max(0, int(y * escala)))) for x, y in lista]

        linhas = [BaselineLine(id=str(n), baseline=pontos(l.baseline), boundary=pontos(l.boundary))
                  for n, l in enumerate(cortes.lines)]
        seg = Segmentation(type="baselines", imagename=str(caminho), text_direction="horizontal-lr",
                           script_detection=False, lines=linhas)
        leituras.append([r.prediction for r in rpred.rpred(rede, grande, seg)])
    return leituras


def main(argv=None):
    p = argparse.ArgumentParser(description="Lê uma página e marca as palavras duvidosas.")
    p.add_argument("pagina")
    p.add_argument("modelo")
    p.add_argument("saida", nargs="?")
    o = p.parse_args(argv)
    base, *outras = ler(o.pagina, o.modelo)
    texto = "\n".join(marcar(linha, [leitura[n] for leitura in outras]) for n, linha in enumerate(base))
    if o.saida:
        with open(o.saida, "w", encoding="utf-8") as f:
            f.write(texto + "\n")
    else:
        print(texto)


if __name__ == "__main__":
    main()
