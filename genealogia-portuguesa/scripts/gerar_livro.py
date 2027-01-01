#!/usr/bin/env python3
"""Gera o livro de família a partir da árvore JSON: uma página HTML pronta a imprimir ou guardar em PDF.

Uso: python gerar_livro.py arvore.json livro.html --raiz ID [--geracoes 5] [--titulo "..."]
                           [--contexto acontecimentos.json] [--incluir-vivos]

Só escreve o que está na árvore: datas, lugares, ofício, curiosidades e fontes. O que falta aparece
em «Ainda por descobrir». Pessoas possivelmente vivas ficam de fora (--incluir-vivos desliga).
--contexto é uma lista [{"ano": 1910, "texto": "..."}] de acontecimentos confirmados pela pessoa,
mostrados na cronologia como «O mundo». Só usa a biblioteca padrão.
"""
import argparse
import html
import json
import re
import sys
from datetime import date

from gerar_arvore_html import avisar_mencoes, ler, possivelmente_vivo

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
         "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
GRAUS = {"orig": ("Provada", "a", "visto no assento original"), "prov": ("Provada", "a", "visto no assento original"),
         "prob": ("Provável", "b", "há indícios fortes, falta a prova final"),
         "indice": ("Só em índice", "c", "lido num índice ou transcrição, falta ver o assento"),
         "duv": ("Em dúvida", "d", "há sinais que se contradizem"),
         "hip": ("Hipótese", "d", "pista por provar")}
SEM_GRAU = ("Sem grau", "d", "ainda ninguém marcou que documento a sustenta")
PALAVRAS = [
    ("Assento", "O registo de um batismo, casamento ou óbito num livro."),
    ("Averbamento", "Nota acrescentada depois à margem de um assento."),
    ("Dispensa", "Licença da Igreja para casar entre parentes."),
    ("Exposto", "Criança abandonada à nascença e criada por uma instituição ou outra família."),
    ("Filho natural", "Nascido fora do casamento."),
    ("Pai incógnito", "O registo não diz quem é o pai."),
    ("Freguesia e sítio", "A paróquia e, dentro dela, o lugar onde se vivia."),
]


def e(x):
    return html.escape(str(x))


def campo(p, k):
    v = p.get(k)
    return v if isinstance(v, dict) else {}


def ano(valor):
    m = re.search(r"\d{4}", str((valor or {}).get("data", "")))
    return int(m.group()) if m else None


def dia(valor):
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str((valor or {}).get("data", "")))
    try:
        return date(*map(int, m.groups())) if m else None
    except ValueError:
        return None


def data_por_extenso(s):
    """'1781-03-02' -> 'a 2 de março de 1781'; '1781' -> 'em 1781'; 'c. 1781' -> 'por volta de 1781'."""
    s = str(s or "").strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})(?:-(\d{2}))?", s)
    if m and 1 <= int(m[2]) <= 12:
        mes = MESES[int(m[2]) - 1]
        return f"a {int(m[3])} de {mes} de {m[1]}" if m[3] else f"em {mes} de {m[1]}"
    m = re.fullmatch(r"(?:c\.|cerca de|~)\s*(\d{4}).*", s)
    if m:
        return f"por volta de {m[1]}"
    if s.startswith(("antes de ", "depois de ")):
        return s
    m = re.search(r"\d{4}", s)
    return f"em {m.group()}" if m else ""


def anos_de_vida(p):
    n, o = ano(campo(p, "nascimento")), ano(campo(p, "obito"))
    if n and o:
        return f"{n} - {o}"
    if n:
        return ("batismo em " if campo(p, "nascimento").get("tipo") == "batismo" else "nascimento em ") + str(n)
    return f"morte em {o}" if o else "sem datas"


def idade(nasc, quando):
    """Idade em anos só quando as duas datas são completas: com o ano apenas, erra-se por um."""
    a, b = dia(nasc), dia(quando)
    if not a or not b:
        return None
    n = b.year - a.year - ((b.month, b.day) < (a.month, a.day))
    return n if 0 <= n <= 120 else None


def geracoes(pessoas, raiz, maximo):
    """[[ids da geração 0], [geração 1], ...]; cada pessoa só na geração mais próxima."""
    vistos, atual, niveis = {raiz}, [raiz], [[raiz]]
    while atual and len(niveis) <= maximo:
        seguinte = []
        for pid in atual:
            for c in ("pai", "mae"):
                x = pessoas[pid].get(c)
                if x in pessoas and x not in vistos and pessoas[pid].get(f"certeza_{c}") != "refut":
                    vistos.add(x)
                    seguinte.append(x)
        if seguinte:
            niveis.append(seguinte)
        atual = seguinte
    return niveis


