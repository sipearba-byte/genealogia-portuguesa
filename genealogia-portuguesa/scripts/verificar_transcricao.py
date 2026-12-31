#!/usr/bin/env python3
"""Procura os apelidos dos pais nas transcrições dos assentos de cada pessoa.

Uso: python verificar_transcricao.py arvore.json

Para cada facto de batismo ou casamento com o campo 'texto', verifica se cada apelido
do pai e da mãe (como estão na árvore) aparece no texto. Ignora acentos, grafias
antigas comuns, abreviaturas e palavras partidas na linha. Um aviso não é um erro:
é para rever na imagem. Só usa a biblioteca padrão.
"""
import re
import sys
import unicodedata
from difflib import SequenceMatcher

from gerar_arvore_html import ler

PARTICULAS = {"de", "da", "do", "das", "dos", "e", "d"}
# Abreviaturas que não se reconhecem pelas letras.
ABREVIATURAS = {"roiz": "rodrigues", "rois": "rodrigues", "roz": "rodrigues", "frz": "fernandes",
                "frs": "fernandes", "glz": "goncalves", "miz": "martins", "miz.": "martins",
                "piz": "pires", "alz": "alvares", "glz.": "goncalves"}


# Só se verifica o que parece transcrição do assento, não um resumo de uma linha.
PARECE_ASSENTO = re.compile(r"filh[oa]|\bpais\b|bapti|batiz|recebi|casei|matrim", re.I)


def a_verificar(facto):
    return (isinstance(facto, dict) and str(facto.get("tipo", "")).lower() in ("batismo", "casamento")
            and bool(PARECE_ASSENTO.search(str(facto.get("texto") or ""))))


def simplificar(palavra):
    """Minúsculas, sem acentos e com as grafias antigas reduzidas a uma só."""
    s = unicodedata.normalize("NFKD", palavra.lower())
    s = "".join(c for c in s if c.isalpha())
    for antigo, novo in (("ph", "f"), ("th", "t"), ("y", "i"), ("ct", "t"), ("sc", "c"),
                         ("ss", "c"), ("ç", "c"), ("z", "s")):
        s = s.replace(antigo, novo)
    return re.sub(r"(.)\1", r"\1", s)


def apelidos(nome):
    """Todas as palavras depois do primeiro nome, sem partículas."""
    return [p for p in str(nome or "").split()[1:] if p.lower() not in PARTICULAS and len(p) > 2]


def _abrevia(curta, longa):
    """True se `curta` parece uma abreviatura de `longa`: mesma primeira e última letra, pela ordem."""
    if len(curta) < 2 or curta[0] != longa[0] or curta[-1] != longa[-1]:
        return False
    resto = iter(longa)
    return all(c in resto for c in curta)


def aparece(apelido, texto):
    juntar = re.sub(r"(\w)[-=/]+\s*\n?\s*[-=/]*(\w)", r"\1\2", str(texto))
    alvo = simplificar(apelido)
    for palavra in re.findall(r"[^\s,;:()]+", juntar):
        limpa = simplificar(palavra)
        if not limpa:
            continue
        por_extenso = ABREVIATURAS.get(palavra.lower().strip("."))
        if por_extenso and simplificar(por_extenso) == alvo:
            return True
        if SequenceMatcher(None, alvo, limpa).ratio() >= 0.8:
            return True
        abreviada = "." in palavra.strip(".") or palavra.endswith(".") or not palavra.isalpha()
        if abreviada and _abrevia(limpa, alvo):
            return True
    return False


def verificar(pessoas):
    """Lista de (id, tipo de facto, fonte, quem, apelido) que não aparecem no texto."""
    avisos = []
    for pid, p in pessoas.items():
        for facto in p.get("factos") or []:
            if not a_verificar(facto):
                continue
            tipo = str(facto["tipo"]).lower()
            for campo in ("pai", "mae"):
                ref = pessoas.get(p.get(campo) or "")
                if not ref or p.get(f"certeza_{campo}") == "refut":
                    continue
                for apelido in apelidos(ref.get("nome")):
                    if not aparece(apelido, facto["texto"]):
                        avisos.append((pid, tipo, facto.get("fonte", ""), campo, apelido))
    return avisos


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 1
    pessoas = ler(argv[0])
    avisos = verificar(pessoas)
    com_texto = sum(1 for p in pessoas.values() for f in p.get("factos") or [] if a_verificar(f))
    print(f"Assentos com transcrição: {com_texto}   Apelidos a rever: {len(avisos)}")
    for pid, tipo, fonte, campo, apelido in avisos:
        quem = "do pai" if campo == "pai" else "da mãe"
        print(f"  {pid} ({pessoas[pid].get('nome', '')}), {tipo}: «{apelido}» ({quem}) não aparece — {fonte}")
    if avisos:
        print("Cada linha é para rever na imagem: pode ser uma abreviatura ou o assento não trazer o apelido.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
