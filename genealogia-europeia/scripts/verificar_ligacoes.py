#!/usr/bin/env python3
"""Verifica uma tabela de ligações genealógicas antes de a dar como boa.

Uso: python3 verificar_ligacoes.py ligacoes.md [--ano 2026]

A tabela é Markdown com cabeçalho. Colunas reconhecidas (por nome, sem acentos):
  ligacao | grau | assentos | fonte | nascimento | falecimento
Regras (devolve erro, saída 1):
  - grau tem de ser: visto, indice, provavel, hipotese, duvida, refutado
    (aceita «visto no original», «só índice», «provável», «hipótese», «em dúvida»);
  - «visto» e «provável» exigem fonte;
  - «provável» exige 2 ou mais assentos independentes (coluna assentos);
  - a fonte não pode ser só «mesmo nome», «por nomes», «homónimo», «nome igual»:
    nunca se liga por nomes.
Avisos (não falham): pessoa com nascimento há menos de 100 anos e sem
falecimento = possível pessoa viva, não publicar nem pôr em sítios públicos.
Só biblioteca padrão.
"""
import re
import sys
import unicodedata

GRAUS = {
    "visto": "visto", "visto no original": "visto",
    "indice": "indice", "so indice": "indice", "so no indice": "indice",
    "provavel": "provavel",
    "hipotese": "hipotese",
    "duvida": "duvida", "em duvida": "duvida",
    "refutado": "refutado",
}
POR_NOMES = re.compile(r"\b(mesmo nome|por nomes?|hom[oó]nimo|nome igual|s[oó] o nome)\b", re.I)


def _norm(s):
    s = unicodedata.normalize("NFKD", s.strip().lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def _celulas(linha):
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def _tabelas(texto):
    cab = None
    for linha in texto.splitlines():
        if not linha.strip().startswith("|"):
            cab = None
            continue
        cel = _celulas(linha)
        if cab is None:
            nomes = [_norm(c) for c in cel]
            cab = nomes if "grau" in nomes else False
            continue
        if not cab or set("".join(cel)) <= set("-: "):
            continue
        yield dict(zip(cab, cel))


def _ano(s):
    m = re.search(r"\b(1\d{3}|20\d{2})\b", s or "")
    return int(m.group(1)) if m else None


def verificar(texto, ano_atual=2026):
    erros, avisos, n = [], [], 0
    for lin in _tabelas(texto):
        n += 1
        nome = lin.get("ligacao") or lin.get("pessoa") or "linha %d" % n
        grau = GRAUS.get(_norm(lin.get("grau", "")))
        fonte = lin.get("fonte", "")
        if not grau:
            erros.append("%s: grau em falta ou inválido (%r)" % (nome, lin.get("grau", "")))
            continue
        if grau in ("visto", "provavel") and not fonte:
            erros.append("%s: grau %s sem fonte" % (nome, grau))
        if grau == "provavel":
            ass = re.search(r"\d+", lin.get("assentos", ""))
            if not ass or int(ass.group()) < 2:
                erros.append("%s: «provável» exige 2 ou mais assentos independentes" % nome)
        if fonte and POR_NOMES.search(fonte) and grau != "refutado":
            erros.append("%s: ligação por nomes não é prova" % nome)
        nasc, fal = _ano(lin.get("nascimento")), (lin.get("falecimento") or "").strip()
        if nasc and not fal and nasc > ano_atual - 100:
            avisos.append("%s: possível pessoa viva (nasc. %d, sem falecimento): não publicar" % (nome, nasc))
    return {"linhas": n, "erros": erros, "avisos": avisos}


def main(argv):
    ano = 2026
    if "--ano" in argv:
        i = argv.index("--ano")
        ano = int(argv[i + 1])
        del argv[i:i + 2]
    if len(argv) != 1:
        print(__doc__)
        return 2
    with open(argv[0], encoding="utf-8") as f:
        r = verificar(f.read(), ano)
    print("%d ligações lidas" % r["linhas"])
    for e in r["erros"]:
        print("ERRO:", e)
    for a in r["avisos"]:
        print("AVISO:", a)
    if r["linhas"] == 0:
        print("ERRO: nenhuma tabela com coluna «grau» encontrada")
        return 1
    return 1 if r["erros"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