def graus(pessoas, niveis, visiveis):
    """Grau de cada pessoa = grau da ligação ao filho por onde se chegou a ela."""
    g = {}
    for nivel in niveis[:-1]:
        for pid in nivel:
            for c in ("pai", "mae"):
                x = pessoas[pid].get(c)
                if x in visiveis and x not in g:
                    g[x] = GRAUS.get(pessoas[pid].get(f"certeza_{c}"), SEM_GRAU)
    return g


def nome(p):
    return p.get("nome") or "Nome desconhecido"


def cartao(pid, p, g):
    grau = g.get(pid)
    selo = f'<span class="selo {grau[1]}">{grau[0]}</span>' if grau else ""
    return f'<div class="cartao" id="p-{e(pid)}"><b>{e(nome(p))}</b><small>{e(anos_de_vida(p))}</small>{selo}</div>'


def casamento_entre(a, b):
    """O casamento de a com b (dicionários das pessoas), ou None."""
    for c in a.get("casamento") or []:
        if isinstance(c, dict) and c.get("conjuge") == b.get("id"):
            return c
    for c in b.get("casamento") or []:
        if isinstance(c, dict) and c.get("conjuge") == a.get("id"):
            return c
    return None


def enumerar(nomes):
    return nomes[0] if len(nomes) == 1 else ", ".join(nomes[:-1]) + " e " + nomes[-1]


def casou(pid, pessoas):
    return bool(pessoas[pid].get("casamento")) or any(
        isinstance(c, dict) and c.get("conjuge") == pid for p in pessoas.values() for c in p.get("casamento") or [])


def frases(pid, pessoas, visiveis):
    p = pessoas[pid]
    f = p.get("sexo") == "F"
    out = []
    n, o = campo(p, "nascimento"), campo(p, "obito")
    if n.get("data") or n.get("local"):
        verbo = ("Batizada" if f else "Batizado") if n.get("tipo") == "batismo" else "Nasceu"
        partes = [verbo, data_por_extenso(n.get("data")), f"em {n['local']}" if n.get("local") else ""]
        out.append(" ".join(x for x in partes if x) + ".")
    if p.get("oficio"):
        out.append(f"Ofício: {p['oficio']}.")
    filhos = [q for q in visiveis if pid in (pessoas[q].get("pai"), pessoas[q].get("mae"))]
    if filhos:
        lista = enumerar([nome(pessoas[q]) for q in
                          sorted(filhos, key=lambda q: ano(campo(pessoas[q], "nascimento")) or 9999)])
        out.append(f"Na árvore, {'mãe' if f else 'pai'} de {lista}.")
    if o.get("data") or o.get("local"):
        d = data_por_extenso(o.get("data"))
        anos = idade(n, o)
        partes = ["Morreu", d, f"em {o['local']}" if o.get("local") else "",
                  f"com {anos} anos" if anos is not None and n.get("tipo") != "batismo" else ""]
        out.append(" ".join(x for x in partes if x) + ".")
    out += [str(c).rstrip(".") + "." for c in p.get("curiosidades") or [] if str(c).strip()]
    return out


def por_descobrir(pid, pessoas, g):
    p, falta = pessoas[pid], []
    if not campo(p, "nascimento").get("data"):
        falta.append("quando nasceu")
    if not campo(p, "obito"):
        falta.append("quando morreu")
    if not casou(pid, pessoas):
        falta.append("quando casou, se casou")
    if not p.get("pai"):
        falta.append("quem era o pai")
    if not p.get("mae"):
        falta.append("quem era a mãe")
    if g.get(pid) and g[pid][1] in ("c", "d"):
        falta.append(f"a prova desta ligação (agora: {g[pid][0].lower()})")
    return falta


def casais(nivel, abaixo, pessoas, visiveis):
    """Agrupa uma geração pelos casais (pai, mãe) da geração abaixo; quem sobra fica sozinho."""
    feitos, out = set(), []
    for filho in abaixo:
        par = [x for x in (pessoas[filho].get("pai"), pessoas[filho].get("mae"))
               if x in nivel and x in visiveis and x not in feitos]
        if par:
            feitos.update(par)
            out.append(par)
    return out


