#!/usr/bin/env python3
"""Exporta uma árvore em JSON para GEDCOM 5.5.1.

Uso: python json_para_gedcom.py arvore.json arvore.ged [--incluir-vivos]

Por defeito, quem pode estar vivo fica como «Pessoa viva», sem dados (só as ligações): (sem óbito e nascidas há menos de 100 anos, ou sem
datas e sem filho nascido há mais de 100 anos). --incluir-vivos desliga a proteção.
                (para partilhar sem expor pessoas possivelmente vivas).
Só usa a biblioteca padrão.
"""
import datetime
import re
import sys

from gerar_arvore_html import sem_mencoes, ler, possivelmente_vivo

MESES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
CERTEZA = {"orig": "provada no original", "prov": "provada", "indice": "só em índice/transcrição",
           "prob": "provável", "hip": "hipótese", "duv": "em dúvida", "refut": "refutada"}


_NOMES_MES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
_MES_TEXTO = r"(janeiro|fevereiro|mar[cç]o|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro|" \
    r"jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)"
_DATA = re.compile(
    r"(?<!\d)(?:(?P<a1>\d{4})-(?P<m1>\d{1,2})-(?P<d1>\d{1,2})"
    r"|(?P<d2>\d{1,2})[/.-](?P<m2>\d{1,2})[/.-](?P<a2>\d{4})"
    rf"|(?:(?P<d3>\d{{1,2}})\s+(?:de\s+)?)?\b(?P<mt>{_MES_TEXTO})\b\.?\s+(?:de\s+)?(?P<a3>\d{{4}})"
    r"|(?P<a4>\d{4})-(?P<m4>0\d|1[0-2])(?![-\d])"
    r"|(?P<a6>\d{4})\s*[-/–]\s*(?P<b6>\d{2})(?![-\d/])"
    r"|(?P<a5>\d{4}))", re.I)


def _formatar(ano, mes=None, dia=None):
    """Data GEDCOM; um dia ou mês que não existem no calendário ficam de fora."""
    mes = mes if mes and 1 <= mes <= 12 else None
    if mes and dia:
        try:
            datetime.date(ano, mes, dia)
        except ValueError:
            return str(ano)
    partes = ([str(dia)] if mes and dia else []) + ([MESES[mes - 1]] if mes else []) + [str(ano)]
    return " ".join(partes)


def _pontos(s):
    """As datas escritas no texto, por ordem: (ano, texto GEDCOM, início, fim)."""
    for m in _DATA.finditer(s):
        g = m.groupdict()
        if g["a6"]:  # «1900-13», «1883/85»: dois anos
            a = int(g["a6"])
            yield a, str(a), m.start(), m.end("a6")
            yield a - a % 100 + int(g["b6"]), str(a - a % 100 + int(g["b6"])), m.start("b6"), m.end()
            continue
        ano = int(g["a1"] or g["a2"] or g["a3"] or g["a4"] or g["a5"])
        mes = g["m1"] or g["m2"] or g["m4"]
        if g["mt"]:
            mes = _NOMES_MES.index(g["mt"].lower()[:3].replace("ç", "c")) + 1
        dia = g["d1"] or g["d2"] or g["d3"]
        yield ano, _formatar(ano, int(mes) if mes else None, int(dia) if dia else None), m.start(), m.end()


def data_ged(valor):
    """Data em texto livre para GEDCOM 5.5.1. Sem um ano de quatro algarismos devolve None."""
    if isinstance(valor, dict):
        valor = valor.get("data")
    if not valor:
        return None
    s = str(valor).strip().lower()
    pontos = list(_pontos(s))
    if not pontos:
        return None
    ano, texto = pontos[0][:2]
    if re.search(r"d[eé]cada|\banos\b|\d{3}0s\b", s):
        return f"BET {ano} AND {ano + 9}"
    if len(pontos) > 1:
        entre = s[pontos[0][3]:pontos[1][2]]
        if s.startswith("entre") or re.fullmatch(r"\s*(?:-|–|/|a|e|ou|até|and)?\s*", entre):
            primeiro, ultimo = sorted(pontos[:2], key=lambda x: x[0])
            return f"BET {primeiro[1]} AND {ultimo[1]}"
    if re.search(r"\b(?:depois|ap[oó]s|a partir|desde|post|aft)", s):
        return "AFT " + texto
    if re.search(r"\b(?:antes|até|bef)", s):
        return "BEF " + texto
    if re.search(r"^c\b|\bca?\.|cerca|por volta|~|\?|\babt\b", s):
        return "ABT " + texto
    return texto


_PARTICULAS = ("de", "da", "do", "dos", "das", "d'")


