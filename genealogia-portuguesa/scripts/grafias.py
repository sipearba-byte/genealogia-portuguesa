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


# Cirílico (ucraniano e russo) passado a latino como o escreveriam passaportes e registos de vários países.
_CIRILICO = "а б в г ґ д е є ё ж з и і ї й к л м н о п р с т у ф х ц ч ш щ ъ ы ь э ю я".split()
_LATINO = {  # uma coluna por letra de _CIRILICO; «-» não se escreve
    "inglês, Ucrânia": "a b v h g d e ie io zh z y i i i k l m n o p r s t u f kh ts ch sh shch - y - e iu ia",
    "inglês, Rússia": "a b v g g d e ye yo zh z i i yi y k l m n o p r s t u f kh ts ch sh shch - y - e yu ya",
    "francês": "a b v g g d e ie io j z i i i i k l m n o p r s t ou f kh ts tch ch chtch - y - e iou ia",
    "alemão": "a b w g g d e je jo sch s i i ji j k l m n o p r s t u f ch z tsch sch schtsch - y - e ju ja",
    "polaco": "a b w h g d e je jo ż z y i i j k l m n o p r s t u f ch c cz sz szcz - y - e iu ia",
}
_INICIAL = {"є": "ye", "ї": "yi", "й": "y", "ю": "yu", "я": "ya"}  # no início da palavra (inglês, Ucrânia)


def transliterar(palavra):
    """Formas latinas de um nome em cirílico; lista vazia se não for cirílico."""
    if not re.search("[\u0400-\u04ff]", palavra):
        return []
    formas = {}
    for lingua, coluna in _LATINO.items():
        tabela = dict(zip(_CIRILICO, coluna.split()))
        letras = []
        for i, c in enumerate(palavra.lower()):
            lat = tabela.get(c, c)
            if i == 0 and lingua == "inglês, Ucrânia":
                lat = _INICIAL.get(c, lat)
            letras.append("" if lat == "-" else lat)
        nova = "".join(letras)
        formas[nova[:1].upper() + nova[1:]] = None
    return list(formas)


def grafias(palavra, maximo=30):
    latinas = transliterar(palavra)
    if latinas:
        return [palavra] + latinas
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
