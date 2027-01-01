#!/usr/bin/env python3
"""Grafias de um nome português em papel antigo e nos índices.

Uso: grafias.py "Ana de Souza"

Mostra, palavra a palavra, as formas a experimentar numa pesquisa. São pistas para procurar:
numa transcrição copia sempre a grafia do assento, e uma grafia parecida não prova parentesco.
"""
import argparse
import re
import unicodedata

# Formas que não saem de uma regra: abreviaturas e variantes correntes nos assentos.
GRUPOS = [g.split() for g in (
    "Gonçalves Glz Gls Gonsalves Gonçalvez", "Rodrigues Roiz Rõiz Rois Roz Rodriguez",
    "Fernandes Frz Fernandez Frs", "Martins Miz Mz Martinz", "Domingues Dgz Domingos",
    "Henriques Anriques Enriques", "Eanes Enes Anes Yanes", "Dias Dyas Diaz Diz", "Vaz Vas",
    "Francisco Franc.co Frco Fran.co", "Manuel Manoel M.el Mel", "Antónia Antonia Ant.a",
    "António Antonio Ant.o", "Maria M.a", "João Joam Joaõ Ioão", "Isabel Izabel Ysabel",
    "Ornelas Dornelas", "Abreu Dabreu", "Almeida Dalmeida", "Andrade Dandrade", "Oliveira Olivera Olyveira",
    "Baptista Batista Bautista", "Teresa Tereza Theresa Thereza", "Matilde Mathilde", "Catarina Catharina Caterina",
    "Ginja Gimja", "Jesus Jezus", "Sequeira Siqueira", "Teixeira Teyxeira",
    "Nóbrega Nobriga Nóbriga", "Câmara Camara Camera", "Moniz Monis Muniz", "Góis Goes Gois",
)]

# Trocas de escrita: cada par vale nos dois sentidos.
TROCAS = (("s", "z"), ("ç", "ss"), ("i", "y"), ("l", "ll"), ("n", "nn"), ("t", "tt"), ("f", "ph"),
          ("t", "th"), ("c", "ct"), ("ei", "ey"))


def _simples(palavra):
    sem = unicodedata.normalize("NFD", palavra.lower().replace("ç", "ss"))
    return "".join(c for c in sem if c.isalpha())


def _som(palavra):
    """A palavra reduzida ao que soa: serve para reconhecer duas grafias do mesmo nome."""
    for grupo in GRUPOS:
        if _simples(palavra) in {_simples(x) for x in grupo}:
            palavra = grupo[0]
            break
    t = _simples(palavra)
    for de, para in (("ph", "f"), ("th", "t"), ("y", "i"), ("z", "s"), ("ct", "t"), ("pt", "t"), ("oe", "oi")):
        t = t.replace(de, para)
    return re.sub(r"(.)\1", r"\1", t)


def chave(nome):
    return " ".join(_som(p) for p in str(nome).split() if p.lower() not in ("de", "da", "do", "das", "dos", "e", "d"))


def grafias(palavra, maximo=30):
    formas = {palavra: None}
    for grupo in GRUPOS:
        if _simples(palavra) in {_simples(x) for x in grupo}:
            formas.update(dict.fromkeys(grupo))
    for base in list(formas):
        if "." in base:
            continue
        for a, b in TROCAS:
            for de, para in ((a, b), (b, a)):
                for m in re.finditer(de, base[1:]):  # a inicial fica
                    i = m.start() + 1
                    nova = base[:i] + para + base[i + len(de):]
                    # letra dobrada só entre vogais (Anna, Mello); «Ornnelas» não existe
                    dobra = para == de * 2
                    if dobra and not (base[i - 1] in "aeiou" and base[i + len(de):i + len(de) + 1] in tuple("aeiou")):
                        continue
                    if _som(nova) == _som(palavra) or {de, para} <= {"c", "ct"}:
                        formas[nova] = None
    return [f for f in formas][:maximo]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nome", nargs="+")
    for palavra in " ".join(ap.parse_args().nome).split():
        if palavra.lower() not in ("de", "da", "do", "das", "dos", "e"):
            print(f"{palavra}: {', '.join(grafias(palavra))}")


if __name__ == "__main__":
    main()