def separar_nome(nome, apelido=None):
    """Nome próprio e apelido para o GEDCOM. Por defeito o apelido é a última palavra, com as partículas
    que a ligam («de Sousa», «de Sousa e Melo») e com «Júnior», «Filho» ou «Neto»; o campo `apelido` manda mais."""
    if apelido and nome.endswith(apelido):
        return nome[: -len(apelido)].strip(), apelido
    partes = nome.split()
    n = 2 if len(partes) > 2 and partes[-1] in ("Júnior", "Junior", "Filho", "Neto", "Sobrinho") else 1
    if len(partes) <= n:
        return nome, ""
    i = len(partes) - n
    while i > 1:
        if partes[i - 1].lower() in _PARTICULAS:
            i -= 1
        elif partes[i - 1] == "e" and i > 2:
            i -= 2
        else:
            break
    return " ".join(partes[:i]), " ".join(partes[i:])


def _esc(texto):
    """No GEDCOM um «@» no meio do texto escreve-se «@@»."""
    return str(texto).replace("@", "@@")


def _partir(bloco, maximo=200):
    """Pedaços para CONC, sem cortar num espaço (perdia-se ao ler) nem a meio de «@@»."""
    while len(bloco) > maximo:
        k = maximo
        while k > 1 and (bloco[k - 1] in " @" or bloco[k] == " "):
            k -= 1
        if k == 1:
            k = maximo
        yield bloco[:k]
        bloco = bloco[k:]
    yield bloco


