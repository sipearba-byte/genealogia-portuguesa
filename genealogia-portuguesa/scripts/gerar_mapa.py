#!/usr/bin/env python3
"""Mapa dos lugares dos antepassados: onde nasceram, casaram e morreram.

Uso: gerar_mapa.py arvore.json mapa.html --raiz <id> [--lugares lugares.json]

Na primeira vez cria lugares.json com os nomes dos lugares e «null». Preenche cada um com
[latitude, longitude], à mão ou com a ajuda do assistente (confirma no arquivo qual é a freguesia,
porque há nomes repetidos), e corre outra vez. Quem pode estar vivo fica de fora.
O mapa é um só ficheiro e abre sem internet (contornos de contornos.json, Natural Earth).
"""
import argparse
import html
import json
import os
import re

from gerar_arvore_html import ler, possivelmente_vivo

INCERTO = {"hip", "duv"}


# Tudo dentro do ficheiro: abre sem internet e em pré-visualizações que bloqueiam pedidos de fora.
MODELO = '''<!doctype html>
<html lang="pt"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Os lugares da família</title>
<style>body{font-family:Georgia,serif;margin:0;background:#f7f2e8;color:#3a2a1a}
#caixa{position:relative}svg{display:block;width:100%;height:72vh;background:#cfe0ea;touch-action:none;cursor:grab}
.terra{fill:#e6e0d0;stroke:#b3a88e;stroke-width:1;vector-effect:non-scaling-stroke}
.pt{fill:#fbf3dc;stroke:#8a7650}.cidade{fill:#6d6455;font-style:italic}
circle{fill:#b4531f;fill-opacity:.75;stroke:#fff;cursor:pointer;vector-effect:non-scaling-stroke}
text{paint-order:stroke;stroke:#fff;stroke-linejoin:round;pointer-events:none;fill:#2b1b0e}
#botoes{display:flex;flex-wrap:wrap;gap:8px;margin:12px}button{font:inherit;padding:6px 14px;border:1px solid #8a3b12;border-radius:20px;background:#fff;color:#8a3b12;cursor:pointer}
#quem{position:absolute;top:10px;right:10px;width:min(340px,80%);max-height:90%;overflow:auto;background:#fffdf8;border-radius:10px;box-shadow:0 2px 12px #0004;padding:0 14px 8px;display:none}
h1,table,p.nota{margin:12px}#tempo{display:flex;gap:10px;align-items:center;margin:0 12px 12px}#tempo input{flex:1;max-width:480px;accent-color:#8a3b12}h3{margin:10px 0 4px;font-size:1rem}td,th{padding:3px 10px;text-align:left}</style></head><body>
<h1>Os lugares da família</h1>
<div id="botoes"></div>
<div id="tempo"><button id="andar">▶ Ver no tempo</button><input id="ano" type="range" step="5"><b id="ate"></b></div>
<div id="caixa"><svg id="mapa" preserveAspectRatio="xMidYMid meet"></svg><div id="quem"></div></div>
<p class="nota">Arrasta para andar, usa a roda ou os botões + e − para aproximar, carrega num círculo para ver quem.
Círculos próximos juntam-se e separam-se ao aproximar. Contornos: Natural Earth.</p>
<table><tr><th>Lugar</th><th>Factos</th><th>No mapa</th></tr>__LINHAS__</table>
<script>
const P=__PONTOS__, C=__CONTORNOS__, K=0.8, svg=document.getElementById('mapa'), quem=document.getElementById('quem');
const NS='http://www.w3.org/2000/svg';
const novo=(nome,atr,pai)=>{const x=document.createElementNS(NS,nome);for(const a in atr)x.setAttribute(a,atr[a]);pai.appendChild(x);return x};
const fundo=novo('g',{},svg), frente=novo('g',{},svg);
for(const [aneis,classe] of [[C.mundo,'terra'],[C.vizinhos,'terra'],[C.pt,'terra pt']])for(const r of aneis)novo('path',{d:'M'+r.map(p=>(p[0]*K).toFixed(3)+' '+(-p[1]).toFixed(3)).join('L')+'Z',class:classe},fundo);
// cidades de referência para a pessoa se orientar
const CIDADES=[['Lisboa',38.72,-9.14],['Porto',41.15,-8.61],['Braga',41.55,-8.42],['Bragança',41.81,-6.76],['Vila Real',41.30,-7.74],['Viseu',40.66,-7.91],['Aveiro',40.64,-8.65],['Guarda',40.54,-7.27],['Coimbra',40.21,-8.43],['Leiria',39.74,-8.81],['Castelo Branco',39.82,-7.49],['Santarém',39.24,-8.69],['Portalegre',39.29,-7.43],['Setúbal',38.52,-8.89],['Évora',38.57,-7.91],['Beja',38.02,-7.86],['Faro',37.02,-7.93],['Funchal',32.65,-16.91],['Santana',32.80,-16.88],['Calheta',32.72,-17.18],['Ponta Delgada',37.74,-25.67],['Angra do Heroísmo',38.66,-27.22],['Horta',38.53,-28.63]];
let v={x:0,y:0,l:1};  // centro e largura da vista, em graus
const escala=()=>{const r=svg.getBoundingClientRect();return {r,px:v.l/r.width}};
function desenhar(){
 document.getElementById("ate").textContent=+barra.value>=+barra.max?"todos os anos":"até "+barra.value;
 const {r,px}=escala(), alt=r.height*px;
 svg.setAttribute('viewBox',[v.x-v.l/2,v.y-alt/2,v.l,alt].join(' '));
 frente.textContent='';
 const grupos=[];
 // com a barra do tempo, cada lugar só conta o que já tinha acontecido até esse ano
 const ate=+barra.value, todos=ate>=+barra.max;
 const vivos=todos?P:P.map(p=>({...p,n:p.anos.filter(a=>a<=ate).length})).filter(p=>p.n);
 for(const p of [...vivos].sort((a,b)=>b.n-a.n)){
  const x=p.c[1]*K,y=-p.c[0];
  const g=grupos.find(g=>Math.hypot(g.x-x,g.y-y)<22*px);
  if(g){g.n+=p.n;g.t+=p.t}else grupos.push({x,y,n:p.n,t:p.t,nome:p.nome});
 }
 const caixas=[];
 if(v.l<14)for(const [nome,lat,lon] of CIDADES){
  const x=lon*K,y=-lat,w=nome.length*7*px,b=[x,y-12*px,x+w+6*px,y+4*px];
  if(caixas.some(o=>b[0]<o[2]&&b[2]>o[0]&&b[1]<o[3]&&b[3]>o[1])||grupos.some(g=>Math.hypot(g.x-x,g.y-y)<30*px))continue;
  caixas.push(b);
  novo('text',{x,y,class:'cidade','font-size':12*px,'stroke-width':3*px},frente).textContent='· '+nome;
 }
 for(const g of grupos){const m=Math.min(6+1.6*Math.sqrt(g.n),22)*px*.8;caixas.push([g.x-m,g.y-m,g.x+m,g.y+m])}
 for(const g of grupos){
  const raio=Math.min(6+1.6*Math.sqrt(g.n),22);
  const c=novo('circle',{cx:g.x,cy:g.y,r:raio*px},frente);
  c.addEventListener('click',()=>{quem.innerHTML='<p><button>fechar</button></p>'+g.t;quem.style.display='block';quem.querySelector('button').onclick=()=>quem.style.display='none'});
  const nome=g.nome.split(',')[0]+' ('+g.n+')', w=nome.length*7*px, h=16*px;
  for(const [dx,dy] of [[raio*px+3*px,5*px],[-raio*px-3*px-w,5*px],[-w/2,-raio*px-5*px],[-w/2,raio*px+15*px]]){
   const b=[g.x+dx,g.y+dy-h*.8,g.x+dx+w,g.y+dy+h*.2];
   if(caixas.some(o=>b[0]<o[2]&&b[2]>o[0]&&b[1]<o[3]&&b[3]>o[1]))continue;
   caixas.push(b);
   novo('text',{x:g.x+dx,y:g.y+dy,'font-size':13*px,'stroke-width':3*px},frente).textContent=nome;break;
  }
 }
}
const barra=document.getElementById('ano'), andar=document.getElementById('andar'), ANOS=P.flatMap(p=>p.anos);
let relogio=null;
if(ANOS.length){barra.min=Math.floor(Math.min(...ANOS)/5)*5;barra.max=Math.ceil(Math.max(...ANOS)/5)*5;barra.value=barra.max}
else document.getElementById('tempo').hidden=true;
const parar=()=>{clearInterval(relogio);relogio=null;andar.textContent='▶ Ver no tempo'};
barra.oninput=()=>{parar();desenhar()};
andar.onclick=()=>{if(relogio)return parar();if(+barra.value>=+barra.max)barra.value=barra.min;andar.textContent='❚❚ Parar';desenhar();
 relogio=setInterval(()=>{barra.value=+barra.value+5;desenhar();if(+barra.value>=+barra.max)parar()},450)};
function ver(lon1,lat1,lon2,lat2){
 const r=svg.getBoundingClientRect();
 v={x:(lon1+lon2)/2*K,y:-(lat1+lat2)/2,l:Math.max((lon2-lon1)*K,(lat2-lat1)*r.width/r.height)};desenhar();
}
function familia(){
 if(!P.length)return ver(-9.7,36.9,-6.1,42.2);
 // enquadra onde estão 98% dos factos: um emigrante isolado não encolhe o resto (está no «Mundo»)
 const total=P.reduce((s,p)=>s+p.n,0);
 const limites=i=>{const o=[...P].sort((a,b)=>a.c[i]-b.c[i]);let soma=0,min=null,max=null;
  for(const p of o){soma+=p.n;if(min===null&&soma>=total*.01)min=p.c[i];if(max===null&&soma>=total*.99)max=p.c[i]}return [min,max]};
 const [a1,a2]=limites(0),[o1,o2]=limites(1), m=Math.max(.04,(o2-o1)*.15);
 ver(o1-m,a1-m,o2+m,a2+m);
}
const zoom=f=>{v.l=Math.min(320,Math.max(.03,v.l*f));desenhar()};
for(const [nome,faz] of [['A família',familia],['Madeira',()=>ver(-17.3,32.6,-16.6,32.9)],['Continente',()=>ver(-9.7,36.9,-6.1,42.2)],
 ['Açores',()=>ver(-31.4,36.8,-24.9,39.8)],['Mundo',()=>ver(-130,-45,60,65)],['+',()=>zoom(.6)],['−',()=>zoom(1.7)]]){
 const b=document.createElement('button');b.textContent=nome;b.onclick=faz;document.getElementById('botoes').appendChild(b);
}
svg.addEventListener('wheel',ev=>{ev.preventDefault();zoom(ev.deltaY>0?1.25:.8)},{passive:false});
let de=null;
svg.addEventListener('pointerdown',ev=>{if(ev.target.tagName!=='circle'){de=[ev.clientX,ev.clientY];svg.setPointerCapture(ev.pointerId)}});
svg.addEventListener('pointermove',ev=>{if(!de)return;const {px}=escala();v.x-=(ev.clientX-de[0])*px;v.y-=(ev.clientY-de[1])*px;de=[ev.clientX,ev.clientY];desenhar()});
svg.addEventListener('pointerup',()=>de=null);
addEventListener('resize',desenhar);
familia();
</script></body></html>'''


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
    juntos = {}  # um só ponto por coordenada
    for n in ordem:
        if n in coords:
            juntos.setdefault(tuple(coords[n]), []).append(n)
    pontos = [{"c": list(c), "n": sum(len(lugares[n]) for n in nomes), "nome": nomes[0],
               "anos": [int(a) for n in nomes for f in lugares[n] for a in re.findall(r"\((?:nasceu|morreu|casou) (\d{4})", f)],
               "t": "".join("<h3>" + html.escape(n) + "</h3><p>" + "<br>".join(map(html.escape, lugares[n])) + "</p>"
                            for n in nomes)}
              for c, nomes in juntos.items()]
    linhas = "".join(
        f"<tr><td>{html.escape(n)}</td><td>{len(lugares[n])}</td>"
        f"<td>{'sim' if n in coords else 'falta a coordenada'}</td></tr>" for n in ordem)
    dados = json.dumps(pontos, ensure_ascii=False).replace("<", "\\u003c")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "contornos.json"), encoding="utf-8") as f:
        contornos = f.read()
    return MODELO.replace("__LINHAS__", linhas).replace("__CONTORNOS__", contornos).replace("__PONTOS__", dados)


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