def cronologia(ids, pessoas, contexto):
    eventos = []
    for pid in ids:
        p = pessoas[pid]
        for k, verbo in (("nascimento", "Nasce"), ("obito", "Morre")):
            a = ano(campo(p, k))
            if a:
                if k == "nascimento" and campo(p, k).get("tipo") == "batismo":
                    verbo = "Batismo de"
                eventos.append((a, "Família", f"{verbo} {nome(p)}"))
        for c in p.get("casamento") or []:
            conj = pessoas.get(c.get("conjuge")) if isinstance(c, dict) else None
            a = ano(c) if isinstance(c, dict) else None
            if a and conj and (p.get("sexo") != "F" or c["conjuge"] not in ids):
                eventos.append((a, "Família", f"Casamento de {nome(p)} e {nome(conj)}"
                                if c["conjuge"] in ids else f"Casamento de {nome(p)}"))
    if eventos and contexto:
        ini, fim = min(x[0] for x in eventos), max(x[0] for x in eventos)
        eventos += [(c["ano"], "O mundo", c["texto"]) for c in contexto if ini <= c["ano"] <= fim]
    return sorted(set(eventos))


def terras(ids, pessoas):
    """[(lugar, quantas pessoas, primeiro ano, último ano)], da terra com mais gente para a com menos."""
    t = {}
    for pid in ids:
        p = pessoas[pid]
        casamentos = [c for c in p.get("casamento") or [] if isinstance(c, dict)]
        for ev in [campo(p, "nascimento"), campo(p, "obito"), *casamentos]:
            lugar = str(ev.get("local") or "").strip()
            if lugar:
                r = t.setdefault(lugar.casefold(), [lugar, set(), []])
                r[1].add(pid)
                if ano(ev):
                    r[2].append(ano(ev))
    return sorted(((n, len(g), min(a, default=None), max(a, default=None)) for n, g, a in t.values()),
                  key=lambda x: (-x[1], x[0].casefold()))


def arvore_html(pid, pessoas, visiveis, g, nivel, maximo, vistos):
    p = pessoas[pid]
    pais = [p.get(c) for c in ("pai", "mae") if p.get(c) in pessoas and p.get(f"certeza_{c}") != "refut"]
    proprio = cartao(pid, p, g).replace(f' id="p-{e(pid)}"', "") if pid in visiveis \
        else '<div class="cartao"><b>Pessoa viva</b></div>'
    if pid in vistos:
        return f'<li>{proprio}<small class="rep">já aparece acima (parentes que casaram)</small></li>'
    vistos.add(pid)
    filhos = "".join(arvore_html(x, pessoas, visiveis, g, nivel + 1, maximo, vistos) for x in pais) \
        if nivel < maximo else ""
    return f"<li>{proprio}{'<ul>' + filhos + '</ul>' if filhos else ''}</li>"


CSS = """
@page{size:A4;margin:16mm}
*{box-sizing:border-box}
body{font-family:Georgia,'Times New Roman',serif;color:#2b3631;max-width:178mm;margin:0 auto;padding:8mm 4mm;line-height:1.55;
     -webkit-print-color-adjust:exact;print-color-adjust:exact}
section{break-before:page;margin-bottom:14mm}section:first-child{break-before:auto}
h1,h2,h3{font-weight:400;color:#22382e;line-height:1.2;break-after:avoid}
h1{font-size:34pt;margin:0}h2{font-size:21pt;margin:0 0 5mm}h3{font-size:14pt;margin:6mm 0 2mm}
.capa{text-align:center;padding-top:70mm}.kick{letter-spacing:.14em;text-transform:uppercase;font-size:9pt;color:#9c5a3c}
.cartao{display:inline-block;border:1px solid #dfe2df;border-radius:6px;padding:2mm 4mm;margin:0 3mm 2mm 0;background:#fff;break-inside:avoid}
.cartao b{display:block;font-weight:600}.cartao small{display:block;color:#6d766f}
.selo{font-size:7.5pt;text-transform:uppercase;letter-spacing:.06em;border-radius:8px;padding:0 6px}
.a{background:#e0eae3}.b{background:#f4e9df}.c{background:#e3ecf5}.d{background:#efe4f2}
.casal{break-inside:avoid;border-top:1px solid #dcdfdc;padding-top:5mm;margin-top:6mm}
.falta{background:#f7f5f2;border-left:3px solid #9c5a3c;padding:2mm 4mm;font-size:10pt;break-inside:avoid}
.fontes{font-size:8.5pt;color:#6d766f}
table{border-collapse:collapse;width:100%;font-size:10pt}td{border-bottom:1px solid #e6e8e5;padding:1.5mm 2mm;vertical-align:top}
ul.arv,ul.arv ul{list-style:none;padding-left:7mm;margin:0;border-left:1px solid #c9ccc9}ul.arv{border:0;padding-left:0}
.rep{color:#888}
.arv .cartao{padding:.3mm 2.5mm;margin-bottom:1mm;font-size:9.5pt}.arv .cartao b,.arv .cartao small{display:inline;margin-right:2mm}
@media screen{section{border-bottom:1px solid #e6e8e5;padding-bottom:10mm}}
"""