def linhas_texto(nivel, tag, texto):
    """Parte texto longo em CONT/CONC (máx. ~200 caracteres por linha)."""
    out = []
    for i, bloco in enumerate(_esc(texto).splitlines() or [""]):
        for j, pedaco in enumerate(_partir(bloco)):
            if i == 0 and j == 0:
                out.append(f"{nivel} {tag} {pedaco}")
            elif j == 0:
                out.append(f"{nivel + 1} CONT {pedaco}")
            else:
                out.append(f"{nivel + 1} CONC {pedaco}")
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    so_falecidos = "--incluir-vivos" not in sys.argv  # por defeito, protege pessoas possivelmente vivas
    if len(args) != 2:
        print(__doc__)
        sys.exit(1)
    pessoas = ler(args[0])
    omitidos = {pid for pid, p in pessoas.items() if so_falecidos and possivelmente_vivo(p, pessoas)}
    if so_falecidos:
        pessoas = sem_mencoes(pessoas, omitidos)
    com_hipoteses = "--incluir-hipoteses" in sys.argv

    ids = {pid: f"@I{n}@" for n, pid in enumerate(pessoas, 1)}
    familias = {}  # (pai, mae) -> {"id", "filhos", "casamento"}

    def familia(pai, mae):
        chave = (pai, mae)
        if chave not in familias:
            familias[chave] = {"id": f"@F{len(familias) + 1}@", "filhos": [], "casamento": None}
        return familias[chave]

    sem_hip = 0
    for pid, p in pessoas.items():
        pai = p.get("pai") if p.get("pai") in pessoas else None
        mae = p.get("mae") if p.get("mae") in pessoas else None
        if p.get("certeza_pai") == "refut":
            pai = None  # ligação refutada: fica só na nota
        if p.get("certeza_mae") == "refut":
            mae = None
        if not com_hipoteses:  # um palpite não pode chegar a outro programa como pai ou mãe
            if pai and p.get("certeza_pai") == "hip":
                pai, sem_hip = None, sem_hip + 1
            if mae and p.get("certeza_mae") == "hip":
                mae, sem_hip = None, sem_hip + 1
        if pai or mae:
            familia(pai, mae)["filhos"].append(pid)
        for c in p.get("casamento", []) or []:
            conj = c.get("conjuge")
            if conj in pessoas:
                h, m = (pid, conj) if p.get("sexo") == "M" else (conj, pid)
                fam = familia(h, m)
                if pid not in omitidos and conj not in omitidos:
                    fam["casamento"] = fam["casamento"] or c

    fams_de = {}
    famc_de = {}
    for (pai, mae), fam in familias.items():
        for pessoa in (pai, mae):
            if pessoa:
                fams_de.setdefault(pessoa, []).append(fam["id"])
        for filho in fam["filhos"]:
            famc_de[filho] = fam["id"]

    out = ["0 HEAD", "1 SOUR genealogia-portuguesa", "1 GEDC", "2 VERS 5.5.1", "2 FORM LINEAGE-LINKED",
           "1 CHAR UTF-8", "1 SUBM @U1@", f"1 DATE {data_ged(datetime.date.today().isoformat())}"]

    out += ["0 @U1@ SUBM", "1 NAME genealogia-portuguesa"]

    for pid, p in pessoas.items():
        out.append(f"0 {ids[pid]} INDI")
        if pid in omitidos:  # só o lugar na árvore, para os dois lados não ficarem desligados
            out.append("1 NAME Pessoa /viva/")
            if p.get("sexo") in ("M", "F"):
                out.append(f"1 SEX {p['sexo']}")
            if pid in famc_de:
                out.append(f"1 FAMC {famc_de[pid]}")
            for f_id in fams_de.get(pid, []):
                out.append(f"1 FAMS {f_id}")
            continue
        nome = p.get("nome", "?").replace("/", "-")  # no GEDCOM a barra marca o apelido
        # «王秀英 (Wang Xiuying)»: o que está entre parênteses é outra forma do nome, não um apelido
        m = re.fullmatch(r"(.*?)\s*\(([^()]+)\)\s*", nome)
        nome, outro = (m.group(1), m.group(2).strip()) if m and m.group(1) else (nome, None)
        if not p.get("apelido") and re.fullmatch("[\u4e00-\u9fff]{2,4}", nome):
            proprio, apelido = nome[1:], nome[0]  # em chinês o apelido vem primeiro
        else:
            proprio, apelido = separar_nome(nome, p.get("apelido"))
        out.append(_esc(f"1 NAME {proprio} /{apelido}/" if apelido else f"1 NAME {nome}"))
        if outro:
            out += [_esc(f"1 NAME {outro}"), "2 TYPE aka"]
        if p.get("sexo") in ("M", "F"):
            out.append(f"1 SEX {p['sexo']}")
        for tag, campo in (("BIRT", "nascimento"), ("DEAT", "obito")):
            ev = p.get(campo)
            if ev:
                if campo == "nascimento" and ev.get("tipo") == "batismo":
                    tag = "BAPM"
                out.append(f"1 {tag}")
                d = data_ged(ev)
                if d:
                    out.append(f"2 DATE {d}")
                if ev.get("local"):
                    out.append(f"2 PLAC {_esc(ev['local'])}")
        if p.get("oficio"):
            out.append(f"1 OCCU {_esc(p['oficio'])}")
        if p.get("sitio"):
            out.append(f"1 RESI")
            out.append(f"2 PLAC {_esc(p['sitio'])}")
        for facto in p.get("factos", []) or []:
            if facto.get("fonte"):
                out.extend(linhas_texto(1, "SOUR", facto["fonte"]))
                if facto.get("texto"):
                    out.extend(linhas_texto(2, "NOTE", facto["texto"]))
        nota = []
        for campo, rotulo in (("certeza_pai", "ao pai"), ("certeza_mae", "à mãe")):
            if p.get(campo):
                nota.append(f"Ligação {rotulo}: {CERTEZA.get(p[campo], p[campo])}.")
            ref = p.get(campo.split("_")[1])
            if p.get(campo) == "hip" and not com_hipoteses and ref in pessoas and ref not in omitidos:
                nota.append(f"Por provar (hipótese), {rotulo}: {pessoas[ref].get('nome', ref)}.")
        for c in p.get("curiosidades", []) or []:
            nota.append(f"Curiosidade: {c}")
        if p.get("notas"):
            nota.append(p["notas"])
        if nota:
            out.extend(linhas_texto(1, "NOTE", " ".join(nota)))
        if pid in famc_de:
            out.append(f"1 FAMC {famc_de[pid]}")
        for f_id in fams_de.get(pid, []):
            out.append(f"1 FAMS {f_id}")

    for (pai, mae), fam in familias.items():
        out.append(f"0 {fam['id']} FAM")
        if pai:
            out.append(f"1 HUSB {ids[pai]}")
        if mae:
            out.append(f"1 WIFE {ids[mae]}")
        c = fam["casamento"]
        if c:
            out.append("1 MARR")
            d = data_ged(c)
            if d:
                out.append(f"2 DATE {d}")
            if c.get("local"):
                out.append(f"2 PLAC {_esc(c['local'])}")
        for filho in fam["filhos"]:
            out.append(f"1 CHIL {ids[filho]}")

    out.append("0 TRLR")
    with open(args[1], "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"GEDCOM escrito: {args[1]} ({len(pessoas) - len(omitidos)} pessoas, "
          f"{len(familias)} famílias, {len(omitidos)} omitidas por privacidade: ficam como «Pessoa viva»)")
    if sem_hip:
        print(f"{sem_hip} ligação(ões) que são só hipótese ficaram fora da árvore (ficam na nota). "
              "Para as levar como pais, junta --incluir-hipoteses.")
    if omitidos:
        print(f"{len(omitidos)} pessoa(s) possivelmente viva(s) ficaram sem nome nem dados, só com o lugar na árvore. Para uso só teu, junta --incluir-vivos.")
    print("Aviso: a proteção só omite as pessoas dadas como possivelmente vivas. Revê as notas e fontes dos falecidos (podem citar vivos) antes de partilhar.")


if __name__ == "__main__":
    main()
