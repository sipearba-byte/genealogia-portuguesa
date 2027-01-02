#!/usr/bin/env python3
"""Converte um GEDCOM (MyHeritage, Ancestry, FamilySearch, Gramps...) na árvore JSON da skill.

Uso: python gedcom_para_json.py arvore.ged arvore.json

O ficheiro GEDCOM não é alterado. Passam nomes, sexo, nascimento ou batismo, óbito ou enterro,
casamentos, lugares, ofício, fontes e notas. Só ficam graus de certeza quando o GEDCOM os traz
no formato desta skill: uma ligação importada sem grau não está provada.
Só usa a biblioteca padrão.
"""
import json
import re
import sys
from collections import Counter

MESES = {m: i for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}
GRAUS = {"provada no original": "orig", "provada": "prov", "só em índice/transcrição": "indice",
         "provável": "prob", "hipótese": "hip", "em dúvida": "duv", "refutada": "refut"}


def ler_texto(caminho):
    try:
        with open(caminho, "rb") as f:
            bruto = f.read()
    except OSError as e:
        sys.exit(f"Não consegui abrir {caminho}: {e.strerror}.")
    if bruto[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return bruto.decode("utf-16")
    try:
        return bruto.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass
    # O MyHeritage às vezes corta uma letra a meio entre duas linhas: juntar e tentar outra vez.
    junto = re.sub(rb"\r?\n[ \t]*\d+ CONC (?=[\x80-\xbf])", b"", bruto)
    try:
        return junto.decode("utf-8-sig")
    except UnicodeDecodeError:
        return bruto.decode("cp1252", errors="replace")


def registos(texto):
    """Árvore de linhas: cada nó é [etiqueta, valor, filhos, ref]. CONT e CONC juntam-se ao valor."""
    raiz = ["", "", [], None]
    pilha = [raiz]
    ultimo = None  # o nó que recebeu texto pela última vez
    for linha in texto.splitlines():
        m = re.match(r"\s*(\d+) (?:(@[^@]+@) )?([A-Z0-9_]+|_\S+)(?: (.*))?$", linha)
        if not m or int(m[1]) > len(pilha) - 1:
            # Sem nível e etiqueta válidos: é um parágrafo solto de uma nota (MyHeritage).
            if ultimo is not None and linha.strip():
                ultimo[1] += "\n" + linha.replace("@@", "@")
            continue
        nivel, ref, etiqueta, valor = int(m[1]), m[2], m[3], (m[4] or "").replace("@@", "@")
        del pilha[nivel + 1:]
        pai = pilha[-1]
        if etiqueta in ("CONT", "CONC"):
            pai[1] += ("\n" if etiqueta == "CONT" else "") + valor
            ultimo = pai
            continue
        no = [etiqueta, valor, [], ref]
        pai[2].append(no)
        pilha.append(no)
        ultimo = no
    return raiz[2]


def filhos(no, etiqueta):
    return [f for f in no[2] if f[0] == etiqueta]


def valor(no, etiqueta):
    for f in no[2]:
        if f[0] == etiqueta:
            return f[1].strip()
    return ""


def _ponto(s):
    """«12 MAR 1781» -> «1781-03-12»."""
    m = re.search(r"(?:(\d{1,2}) )?(?:\b([A-Z]{3}) )?\b(\d{3,4})\b", s)
    if not m:
        return None
    dia, mes, ano = m[1], MESES.get(m[2] or ""), m[3].zfill(4)
    partes = [ano]
    if mes:
        partes.append(f"{mes:02d}")
        if dia:
            partes.append(f"{int(dia):02d}")
    return "-".join(partes)


def data(s):
    """«12 MAR 1781» -> «1781-03-12»; «ABT 1781» -> «c. 1781»; «BET 1900 AND 1950» -> «entre 1900 e 1950».
    Um intervalo nunca encolhe para o primeiro ano, para não destapar quem pode estar vivo."""
    s = s.strip().upper()
    if not s:
        return None
    intervalo = re.match(r"(?:BET|FROM)\b(.+?)\b(?:AND|TO)\b(.+)", s)
    if intervalo:
        a, b = _ponto(intervalo[1]), _ponto(intervalo[2])
        if a and b:
            return f"entre {a} e {b}"
    prefixo = ""
    if re.match(r"(ABT|EST|CAL|BET)\b", s):
        prefixo = "c. "
    elif re.match(r"(BEF|TO)\b", s):
        prefixo = "antes de "
    elif re.match(r"(AFT|FROM)\b", s):
        prefixo = "depois de "
    ponto = _ponto(s)
    return prefixo + ponto if ponto else None


def evento(no, etiqueta):
    """Primeiro evento da etiqueta que traga data ou lugar. Devolve None se não houver evento."""
    for e in filhos(no, etiqueta):
        out = {}
        d = data(valor(e, "DATE"))
        if d:
            out["data"] = d
        if valor(e, "PLAC"):
            out["local"] = valor(e, "PLAC")
        return out
    return None


LIDAS = {"NAME", "SEX", "BIRT", "BAPM", "CHR", "DEAT", "BURI", "OCCU", "SOUR", "NOTE", "FAMC", "FAMS"}
SEM_CONTEUDO = {"CHAN", "_UID", "UID", "RIN", "REFN", "_UPD", "_MTTAG"}


def nao_importado(texto):
    """Etiquetas das pessoas que o JSON não guarda, com quantas vezes aparecem."""
    contas = Counter(f[0] for r in registos(texto) if r[0] == "INDI" for f in r[2]
                     if f[0] not in LIDAS | SEM_CONTEUDO)
    return dict(contas)


def converter(texto):
    topo = registos(texto)
    por_ref = {r[3]: r for r in topo if r[3]}

    def nota(no):
        v = no[1].strip()
        if v in por_ref:  # nota guardada à parte
            v = por_ref[v][1]
        return v.strip()

    def fonte(no):
        v = no[1]
        if v.startswith("@") and v in por_ref:
            v = valor(por_ref[v], "TITL") or v.strip("@")
            if valor(no, "PAGE"):
                v += ", " + valor(no, "PAGE")
        return v.strip()

    def chave(ref):
        return ref.strip("@")

    pessoas = {}
    for r in topo:
        if r[0] != "INDI":
            continue
        nome = valor(r, "NAME")
        m = re.match(r"([^/]*)/([^/]*)/(.*)", nome)
        p = {"id": chave(r[3])}
        if m:
            p["nome"] = " ".join((m[1] + " " + m[2] + " " + m[3]).split()) or "?"
            if m[2].strip():  # «/Silva/ Júnior»: o apelido leva o que vem depois
                p["apelido"] = " ".join((m[2] + " " + m[3]).split())
        else:
            p["nome"] = " ".join(nome.split()) or "?"
        if valor(r, "SEX") in ("M", "F"):
            p["sexo"] = valor(r, "SEX")
        nasc = evento(r, "BIRT")
        if not nasc or "data" not in nasc:
            bat = evento(r, "BAPM") or evento(r, "CHR")
            if bat:
                nasc = {**(nasc or {}), **bat, "tipo": "batismo"}
        if nasc:
            p["nascimento"] = nasc
        obito = evento(r, "DEAT")
        if obito is None or "data" not in obito:
            enterro = evento(r, "BURI")
            if enterro:
                obito = {**(obito or {}), **enterro}
        if obito is not None:  # «1 DEAT Y» sem data também diz que morreu
            p["obito"] = obito or {"data": "?"}
        if valor(r, "OCCU"):
            p["oficio"] = valor(r, "OCCU")
        factos = [{"tipo": "fonte", "fonte": f} for f in (fonte(s) for s in filhos(r, "SOUR")) if f]
        if factos:
            p["factos"] = factos
        notas = [n for n in (nota(x) for x in filhos(r, "NOTE")) if n]
        if notas:
            texto_notas = "\n".join(notas)
            for campo, rotulo in (("certeza_pai", "ao pai"), ("certeza_mae", "à mãe")):
                g = re.search(rf"Ligação {rotulo}: ([^.]+)\.", texto_notas)
                if g and g[1] in GRAUS:
                    p[campo] = GRAUS[g[1]]
            p["notas"] = texto_notas
        pessoas[r[3]] = p

    adotado = {}
    for ref, p in pessoas.items():
        for famc in filhos(por_ref[ref], "FAMC"):
            if valor(famc, "PEDI").lower() in ("adopted", "foster"):
                adotado[(ref, famc[1].strip())] = True

    for r in topo:
        if r[0] != "FAM":
            continue
        marido, mulher = valor(r, "HUSB"), valor(r, "WIFE")
        for c in filhos(r, "CHIL"):
            f = pessoas.get(c[1].strip())
            if f and adotado.get((c[1], r[3])):
                # Não são pais de sangue: não entram na árvore, mas não se perdem.
                quem = " e ".join(pessoas[x].get("nome", chave(x)) for x in (marido, mulher) if x in pessoas)
                if quem:
                    f["notas"] = "\n".join(filter(None, [f.get("notas"), f"No GEDCOM, pais adotivos ou de acolhimento: {quem}."]))
                continue
            if not f:
                continue
            for ref_p, campo, rotulo in ((marido, "pai", "pai"), (mulher, "mae", "mãe")):
                if ref_p in pessoas and f.setdefault(campo, chave(ref_p)) != chave(ref_p):
                    # Duas filiações no GEDCOM: fica a primeira, a outra não se perde.
                    if f.get(f"certeza_{campo}") not in ("hip", "refut"):
                        f[f"certeza_{campo}"] = "duv"
                    aviso = f"Outra filiação no GEDCOM (por resolver): {rotulo} {pessoas[ref_p].get('nome', chave(ref_p))}."
                    if aviso not in f.get("notas", ""):
                        f["notas"] = "\n".join(filter(None, [f.get("notas"), aviso]))
        casamento = evento(r, "MARR")
        if casamento is not None and marido in pessoas and mulher in pessoas:
            for a, b in ((marido, mulher), (mulher, marido)):
                pessoas[a].setdefault("casamento", []).append({**casamento, "conjuge": chave(b)})
    return list(pessoas.values())


def main():
    args = sys.argv[1:]
    if len(args) != 2:
        print(__doc__)
        sys.exit(1)
    texto = ler_texto(args[0])
    pessoas = converter(texto)
    if not pessoas:
        sys.exit(f"Não encontrei pessoas em {args[0]}: é mesmo um ficheiro GEDCOM?")
    with open(args[1], "w", encoding="utf-8") as f:
        json.dump({"pessoas": pessoas}, f, ensure_ascii=False, indent=1)
    sem_grau = sum(1 for p in pessoas for c in ("pai", "mae") if p.get(c) and not p.get(f"certeza_{c}"))
    print(f"Escrito {args[1]}: {len(pessoas)} pessoas.")
    if sem_grau:
        print(f"{sem_grau} ligações a pai ou mãe vêm sem grau de certeza: trata-as como por provar.")
    fora = nao_importado(texto)
    if fora:
        print("Não passaram para o JSON: " + ", ".join(f"{t} ({n})" for t, n in sorted(fora.items()))
              + ". Guarda o GEDCOM original: é o ficheiro completo.")
    duplas = sum(1 for p in pessoas if "Outra filiação no GEDCOM" in p.get("notas", ""))
    if duplas:
        print(f"{duplas} pessoas têm dois pais ou duas mães no GEDCOM: ficou o primeiro, vê as notas.")


if __name__ == "__main__":
    main()