def gerar(pessoas, raiz, titulo, maximo=5, so_falecidos=True, contexto=None):
    niveis = geracoes(pessoas, raiz, maximo)
    todos = [x for n in niveis for x in n]
    visiveis = {x for x in todos if not (so_falecidos and possivelmente_vivo(pessoas[x], pessoas))}
    g = graus(pessoas, niveis, visiveis)
    if all(v == SEM_GRAU for v in g.values()):  # árvore importada: um aviso único em vez de um selo por pessoa
        g = {}
    anos = [a for x in visiveis for k in ("nascimento", "obito") if (a := ano(campo(pessoas[x], k)))]
    s = [f'<section class="capa"><div class="kick">Livro de família</div><h1>{e(titulo)}</h1>'
         f'<p>{f"{min(anos)} - {max(anos)}" if anos else ""}</p></section>']
    usados = sorted({v for v in g.values()}, key=lambda v: v[1])
    if usados:
        explicacao = ("<p>Cada pessoa tem um selo que diz quão segura é a ligação dela à geração seguinte. "
                      "O que ainda não se sabe está escrito, em vez de adivinhado.</p><table>"
                      + "".join(f'<tr><td><span class="selo {v[1]}">{v[0]}</span></td><td>{v[2]}</td></tr>' for v in usados)
                      + "</table>")
    else:
        explicacao = ("<p>Esta árvore ainda não diz que documento sustenta cada ligação. Lê-as como por confirmar: "
                      "nomes iguais não chegam para provar um parentesco.</p>")
    s.append(f"<section><h2>Como ler este livro</h2>{explicacao}</section>")
    pais_raiz = [pessoas[raiz].get(c) for c in ("pai", "mae") if pessoas[raiz].get(c) in pessoas]
    for x in pais_raiz or [raiz]:
        lado = "Pelo lado do pai" if x == pessoas[raiz].get("pai") else "Pelo lado da mãe" \
            if x == pessoas[raiz].get("mae") else "A árvore"
        if not any(y in visiveis for nivel in geracoes(pessoas, x, maximo - 1) for y in nivel):
            continue  # um lado só com pessoas vivas não dá uma página
        s.append(f'<section><h2>{lado}</h2><ul class="arv">'
                 f'{arvore_html(x, pessoas, visiveis, g, 1, maximo, set())}</ul></section>')
    for n in range(1, len(niveis)):
        ids = [x for x in niveis[n] if x in visiveis]
        if not ids:
            continue
        bloco = [f'<section><div class="kick">Capítulo</div><h2>{n + 1}.ª geração</h2>']
        linha = cronologia(ids, pessoas, contexto or [])
        if linha:
            bloco.append("<table>" + "".join(f"<tr><td><b>{a}</b></td><td>{e(k)}</td><td>{e(t)}</td></tr>"
                                             for a, k, t in linha) + "</table>")
        for par in casais(niveis[n], niveis[n - 1], pessoas, visiveis):
            bloco.append('<div class="casal"><h3>' + " e ".join(e(nome(pessoas[x])) for x in par) + "</h3>"
                         + "".join(cartao(x, pessoas[x], g) for x in par))
            if len(par) == 2:
                c = casamento_entre(pessoas[par[0]], pessoas[par[1]])
                if c and (c.get("data") or c.get("local")):
                    partes = ["Casaram", data_por_extenso(c.get("data")),
                              f"em {c['local']}" if c.get("local") else ""]
                    idades = [(nome(pessoas[x]).split()[0], idade(campo(pessoas[x], "nascimento"), c)) for x in par
                              if campo(pessoas[x], "nascimento").get("tipo") != "batismo"]
                    bloco.append(f"<p>{e(' '.join(y for y in partes if y))}."
                                 + "".join(f" {e(q)} tinha {i} anos." for q, i in idades if i is not None) + "</p>")
            for x in par:
                texto = frases(x, pessoas, visiveis)
                if texto:
                    bloco.append(f"<p><b>{e(nome(pessoas[x]))}.</b> {e(' '.join(texto))}</p>")
                falta = por_descobrir(x, pessoas, g)
                if falta:
                    bloco.append(f'<div class="falta">Ainda por descobrir sobre {e(nome(pessoas[x]))}: '
                                 f'{e(", ".join(falta))}.</div>')
                fontes = list(dict.fromkeys(str(f["fonte"]) for f in pessoas[x].get("factos") or []
                                            if isinstance(f, dict) and f.get("fonte")))
                if fontes:
                    bloco.append(f'<p class="fontes">Fontes ({e(nome(pessoas[x]).split()[0])}): {e("; ".join(fontes))}</p>')
            bloco.append("</div>")
        s.append("".join(bloco) + "</section>")
    lugares = terras(sorted(visiveis - {raiz}), pessoas)
    if lugares:
        s.append('<section><h2>Terras da família</h2><table>' + "".join(
            f"<tr><td><b>{e(n)}</b></td><td>{q} {'pessoa' if q == 1 else 'pessoas'}</td>"
            f"<td>{'' if a is None else a if a == b else f'{a} a {b}'}</td></tr>" for n, q, a, b in lugares)
            + "</table></section>")
    s.append('<section><h2>Palavras antigas</h2><table>'
             + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in PALAVRAS) + "</table></section>")
    indice = sorted((x for x in visiveis if x != raiz), key=lambda x: nome(pessoas[x]).casefold())
    geracao = {x: i for i, n in enumerate(niveis) for x in n}
    s.append('<section><h2>Índice de nomes</h2><table>' + "".join(
        f'<tr><td><a href="#p-{e(x)}">{e(nome(pessoas[x]))}</a></td><td>{e(anos_de_vida(pessoas[x]))}</td>'
        f"<td>{geracao[x] + 1}.ª geração</td></tr>" for x in indice) + "</table></section>")
    return (f'<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f"<title>{e(titulo)}</title><style>{CSS}</style><body>{''.join(s)}</body></html>"), len(visiveis), len(todos)


def main():
    ap = argparse.ArgumentParser(description="Gera o livro de família em HTML, pronto a imprimir.")
    ap.add_argument("arvore")
    ap.add_argument("saida")
    ap.add_argument("--raiz", required=True)
    ap.add_argument("--geracoes", type=int, default=5, help="quantas gerações acima da pessoa de partida")
    ap.add_argument("--titulo", default="A nossa família")
    ap.add_argument("--contexto", help='JSON: [{"ano": 1910, "texto": "..."}]')
    ap.add_argument("--incluir-vivos", action="store_true")
    a = ap.parse_args()
    pessoas = ler(a.arvore)
    if a.raiz not in pessoas:
        sys.exit(f"Não há ninguém com o id {a.raiz}.")
    contexto = []
    if a.contexto:
        try:
            with open(a.contexto, encoding="utf-8-sig") as f:
                contexto = [{"ano": int(c["ano"]), "texto": str(c["texto"])} for c in json.load(f)]
        except (OSError, ValueError, KeyError, TypeError):
            sys.exit(f'Não consegui ler {a.contexto}: tem de ser uma lista [{{"ano": 1910, "texto": "..."}}].')
    pagina, incluidas, total = gerar(pessoas, a.raiz, a.titulo, max(1, a.geracoes), not a.incluir_vivos, contexto)
    with open(a.saida, "w", encoding="utf-8") as f:
        f.write(pagina)
    print(f"Livro escrito: {a.saida} ({incluidas} pessoas). Abre no navegador e imprime para PDF.")
    if total > incluidas:
        print(f"{total - incluidas} pessoa(s) possivelmente viva(s) ficaram de fora. Para uso só teu, junta --incluir-vivos.")
    if not a.incluir_vivos:
        avisar_mencoes(pessoas, {x for x, p in pessoas.items() if possivelmente_vivo(p, pessoas)})
    print("Antes de partilhar, lê o livro inteiro: as curiosidades e fontes de falecidos podem citar vivos.")


if __name__ == "__main__":
    main()
