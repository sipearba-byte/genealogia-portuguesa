#!/usr/bin/env python3
"""Mapa dos lugares dos antepassados: onde nasceram, casaram e morreram.

Uso: gerar_mapa.py arvore.json mapa.html --raiz <id> [--lugares lugares.json]

Na primeira vez cria lugares.json com os nomes dos lugares e «null». Preenche cada um com
[latitude, longitude], à mão ou com a ajuda do assistente (confirma no arquivo qual é a freguesia,
porque há nomes repetidos), e corre outra vez. Quem pode estar vivo fica de fora.
O mapa de fundo precisa de internet (OpenStreetMap); a tabela lê-se sem ela.
"""
import argparse
import html
import json
import os
import re

from gerar_arvore_html import ler, possivelmente_vivo

INCERTO = {"hip", "duv"}


def lugares_dos_antepassados(pessoas, raiz):
    """{lugar: [«Nome (nasceu 1850)», ...]} só dos antepassados diretos já falecidos."""
    if raiz not in pessoas:
        raise SystemExit(f"Não encontro a pessoa {raiz} na árvore.")
    lugares, vistos, fila = {}, set(), [(raiz, False)]
    while fila:
        pid, incerto = fila.pop(0)
        for campo in ("pai", "mae"):
            x = pessoas[pid].get(campo)
            certeza = pessoas[pid].get(f"certeza_{campo}")
            if x in pessoas and certeza != "refut" and x not in vistos:
                vistos.add(x)
                fila.append((x, incerto or certeza in INCERTO))
        p = pessoas[pid]
        if pid == raiz or possivelmente_vivo(p, pessoas):
            continue
        factos = [("nasceu", p.get("nascimento")), ("morreu", p.get("obito")),
                  *[("casou", c) for c in p.get("casamento", [])]]
        for verbo, f in factos:
            if not isinstance(f, dict) or not f.get("local"):
                continue
            achado = re.search(r"\d{4}", str(f.get("data", "")))
            ano = achado.group() if achado else ""
            frase = f"{p.get('nome', '?')} ({verbo}{' ' + ano if ano else ''}{', ligação por confirmar' if incerto else ''})"
            lugares.setdefault(str(f["local"]), []).append(frase)
    return lugares


def coordenadas(lugares, caminho):
    """Lê o que já está preenchido e acrescenta os lugares novos com null, sem apagar nada."""
    conhecidos = {}
    if caminho and os.path.exists(caminho):
        try:
            with open(caminho, encoding="utf-8-sig") as f:
                conhecidos = json.load(f)
        except json.JSONDecodeError as erro:
            raise SystemExit(f"{caminho} não é JSON válido: linha {erro.lineno}.")
    if caminho:
        tudo = {**conhecidos, **{nome: conhecidos.get(nome) for nome in lugares}}
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(tudo, f, ensure_ascii=False, indent=1)
    bons = {}
    for nome in lugares:
        # «Sítio da Serra, Estreito» sem coordenada própria usa a de «Estreito»
        c = conhecidos.get(nome) or conhecidos.get(nome.rsplit(", ", 1)[-1])
        if (isinstance(c, list) and len(c) == 2 and all(isinstance(v, (int, float)) for v in c)
                and -90 <= c[0] <= 90 and -180 <= c[1] <= 180):
            bons[nome] = c
    return bons


def gerar(lugares, coords):
    ordem = sorted(lugares, key=lambda n: (-len(lugares[n]), n))
    juntos = {}  # um só círculo por coordenada
    for n in ordem:
        if n in coords:
            juntos.setdefault(tuple(coords[n]), []).append(n)
    pontos = [{"c": list(c), "n": sum(len(lugares[n]) for n in nomes),
               "t": "".join("<b>" + html.escape(n) + "</b><br>" + "<br>".join(map(html.escape, lugares[n])) + "<br>"
                            for n in nomes)}
              for c, nomes in juntos.items()]
    linhas = "".join(
        f"<tr><td>{html.escape(n)}</td><td>{len(lugares[n])}</td>"
        f"<td>{'sim' if n in coords else 'falta a coordenada'}</td></tr>" for n in ordem)
    dados = json.dumps(pontos, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="pt"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Os lugares da família</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>body{{font-family:Georgia,serif;margin:0;background:#f7f2e8}}#mapa{{height:70vh}}
h1,table,p{{margin:12px}}td,th{{padding:3px 10px;text-align:left}}</style></head><body>
<h1>Os lugares da família</h1><div id="mapa"></div>
<p>Cada círculo é um lugar; quanto maior, mais factos há lá. Carrega para ver quem.</p>
<table><tr><th>Lugar</th><th>Factos</th><th>No mapa</th></tr>{linhas}</table>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const P={dados};
if(window.L&&P.length){{
const m=L.map('mapa');
L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{attribution:'&copy; OpenStreetMap'}}).addTo(m);
for(const p of P)L.circleMarker(p.c,{{radius:6+3*Math.sqrt(p.n),color:'#8a3b12'}}).bindPopup(p.t,{{maxHeight:240}}).addTo(m);
m.fitBounds(P.map(p=>p.c),{{padding:[30,30],maxZoom:13}});
}}else document.getElementById('mapa').style.display='none';
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arvore")
    ap.add_argument("saida")
    ap.add_argument("--raiz", required=True)
    ap.add_argument("--lugares", default="lugares.json")
    a = ap.parse_args()
    if os.path.abspath(a.saida) in (os.path.abspath(a.arvore), os.path.abspath(a.lugares)):
        ap.error("A saída não pode ter o nome de um ficheiro de entrada.")
    if os.path.abspath(a.lugares) == os.path.abspath(a.arvore):
        ap.error("O ficheiro de lugares não pode ser a árvore.")
    lugares = lugares_dos_antepassados(ler(a.arvore), a.raiz)
    coords = coordenadas(lugares, a.lugares)
    with open(a.saida, "w", encoding="utf-8") as f:
        f.write(gerar(lugares, coords))
    print(f"Mapa escrito em {a.saida}: {len(coords)} de {len(lugares)} lugares com coordenadas.")
    if len(coords) < len(lugares):
        print(f"Preenche em {a.lugares}: " + "; ".join(sorted(set(lugares) - set(coords))[:20]))


if __name__ == "__main__":
    main()
