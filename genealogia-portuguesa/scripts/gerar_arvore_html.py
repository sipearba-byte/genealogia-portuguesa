#!/usr/bin/env python3
"""Gera uma árvore genealógica interativa (uma página HTML, funciona sem internet).

Uso:
  python gerar_arvore_html.py arvore.json arvore.html --raiz <id> [--titulo "..."] [--incluir-vivos]

Na página: a árvore de cima para baixo (a pessoa-raiz no topo, os pais por baixo, depois os
avós, e assim até onde o registo chega), com uma etiqueta por geração. Carregar numa pessoa abre
um painel com datas, lugares, ofício, curiosidades, grau de certeza e fontes. Há também uma
«Ficha» para navegar pai a pai/filho a filho, e pesquisa por nome.

Por defeito esconde os dados de quem pode estar vivo (sem óbito e nascido há menos de 100 anos, ou
sem datas e sem filho nascido há mais de 100 anos): aparece só "Pessoa viva". Os identificadores
são substituídos por códigos neutros. --incluir-vivos desliga a proteção.
Ligações com certeza 'refut' (refutadas) não são desenhadas.
Só usa a biblioteca padrão.
"""
import argparse
import datetime
import html
import json
import re

CERTEZA = {
    "orig": ["Provada no original", "#2e7d32"],
    "prov": ["Provada", "#2e7d32"],
    "indice": ["Só em índice", "#1565c0"],
    "prob": ["Provável", "#f9a825"],
    "hip": ["Hipótese", "#8e24aa"],
    "duv": ["Em dúvida", "#e65100"],
}


def ler(caminho):
    """Lê o ficheiro de pessoas; cada erro comum vira uma frase em vez de um rasto de Python."""
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            dados = json.load(f)
    except FileNotFoundError:
        raise SystemExit(f"Não encontro o ficheiro {caminho}.")
    except json.JSONDecodeError as e:
        raise SystemExit(f"O ficheiro não é JSON válido: linha {e.lineno}, coluna {e.colno} "
                         "(muitas vezes uma vírgula a mais antes de «}» ou «]»).")
    if isinstance(dados, dict):
        dados = dados.get("pessoas")
    if not isinstance(dados, list):
        raise SystemExit('O ficheiro tem de ser uma lista de pessoas ou {"pessoas": [...]}; cada pessoa com "id".')
    return indexar(dados)


def _como_lista(valor, chave_do_texto):
    """'1900' ou {...} onde se esperava uma lista passam a lista com um elemento."""
    if not valor:
        return []
    return [{chave_do_texto: str(v)} if isinstance(v, (str, int)) else v
            for v in (valor if isinstance(valor, list) else [valor])]


def indexar(dados):
    """{id: pessoa}. Recusa ids repetidos (um apagava o outro em silêncio) e aceita datas escritas só como texto."""
    pessoas = {}
    for n, p in enumerate(dados, 1):
        if not isinstance(p, dict) or p.get("id") in (None, ""):
            raise SystemExit(f'A pessoa n.º {n} do ficheiro não tem "id".')
        for campo in [c for c, v in p.items() if v is None]:  # "nome": null conta como não haver
            del p[campo]
        if p["id"] in pessoas:
            raise SystemExit(f"id repetido: {p['id']}. Cada pessoa precisa de um id só seu.")
        for campo in ("nascimento", "obito"):
            if isinstance(p.get(campo), (str, int)) and not isinstance(p.get(campo), bool):
                p[campo] = {"data": str(p[campo])}
        for campo, chave in (("casamento", "data"), ("factos", "texto")):
            if campo in p:
                p[campo] = _como_lista(p[campo], chave)
        _numa_linha(p, "nome")
        for registo in [p.get("nascimento"), p.get("obito"), *p.get("casamento", [])]:
            if isinstance(registo, dict):
                _numa_linha(registo, "local")
        pessoas[p["id"]] = p
    volta = _procurar_volta(pessoas)
    if volta:
        raise SystemExit(f"Há uma volta na árvore: {' → '.join(map(str, volta))}. Ninguém é antepassado de si próprio; "
                         "uma destas ligações está trocada (muitas vezes pai e filho com o mesmo nome).")
    return pessoas


def _numa_linha(registo, campo):  # uma quebra de linha num nome ou lugar estraga o GEDCOM
    if isinstance(registo.get(campo), str):
        registo[campo] = " ".join(registo[campo].split())


def _pais(pessoas, pid):
    p = pessoas[pid]
    return [p[c] for c in ("pai", "mae") if p.get(c) in pessoas and p.get(f"certeza_{c}") != "refut"]


def _procurar_volta(pessoas):
    """A primeira cadeia filho → pai que regressa ao ponto de partida, ou None. Sem recursão: há árvores fundas."""
    feitos = set()
    for inicio in pessoas:
        if inicio in feitos:
            continue
        caminho, no_caminho, pilha = [inicio], {inicio}, [iter(_pais(pessoas, inicio))]
        while pilha:
            seguinte = next(pilha[-1], None)
            if seguinte is None:
                pilha.pop()
                feitos.add(caminho[-1])
                no_caminho.discard(caminho.pop())
            elif seguinte in no_caminho:
                return caminho[caminho.index(seguinte):] + [seguinte]
            elif seguinte not in feitos:
                caminho.append(seguinte)
                no_caminho.add(seguinte)
                pilha.append(iter(_pais(pessoas, seguinte)))
    return None


_SEM_TETO = re.compile(r"depois|ap[oó]s|\bpost|a seguir|a partir|desde|\baft\b", re.I)


def _ano_mais_tardio(texto):
    """O ano mais recente que a data permite, para proteger vivos; None se não há limite
    («depois de 1920») ou não há ano. «Década de 1920» vale 1929; «1910 ou 1930» vale 1930."""
    s = str(texto or "")
    if _SEM_TETO.search(s):
        return None
    anos = [int(a) for a in re.findall(r"\d{4}", s)]
    anos += [int(a[:2] + b) for a, b in re.findall(r"(\d{4})\s*(?:-|/|a|e|ou)\s*(\d{2})(?![-\d])", s)]
    if not anos:
        return None
    return max(anos) + (9 if re.search(r"d[eé]cada|\d{3}0s\b", s, re.I) else 0)


def _ano(p):
    return _ano_mais_tardio((p.get("nascimento") or {}).get("data", ""))


def _anos_de(v):
    return _ano_mais_tardio((v or {}).get("data", "") if isinstance(v, dict) else v)


def _prova_de_morte_pela_idade(p, pessoas, hoje):
    """Datas à volta que só deixam uma leitura: a pessoa teria hoje mais de 100 anos."""
    for c in p.get("casamento") or []:  # casou há 90 anos ou mais
        a = _anos_de(c)
        if a is not None and hoje - a >= 90:
            return True
    for ref in (p.get("pai"), p.get("mae")):  # um dos pais nasceu há 170 anos ou mais
        a = _ano((pessoas or {}).get(ref) or {})
        if a is not None and hoje - a >= 170:
            return True
    return False


_DIZ_VIVO = re.compile(r"\bviv(?:[oae]s?|ia[m]?|endo)\b|sem\s+(?:data\s+de\s+)?[oó]bito|"
                       r"n[aã]o\s+(?:faleceu|morreu|encontrad|achad)|por\s+(?:encontrar|procurar)", re.I)
_DIZ_MORTO = re.compile(r"falec|morreu|morrid|enterr|sepult|\bmort[oa]\b|defunt|†", re.I)


def _prova_de_obito(obito):
    """O campo do óbito diz mesmo que a pessoa morreu? «Desconhecido», «não sei» ou campos vazios não dizem."""
    if isinstance(obito, dict):
        if _DIZ_VIVO.search(" ".join(str(v) for v in obito.values() if v)):
            return False
        data = obito.get("data")
        if not data:  # só o lugar (da morte ou do enterro) também serve
            return bool(str(obito.get("local") or "").strip())
        obito = data
    if obito is None or obito is False:
        return False
    if obito is True:
        return True
    s = str(obito).strip()
    negado = re.search(r"n[aã]o\s+(?:faleceu|morreu)|sem\s+(?:data\s+de\s+)?[oó]bito", s, re.I)
    if negado:
        return False
    if _DIZ_MORTO.search(s):
        return True
    if _DIZ_VIVO.search(s):
        return False
    return s == "?" or bool(re.search(r"\d{4}", s))


TEXTOS = ("notas", "curiosidades", "factos", "casamento", "oficio", "sitio", "porque_pai", "porque_mae")


def _formas(p):
    partes = str(p.get("nome", "")).split()
    return {" ".join(partes).lower(), f"{partes[0]} {partes[-1]}".lower()} if len(partes) > 1 else set()


def _padrao(nomes):
    return re.compile(r"\b(?:%s)\b" % "|".join(map(re.escape, sorted(set(nomes), key=len, reverse=True))))


def mencoes_de_vivos(pessoas, ocultos):
    """(falecido, vivo) sempre que um texto de um falecido traz o nome de alguém que ficou oculto."""
    nomes = {pid: f for pid in ocultos if (f := _formas(pessoas[pid]))}

    def textos(v):
        if isinstance(v, str):
            yield v
        elif isinstance(v, dict):
            for x in v.values():
                yield from textos(x)
        elif isinstance(v, list):
            for x in v:
                yield from textos(x)

    achados = []
    if not nomes:
        return achados
    algum = _padrao(n for formas in nomes.values() for n in formas)
    padroes = {vivo: _padrao(formas) for vivo, formas in nomes.items()}
    for pid, p in pessoas.items():
        if pid in ocultos:
            continue
        campos = [p.get(c) for c in TEXTOS]
        corpo = " ".join(" ".join(textos(campos)).split()).lower()
        if not corpo or not algum.search(corpo):
            continue
        for vivo, padrao in padroes.items():
            if padrao.search(corpo):
                achados.append((p.get("nome", pid), pessoas[vivo].get("nome", vivo)))
    return achados


def sem_mencoes(pessoas, ocultos):
    """Cópia para partilhar: dos textos dos falecidos sai cada frase que traz o nome de um vivo. Avisa o que tirou."""
    achados = mencoes_de_vivos(pessoas, ocultos)
    if not achados:
        return pessoas
    out = dict(pessoas)
    for morto, vivo in achados:
        print(f"AVISO: o texto de {morto} fala de {vivo}, que pode estar vivo. Tirei essa parte da versão partilhada.")
    nomes = [n for pid in ocultos for n in _formas(pessoas[pid])]

    algum = _padrao(nomes)

    def fala(s):
        return bool(algum.search(" ".join(s.split()).lower()))

    def limpar(v):
        if isinstance(v, str):
            pedacos = re.split(r"(\n|(?<=[.!?;]) +)", v)  # frases e separadores, alternados
            resto = "".join(x + s for x, s in zip(pedacos[::2], pedacos[1::2] + [""]) if not fala(x)).strip()
            return "" if fala(resto) else resto
        if isinstance(v, dict):
            return {k: y for k, x in v.items() if (y := limpar(x)) not in ("", [], {})}
        if isinstance(v, list):
            return [y for x in v if (y := limpar(x)) not in ("", [], {})]
        return v

    for pid, p in pessoas.items():
        if pid not in ocultos:
            out[pid] = {k: limpar(v) if k in TEXTOS else v for k, v in p.items()}
    return out


_FILHOS = {}


def _filhos(pessoas):
    """{pai ou mãe: filhos}, feito uma vez por ficheiro: sem isto uma árvore grande demora minutos."""
    chave = (id(pessoas), len(pessoas))
    if _FILHOS.get("chave") != chave:
        mapa = {}
        for q in pessoas.values():
            for c in ("pai", "mae"):
                if q.get(c):
                    mapa.setdefault(q[c], []).append(q)
        _FILHOS.update(chave=chave, mapa=mapa, dono=pessoas)
    return _FILHOS["mapa"]


def possivelmente_vivo(p, pessoas=None):
    """Na dúvida, trata como vivo. Sem óbito: vivo se nasceu há menos de 100 anos; sem data de
    nascimento, só é dado como falecido se casou há 90 anos ou mais, se um dos pais nasceu há 170
    anos ou mais, ou se tem um descendente nascido há mais de 100 anos."""
    if _prova_de_obito(p.get("obito")):
        return False
    hoje = datetime.date.today().year
    a = _ano(p)
    if a is not None:
        return hoje - a < 100
    if _prova_de_morte_pela_idade(p, pessoas, hoje):
        return False
    if pessoas:
        fila, vistos = [p.get("id")], set()
        mapa = _filhos(pessoas)
        while fila:  # filhos, netos, ...
            pid = fila.pop()
            for q in mapa.get(pid, []):
                if q.get("id") not in vistos:
                    vistos.add(q.get("id"))
                    fila.append(q.get("id"))
                    aq = _ano(q)
                    if aq is not None and hoje - aq >= 100:
                        return False
    return True


def _sem_imagem_insegura(facto):
    """Só aceita https ou um caminho relativo como imagem do assento."""
    img = str(facto.get("imagem", "")).strip()
    if img.startswith("https://") or (img and ":" not in img and not img.startswith(("/", "\\"))):
        return dict(facto, imagem=img)
    return {k: v for k, v in facto.items() if k != "imagem"}


GRUPOS = ["firmes", "só em índice", "em dúvida", "hipóteses", "sem grau"]
FORCA = {"orig": 0, "prov": 0, "prob": 0, "indice": 1, "duv": 2, "hip": 3}


def graus_por_pessoa(pessoas, raiz):
    """Índice de GRUPOS de cada antepassado de `raiz`. Cada um vale o elo mais fraco do caminho até à raiz
    (o melhor caminho, se houver vários), por isso os grupos somam o total.
    Uma ligação sem grau de quem pode estar vivo é conhecimento de família e não baixa nada."""
    melhor = {raiz: 0}
    fila = [raiz]
    while fila:
        pid = fila.pop()
        p = pessoas[pid]
        for campo in ("pai", "mae"):
            ref, cert = p.get(campo), p.get(f"certeza_{campo}")
            if ref not in pessoas or cert == "refut":
                continue
            elo = FORCA.get(cert, 0 if not cert and possivelmente_vivo(p, pessoas) else 4)
            valor = max(melhor[pid], elo)
            if valor < melhor.get(ref, 9):
                melhor[ref] = valor
                fila.append(ref)
    melhor.pop(raiz, None)
    return melhor


def contar_por_grau(pessoas, raiz):
    valores = list(graus_por_pessoa(pessoas, raiz).values())
    return {nome: valores.count(i) for i, nome in enumerate(GRUPOS)}


def texto_por_grau(contas):
    return " · ".join(f"{n} {nome}" for nome, n in contas.items() if n or nome != "sem grau")


def preparar(pessoas, so_falecidos):
    if so_falecidos:
        pessoas = sem_mencoes(pessoas, {pid for pid, p in pessoas.items() if possivelmente_vivo(p, pessoas)})
    out = {}
    for pid, p in pessoas.items():
        vivo = so_falecidos and possivelmente_vivo(p, pessoas)
        q = {"id": pid}
        if vivo:
            q.update({"nome": "Pessoa viva", "privado": True, "sexo": p.get("sexo")})
        else:
            for k in ("nome", "sexo", "nascimento", "obito", "casamento", "oficio", "sitio",
                      "curiosidades", "notas", "factos", "certeza_pai", "certeza_mae", "foto"):
                if p.get(k):
                    q[k] = p[k]
        for campo in ("pai", "mae"):
            ref = p.get(campo)
            if ref in pessoas and p.get(f"certeza_{campo}") != "refut":
                q[campo] = ref
                porque = p.get(f"porque_{campo}")
                # o «porquê» pode citar o pai ou a mãe: se estiverem privados, não passa
                if porque and not vivo and not (so_falecidos and possivelmente_vivo(pessoas[ref], pessoas)):
                    q[f"porque_{campo}"] = porque
        if "foto" in q and not (foto := _sem_imagem_insegura({"imagem": q.pop("foto")}).get("imagem")) is None:
            q["foto"] = foto
        if q.get("factos"):
            q["factos"] = [_sem_imagem_insegura(f) for f in q["factos"]]
        out[pid] = q
    # filhos
    for pid, q in out.items():
        for campo in ("pai", "mae"):
            if q.get(campo):
                out[q[campo]].setdefault("filhos", []).append(pid)
    # ids neutros: os identificadores do ficheiro podem conter nomes ou anos de nascimento
    novo = {pid: f"p{n}" for n, pid in enumerate(out, 1)}
    res = {}
    for pid, q in out.items():
        q = dict(q); q["id"] = novo[pid]
        for c in ("pai", "mae"):
            if q.get(c): q[c] = novo[q[c]]
        if q.get("filhos"): q["filhos"] = [novo[f] for f in q["filhos"]]
        if q.get("casamento"):
            q["casamento"] = [dict(c, conjuge=novo.get(c.get("conjuge"), c.get("conjuge"))) for c in q["casamento"]]
        res[novo[pid]] = q
    PREP_IDS.update(novo)
    return res


PREP_IDS = {}
PAGINA = r"""<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITULO__</title>
<style>
:root{--fundo:#f3efe7;--papel:#fffefb;--tinta:#201a14;--suave:#766a5c;--linha:#e3dac8;--acento:#7c4a21;--ouro:#b08d57;--serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;--sans:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
*{box-sizing:border-box}
body{margin:0;font-family:var(--serif);background:var(--fundo);color:var(--tinta)}
header{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:center;gap:2px 16px;padding:10px 16px 0;text-align:center}
h1{margin:0;font-size:1.55rem;font-weight:normal;letter-spacing:.01em;flex-basis:100%}
.sub{color:var(--suave);font:.78rem var(--sans)}
header details{margin:0;font-size:.85rem}
header details[open]{flex-basis:100%}
.barra{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;padding:6px 16px}
input{font:.9rem var(--sans);padding:7px 14px;border:1px solid var(--linha);border-radius:20px;width:min(240px,90vw);background:var(--papel)}
button{font:.86rem var(--sans);padding:7px 13px;border:1px solid var(--linha);border-radius:20px;background:var(--papel);cursor:pointer;color:var(--tinta)}
button:hover{border-color:var(--acento)}
#resultados{max-width:420px;margin:0 auto;padding:0 16px}
#resultados div{padding:6px 10px;border-bottom:1px solid var(--linha);cursor:pointer;background:var(--papel)}
main{max-width:860px;margin:0 auto;padding:8px 16px 40px}
.nivel{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin:10px 0}
.mini{background:var(--papel);border:1px solid var(--linha);border-radius:10px;padding:10px 14px;min-width:200px;max-width:280px;cursor:pointer;text-align:center;transition:transform .1s}
.mini:hover{transform:translateY(-2px);border-color:var(--acento)}
.mini .papel{font-size:.75rem;text-transform:uppercase;letter-spacing:.08em;color:var(--suave)}
.mini .n{font-size:1.05rem;margin:2px 0}
.mini .d{font-size:.85rem;color:var(--suave)}
.vazio{border-style:dashed;cursor:default;color:var(--suave)}
.vazio:hover{transform:none;border-color:var(--linha)}
.seta{text-align:center;color:var(--linha);font-size:1.4rem;line-height:1}
.cartao{background:var(--papel);border:2px solid var(--acento);border-radius:14px;padding:18px 20px;margin:8px auto;max-width:640px;box-shadow:0 2px 10px rgba(80,50,20,.08)}
.cartao h2{margin:0 0 4px;font-weight:normal;font-size:1.6rem}
.ger{color:var(--suave);font-size:.9rem;margin-bottom:10px}
.linha{margin:4px 0}
.rot{color:var(--suave)}
.selo{display:inline-block;font-size:.75rem;padding:2px 8px;border-radius:10px;color:#fff;margin-left:6px;vertical-align:middle}
.curios{margin:12px 0 4px;padding-left:18px}
.curios li{margin:4px 0}
.falta{padding-left:18px}
.falta li{margin:10px 0}
.falta a{color:var(--tinta)}
.vida{list-style:none;padding-left:0;border-left:2px solid var(--linha);margin-left:4px}
.vida li{padding-left:12px;margin:5px 0}
details{margin-top:12px}
summary{cursor:pointer;color:var(--acento)}
.fonte{font-size:.85rem;margin:6px 0;padding:6px 8px;background:var(--fundo);border-radius:6px}
.fonte i{color:var(--suave)}

#cima{max-width:1600px;margin:0 auto;padding:0 10px 20px}
#cima[hidden]{display:none}
.barra button.on{background:var(--tinta);color:#fff;border-color:var(--tinta)}
.barra .hist{background:var(--acento);color:#fff;border-color:var(--acento)}
.tela{position:relative}
.flut{position:absolute;right:10px;top:10px;display:flex;flex-direction:column;gap:6px;align-items:flex-end;z-index:3}
.flut button{box-shadow:0 2px 8px rgba(60,40,20,.12)}
.flut>button{width:38px;height:38px;padding:0;border-radius:50%;font-size:1.05rem}
.flut details{margin:0;text-align:right}
.flut summary{list-style:none;width:38px;height:38px;line-height:36px;text-align:center;border:1px solid var(--linha);border-radius:50%;background:var(--papel);box-shadow:0 2px 8px rgba(60,40,20,.12)}
.flut summary::-webkit-details-marker{display:none}
.opcoes{margin-top:6px;background:var(--papel);border:1px solid var(--linha);border-radius:14px;padding:8px;display:flex;flex-direction:column;gap:6px;box-shadow:0 8px 28px rgba(60,40,20,.18);max-height:60vh;overflow:auto}
.ferr{display:flex;flex-direction:column;gap:6px}
.ferr .dica{display:none}
.nota{position:absolute;left:12px;bottom:8px;right:60px;font:.74rem var(--sans);color:var(--suave);pointer-events:none}
@media(max-width:599px){.barra{padding:4px 8px;gap:5px}.barra button,input{padding:5px 10px;font-size:.8rem}h1{font-size:1.25rem}input{width:100%}}
.area{display:grid;grid-template-columns:1fr;gap:10px}
@media(min-width:900px){.area.com{grid-template-columns:1fr 370px}}
#arv{width:100%;height:clamp(440px,calc(100vh - 150px),1100px);display:block;background:radial-gradient(ellipse at 50% 0,#fffefb 40%,#f8f3e9);border:1px solid var(--linha);border-radius:18px;touch-action:none;cursor:grab}
#arv:active{cursor:grabbing}
#arv .banda{fill:#efe6d3;opacity:.28}
#arv .ed{fill:none;stroke:#cdbb97;stroke-width:1.5}
#arv .ed.cam{stroke:#8a5a2b;stroke-width:3.2}
#arv .no{cursor:pointer}
#arv .no text{font-family:var(--serif);fill:#201a14;pointer-events:none}
#arv .no .d,#arv .no .l{font-family:var(--sans);fill:#766a5c}
#arv .no rect.f{stroke:#e0d5bf;stroke-width:1;filter:drop-shadow(0 3px 7px rgba(70,45,15,.13))}
#arv .cas{font:italic 11px var(--serif);fill:#8a6d3b;pointer-events:none}
#arv .no:hover rect.f{stroke:#8a5a2b;stroke-width:2}
#arv .no.cam rect.f{stroke:#8a5a2b;stroke-width:2.6}
#arv .no.hl rect.f{stroke:#b8860b;stroke-width:3}
#arv .no.sel rect.f{stroke:#000;stroke-width:3.4}
#arv .no.priv rect.f{stroke-dasharray:5 4}
#arv .mais{cursor:pointer}
#arv .mais:hover circle{fill:#5c3a18}
#arv .gl text{font-family:Georgia,serif;fill:#5a4a38;paint-order:stroke;stroke:#fffdf8;stroke-width:5px;stroke-linejoin:round;pointer-events:none}
#arv .gl .t{font-size:12px;font-weight:bold}
#arv .gl .s{font-size:11px;fill:#8a7a68}
#painel{background:var(--papel);border:2px solid var(--acento);border-radius:14px;padding:14px 18px 16px;overflow:auto;max-height:78vh;box-shadow:0 2px 10px rgba(80,50,20,.12)}
#painel[hidden]{display:none}
#painel h2{margin:0 26px 4px 0;font-weight:normal;font-size:1.35rem}
#painel .fecha{float:right;border:none;background:none;font-size:1.5rem;line-height:1;padding:0 4px;color:var(--suave)}
#painel .acoes{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
@media(max-width:899px){#painel{position:fixed;left:8px;right:8px;bottom:8px;max-height:50vh;z-index:5;box-shadow:0 4px 24px rgba(0,0,0,.28)}}
#arvleg{display:flex;gap:6px 16px;flex-wrap:wrap;justify-content:center;font-size:.82rem;color:var(--suave);margin-top:8px}
#arvleg span{display:inline-flex;align-items:center;gap:6px}
#arvleg i{display:inline-block;width:14px;height:14px;border-radius:4px;border:1px solid #cdbfa6}
@media print{header,.barra,#resultados,footer,.ferr,#painel,#arvleg{display:none!important}#arv{height:95vh;border:none}}
footer{text-align:center;color:var(--suave);font-size:.8rem;padding:20px}
.tit{font-weight:normal;text-align:center;margin:10px 0}
.misterio{border-width:1px;border-color:var(--linha);border-left:4px solid var(--ouro)}
.misterio h3{margin:0 0 6px;font-weight:normal;font-size:1.15rem}
.misterio a{color:var(--tinta);text-decoration:none}
.leque{display:block;width:100%;max-width:860px;margin:0 auto}
.leque .lq{stroke:var(--papel);stroke-width:2;cursor:pointer}
.leque .lq:hover{filter:brightness(.94)}
.leque .g0{fill:#e9d9bb}.leque .g1{fill:#dfe6ee}.leque .g2{fill:#eee0d0}.leque .g3{fill:#e2e8da}
.leque .lqv{fill:none;stroke:#d5cab2;stroke-dasharray:4 4}
.leque .lq0{fill:var(--acento)}
.leque text{font-family:var(--serif);text-anchor:middle;dominant-baseline:middle;pointer-events:none;fill:var(--tinta)}
.leque .lqn{fill:#fff;font-size:20px}
.leque .lqt{font-size:15px}.leque .s3{font-size:13px}.leque .s4{font-size:11px}.leque .s5{font-size:9px}
#hist{position:fixed;inset:0;z-index:20;background:radial-gradient(ellipse at 50% 20%,#3a2c1f,#15100b);color:#f6efe1;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:24px;text-align:center}
#hist[hidden]{display:none}
#hist .cartaoh{max-width:620px;max-height:78vh;overflow:auto;font-size:1.15rem;line-height:1.55}
#hist h2{font-weight:normal;font-size:clamp(1.8rem,6vw,3rem);margin:4px 0;line-height:1.15}
#hist .sobre{font:.75rem var(--sans);letter-spacing:.2em;text-transform:uppercase;color:#d3b47c;margin:0}
#hist .rot{color:#b9ad98}
#hist .aviso{color:#f0b26b;font:.85rem var(--sans)}
#hist .retrato{width:132px;height:132px;border-radius:50%;margin:0 auto 14px;border:2px solid #d3b47c;display:flex;align-items:center;justify-content:center;font-size:3rem;color:#d3b47c;overflow:hidden}
#hist .retrato img{width:100%;height:100%;object-fit:cover}
#hist nav{position:absolute;bottom:18px;display:flex;gap:18px;align-items:center;font:.8rem var(--sans);color:#b9ad98}
#hist button{background:transparent;border-color:#6d5b45;color:#f6efe1;font-size:1.3rem;width:44px;height:44px;padding:0;border-radius:50%}
#hist button:disabled{opacity:.25}
#hist .sair{position:absolute;top:16px;right:16px}
#hist .prog{position:absolute;top:0;left:0;right:0;height:3px}
#hist .prog i{display:block;height:100%;background:#d3b47c}
@media print{#hist,.flut,.nota{display:none!important}}
</style>
</head>
<body>
<header>
  <h1>__TITULO__</h1>
  <div class="sub" id="contagem"></div>
  <div class="sub" title="Cada antepassado conta pelo elo mais fraco do caminho até ao ponto de partida.">__GRAUS__</div>
__CONTAR__
</header>
<div class="barra">
  <input id="procura" placeholder="Procurar um nome…" autocomplete="off">
  <button id="t-arv" class="on">Árvore</button>
  <button id="t-leque">Leque</button>
  <button id="t-falta">Mistérios</button>
  <button id="t-terras">Terras</button>
  <button id="t-fic">Ficha</button>
  <button id="t-hist" class="hist">▶ História</button>
  <span id="navfic" hidden><button id="voltar">← Voltar</button> <button id="inicio">Ponto de partida</button></span>
</div>
<div id="resultados"></div>
<main id="vista" hidden></main>
<section id="cima">
  <div class="area" id="area">
    <div class="tela">
    <svg id="arv" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Árvore de antepassados"><g id="arvg"></g><g id="arvlab"></g></svg>
    <div class="flut" id="flut"><details id="mais"><summary title="Opções">⋯</summary><div class="opcoes" id="opcoes"><div class="ferr" id="ferr"></div></div></details></div>
    <div class="nota" id="nota"></div>
    </div>
    <aside id="painel" hidden></aside>
  </div>
  <details><summary>Legenda</summary><div id="arvleg"></div></details>
</section>
<footer>Carrega numa pessoa para ver os detalhes. As fontes e o grau de certeza aparecem quando foram registados.<br>Gerado com a skill genealogia-portuguesa.</footer>
<div id="hist" hidden role="dialog" aria-label="História da família"></div>
<script>
const P = __DADOS__;
const RAIZ = "__RAIZ__";
const CERT = __CERTEZA__;
const hist = [];
let atual = RAIZ;
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const dia = d => String(d ?? "").replace(/^(\d{4})-(\d\d)(?:-(\d\d))?$/, (_, a, m, d) => d ? `${+d}-${+m}-${a}` : `${+m}-${a}`);  // 1960-01-13 → 13-1-1960
const ano = e => { if(!e) return ""; const m = String(e.data||e).match(/\d{4}/); return m ? m[0] : ""; };
const datas = p => { const n = ano(p.nascimento), o = ano(p.obito); return o ? `${n||"?"} – ${o}` : n ? `${(p.nascimento||{}).tipo === "batismo" ? "bat." : "n."} ${n}` : ""; };  // sem óbito não se deixa «1874 –», que parece vivo
const GM = ["","pai","avô","bisavô","trisavô","tetravô","pentavô","hexavô","heptavô","octavô"];
const GF = ["","mãe","avó","bisavó","trisavó","tetravó","pentavó","hexavó","heptavó","octavó"];
const nomeGer = (g, s) => (s === "F" ? GF : s === "M" ? GM : GM.map((m, i) => i ? m + "/" + GF[i] : ""))[g] || `antepassado da ${g}.ª geração`;

function geracoes(){
  const g = {}; g[RAIZ] = 0; const fila = [RAIZ];
  while(fila.length){ const id = fila.shift(); const p = P[id];
    for(const c of ["pai","mae"]) if(p && p[c] && !(p[c] in g)){ g[p[c]] = g[id]+1; fila.push(p[c]); } }
  return g;
}
const GER = geracoes();
// o caminho mais longo (com primos casados, a mesma pessoa aparece a várias alturas)
function fundo(raiz){
  const d = {}; const pilha = [raiz];
  while(pilha.length){
    const id = pilha[pilha.length - 1]; const p = P[id];
    const pais = ["pai","mae"].map(c => p && p[c]).filter(x => x && P[x]);
    const falta = pais.filter(x => !(x in d));
    if(falta.length){ pilha.push(...falta); continue; }
    d[id] = pais.length ? 1 + Math.max(...pais.map(x => d[x])) : 0; pilha.pop();
  }
  return d[raiz];
}
document.getElementById("contagem").textContent =
  `${Object.keys(GER).length - 1} antepassados registados · ${fundo(RAIZ)} gerações`;

function selo(c){ if(!c || !CERT[c]) return ""; return `<span class="selo" style="background:${CERT[c][1]}">${CERT[c][0]}</span>`; }
function mini(id, papel, cert){
  if(!id) return `<div class="mini vazio"><div class="papel">${papel}</div><div class="n">Ainda por descobrir</div></div>`;
  const p = P[id];
  return `<div class="mini" onclick="ir('${id}')"><div class="papel">${papel}${selo(cert)}</div><div class="n">${esc(p.nome)}</div><div class="d">${esc(datas(p))}</div></div>`;
}
function evento(rot, e){
  if(!e) return "";
  const partes = [dia(e.data), e.local].filter(Boolean).map(esc).join(", ");
  const tipo = e.tipo === "batismo" ? "Batismo" : rot;
  return `<div class="linha"><span class="rot">${tipo}:</span> ${partes}</div>`;
}
/* linha do tempo de uma vida: os factos da ficha e o nascimento dos filhos, por ordem; idades só com datas completas */
function linhaDoTempo(p){
  const completa = d => /^\d{4}-\d\d-\d\d$/.test(String(d||""));
  const n = (p.nascimento||{}).data;
  const idade = d => completa(n) && completa(d) && d >= n ? ` <span class="rot">(${d.slice(0,4) - n.slice(0,4) - (d.slice(5) < n.slice(5) ? 1 : 0)} anos)</span>` : "";
  const ev = [];
  const junta = (e, texto, comIdade) => { if(e && ano(e)) ev.push({ano: ano(e), d: String(e.data||e), h: `<li><b>${ano(e)}</b> ${esc(texto)}${comIdade ? idade(e.data) : ""}</li>`}); };
  junta(p.nascimento, (p.nascimento||{}).tipo === "batismo" ? "Batismo" : "Nasce");
  (p.casamento||[]).forEach(c => junta(c, "Casa" + (c.conjuge && P[c.conjuge] && !P[c.conjuge].privado ? " com " + P[c.conjuge].nome : ""), true));
  (p.filhos||[]).forEach(f => { const q = P[f]; if(q && !q.privado) junta(q.nascimento, ((q.nascimento||{}).tipo === "batismo" ? "Batiza " : "Nasce ") + (q.sexo === "F" ? "a filha " : q.sexo === "M" ? "o filho " : "") + q.nome, true); });
  junta(p.obito, "Morre", true);
  ev.sort((a, b) => a.d < b.d ? -1 : a.d > b.d ? 1 : 0);
  return ev.length < 3 ? "" : `<details open><summary>A vida em datas</summary><ul class="vida">${ev.map(x => x.h).join("")}</ul></details>`;
}
function ir(id){ if(id === atual) return; hist.push(atual); atual = id; desenhar(); window.scrollTo({top:0,behavior:"smooth"}); }
function fichaCorpo(p){
  if(p.privado) return `<div class="linha">Dados privados (pessoa possivelmente viva).</div>`;
  let h = evento("Nascimento", p.nascimento);
  (p.casamento||[]).forEach(c => { const cj = c.conjuge && P[c.conjuge] ? ` com ${esc(P[c.conjuge].nome)}` : "";
    h += `<div class="linha"><span class="rot">Casamento:</span> ${esc([dia(c.data),c.local].filter(Boolean).join(", "))}${cj}</div>`; });
  h += evento("Óbito", p.obito);
  if(p.oficio) h += `<div class="linha"><span class="rot">Ofício:</span> ${esc(p.oficio)}</div>`;
  if(p.sitio) h += `<div class="linha"><span class="rot">Onde vivia:</span> ${esc(p.sitio)}</div>`;
  if(p.curiosidades && p.curiosidades.length) h += `<ul class="curios">${p.curiosidades.map(c => `<li>${esc(c)}</li>`).join("")}</ul>`;
  h += linhaDoTempo(p);
  if(p.porque_pai) h += `<div class="linha"><span class="rot">Porque é este o pai:</span> ${esc(p.porque_pai)}</div>`;
  if(p.porque_mae) h += `<div class="linha"><span class="rot">Porque é esta a mãe:</span> ${esc(p.porque_mae)}</div>`;
  if(p.notas) h += `<div class="linha"><span class="rot">Notas:</span> ${esc(p.notas)}</div>`;
  if(p.factos && p.factos.length){
    h += `<details><summary>Fontes (${p.factos.length})</summary>` + p.factos.map(f =>
      `<div class="fonte"><b>${esc(f.tipo||"")}</b> ${esc(dia(f.data||""))} — ${esc(f.fonte||"")}${f.nivel ? ` <i>(${esc(f.nivel)})</i>` : ""}${f.texto ? `<br><i>«${esc(f.texto)}»</i>` : ""}${f.imagem ? `<br><a href="${esc(f.imagem)}" target="_blank" rel="noopener">Ver a imagem do assento</a>` : ""}</div>`).join("") + `</details>`;
  }
  return h;
}
/* O que falta: ligações por confirmar (primeiro as que seguram mais antepassados) e pais por descobrir (primeiro os mais próximos) */
function pista(p){
  const onde = e => [ano(e), e && e.local].filter(Boolean).join(", ");
  const c = (p.casamento||[])[0];
  if(c) return `o assento do casamento${onde(c) ? " (" + onde(c) + ")" : ""} costuma dizer os pais`;
  if(ano(p.nascimento) || (p.nascimento||{}).local) return `procurar o batismo (${onde(p.nascimento)})`;
  if(p.obito) return `o óbito${onde(p.obito) ? " (" + onde(p.obito) + ")" : ""} pode dar o nome dos pais`;
  return "procurar o assento de um filho, que pode nomear os avós";
}
const acimaDe = id => { const v = new Set(), pilha = [id];
  while(pilha.length){ const x = pilha.pop(); if(v.has(x) || !P[x]) continue; v.add(x); pilha.push(P[x].pai, P[x].mae); }
  return v.size; };
function listaFalta(){
  const ids = Object.keys(GER).filter(id => !P[id].privado).sort((a, b) => GER[a] - GER[b] || String(P[a].nome).localeCompare(String(P[b].nome), "pt"));
  const fracas = [], faltam = [];
  ids.forEach(id => { const p = P[id];
    [["pai","o pai"],["mae","a mãe"]].forEach(([c, rot]) => {
      const q = p[c], cert = p["certeza_" + c];
      if(q && P[q] && ["hip","duv","prob","indice"].includes(cert)) fracas.push({id, q, rot, cert, peso: acimaDe(q)});
    });
    const sem = [["pai","o pai"],["mae","a mãe"]].filter(([c]) => !p[c] || !P[p[c]]).map(x => x[1]);
    if(sem.length) faltam.push({id, sem});
  });
  fracas.sort((a, b) => b.peso - a.peso);
  const nome = id => `<a href="#" data-id="${id}">${esc(P[id].nome)}</a>${datas(P[id]) ? ` <span class="rot">(${esc(datas(P[id]))})</span>` : ""}`;
  const bloco = (titulo, itens, f) => itens.length ? `<h2>${titulo} (${itens.length})</h2><ul class="falta">${itens.slice(0, 100).map(f).join("")}</ul>${itens.length > 100 ? `<p class="rot">Mostro as primeiras 100.</p>` : ""}` : "";
  return `<div class="cartao">` + (bloco("Ligações por confirmar", fracas, x =>
      `<li>${nome(x.id)}: ${x.rot} é ${nome(x.q)} ${selo(x.cert)}<br><span class="rot">${x.peso === 1 ? "só esta pessoa depende desta ligação" : x.peso + " antepassados dependem desta ligação"}</span></li>`)
    + bloco("Pais por descobrir", faltam, x =>
      `<li>${nome(x.id)}: ${x.sem.length > 1 ? "faltam" : "falta"} ${x.sem.join(" e ")}<br><span class="rot">Pista: ${esc(pista(P[x.id]))}</span></li>`)
    || "Não há nada em falta nas pessoas já falecidas.") + `</div>`;
}
document.getElementById("vista").addEventListener("click", e => {
  const a = e.target.closest("[data-id]"); if(!a) return;
  e.preventDefault(); ARV.ficha(a.dataset.id);
});
/* As terras da família: onde nasceram, casaram e morreram, da terra com mais gente para a com menos */
function listaTerras(){
  const terras = {};
  Object.keys(GER).forEach(id => { const p = P[id]; if(p.privado) return;
    [p.nascimento, p.obito, ...(p.casamento || [])].forEach(e => {
      const nome = e && e.local && String(e.local).trim(); if(!nome) return;
      const t = terras[sem(nome)] = terras[sem(nome)] || {nome, gente: new Set(), anos: []};
      t.gente.add(id); if(ano(e)) t.anos.push(+ano(e));
    }); });
  const l = Object.values(terras).sort((a, b) => b.gente.size - a.gente.size || a.nome.localeCompare(b.nome, "pt"));
  if(!l.length) return `<div class="cartao">Ainda não há lugares registados.</div>`;
  return `<div class="cartao"><h2>Terras da família (${l.length})</h2>` + l.map(t => {
    const quem = [...t.gente].sort((a, b) => GER[a] - GER[b]).map(id => `<a href="#" data-id="${id}">${esc(P[id].nome)}</a>`).join(", ");
    const de = t.anos.length ? ` · ${Math.min(...t.anos)}${Math.max(...t.anos) > Math.min(...t.anos) ? " a " + Math.max(...t.anos) : ""}` : "";
    return `<details class="terra"><summary>${esc(t.nome)} <span class="rot">${t.gente.size} ${t.gente.size === 1 ? "antepassado" : "antepassados"}${de}</span></summary><p class="falta">${quem}</p></details>`;
  }).join("") + `</div>`;
}
/* Mistérios: as perguntas em aberto que mais pesam, o que as resolveria e o que a família pode procurar */
function misterios(){
  const m = [];
  Object.keys(GER).forEach(id => { const p = P[id]; if(p.privado) return;
    const nenhum = !(p.pai && P[p.pai]) && !(p.mae && P[p.mae]) && GER[id] <= 5;
    if(nenhum){ m.push({id, peso: 40 - GER[id] * 6, t: `Quem foram os pais de ${p.nome}?`}); return; }
    [["pai", "o pai"], ["mae", "a mãe"]].forEach(([c, rot]) => {
      const q = p[c] && P[p[c]], cert = p["certeza_" + c];
      if(q && ["hip", "duv"].includes(cert)) m.push({id, peso: acimaDe(p[c]) + 1, t: `${q.privado ? "Quem foi" : "Foi mesmo " + q.nome} ${rot} de ${p.nome}?`});
      else if(!q && GER[id] <= 5) m.push({id, peso: 40 - GER[id] * 6, t: `Quem foi ${rot} de ${p.nome}?`});
    });
  });
  m.sort((a, b) => b.peso - a.peso);
  if(!m.length) return "";
  return `<h2 class="tit">Mistérios da família</h2>` + m.slice(0, 8).map(x => { const p = P[x.id], a = +ano(p.nascimento) || +ano((p.casamento || [])[0]) || 0;
    const casa = a >= 1900 ? "certidões, cédulas, passaportes e o que está escrito no verso das fotografias" : "testamentos, partilhas, cartas antigas e histórias que os mais velhos ainda contam";
    return `<div class="cartao misterio"><h3><a href="#" data-id="${x.id}">${esc(x.t)}</a></h3><div class="linha"><span class="rot">O que resolvia:</span> ${esc(pista(p))}.</div><div class="linha"><span class="rot">O que a família pode procurar:</span> ${casa}.</div></div>`;
  }).join("");
}
/* Leque: tu ao centro, cada geração um arco */
function leque(){
  const N = 6, R = 70, C = 500, pt = (r, a) => `${(C + r * Math.cos(a)).toFixed(1)} ${(C - r * Math.sin(a)).toFixed(1)}`;
  let h = `<circle cx="${C}" cy="${C}" r="${R - 6}" class="lq0"/><text x="${C}" y="${C + 5}" class="lqn">${esc(P[RAIZ].privado ? "Tu" : (P[RAIZ].nome || "").split(" ")[0])}</text>`;
  const ver = (id, g, i) => {
    if(g > N) return; const n = 2 ** g, a1 = Math.PI - i * Math.PI / n, a0 = a1 - Math.PI / n, r0 = g * R, r1 = r0 + R - 4, p = id && P[id];
    const d = `M${pt(r1, a1)}A${r1} ${r1} 0 0 1 ${pt(r1, a0)}L${pt(r0, a0)}A${r0} ${r0} 0 0 0 ${pt(r0, a1)}Z`;
    h += `<path d="${d}" class="${p ? "lq g" + g % 4 : "lqv"}"${p && !p.privado ? ` data-id="${id}"` : ""}><title>${p ? esc(p.nome + " " + datas(p)) : "Por descobrir"}</title></path>`;
    if(p && g <= 5){ const am = (a0 + a1) / 2, rm = (r0 + r1) / 2, gr = am * 180 / Math.PI;
      const ws = String(p.nome || "").split(/\s+/), curto = p.privado ? "•" : g < 3 ? ws[0] + " " + (ws.length > 1 ? ws[ws.length - 1] : "") : g < 5 ? ws[0] : ws[0][0] + ". " + ws[ws.length - 1];
      const rot = g < 3 ? 90 - gr : (gr > 90 ? 180 - gr : -gr);
      h += `<text transform="translate(${pt(rm, am)}) rotate(${rot})" class="lqt s${g}">${esc(curto.slice(0, g < 3 ? 22 : 13))}</text>`; }
    if(p){ ver(p.pai, g + 1, i * 2); ver(p.mae, g + 1, i * 2 + 1); } else if(g < 4){ ver(null, g + 1, i * 2); ver(null, g + 1, i * 2 + 1); }
  };
  ver(P[RAIZ].pai, 1, 0); ver(P[RAIZ].mae, 1, 1);
  document.getElementById("vista").innerHTML = `<svg class="leque" viewBox="0 0 1000 580" xmlns="http://www.w3.org/2000/svg">${h}</svg><p class="rot" style="text-align:center">Carrega num arco para abrir a ficha. Os espaços tracejados estão por descobrir.</p>`;
}
/* História: um antepassado por ecrã, só com o que está no ficheiro */
const HIST = (() => {
  let slides = [], i = 0, x0 = null;
  const cx = document.getElementById("hist");
  const quando = e => { if(!e) return ""; const d = String(e.data || ""); const q = /^\d{4}-\d\d-\d\d$/.test(d) ? "a " + dia(d) : ano(e) ? "em " + ano(e) : ""; return [e.local ? "em " + e.local : "", q].filter(Boolean).join(", "); };
  function frases(p){
    const f = [], n = quando(p.nascimento), o = quando(p.obito);
    if(n) f.push(`${(p.nascimento || {}).tipo === "batismo" ? "Foi a batizar" : "Nasceu"} ${n}.`);
    if(p.oficio) f.push(`Ofício: ${p.oficio}.`);
    (p.casamento || []).forEach(c => { const q = c.conjuge && P[c.conjuge]; const t = [q && !q.privado ? "com " + q.nome : "", quando(c)].filter(Boolean).join(" "); if(t) f.push(`Casou ${t}.`); });
    const filhos = (p.filhos || []).length; if(filhos > 1) f.push(`Nesta árvore há ${filhos} dos seus filhos.`);
    (p.curiosidades || []).slice(0, 3).forEach(c => f.push(c));
    if(o) f.push(`Morreu ${o}.`);
    return f;
  }
  function montar(){
    const gente = Object.keys(GER).filter(id => GER[id] > 0 && !P[id].privado && frases(P[id]).length).sort((a, b) => GER[a] - GER[b]).slice(0, 62);
    const anos = Object.keys(GER).map(id => +ano(P[id].nascimento)).filter(Boolean), terras = {};
    Object.keys(GER).forEach(id => { const l = (P[id].nascimento || {}).local; if(l && !P[id].privado) terras[l] = (terras[l] || 0) + 1; });
    const top = Object.entries(terras).sort((a, b) => b[1] - a[1]).slice(0, 3).map(x => x[0]);
    slides = [`<p class="sobre">A nossa história</p><h2>${Object.keys(GER).length - 1} antepassados</h2>${anos.length ? `<p>O mais antigo com data nasceu por volta de ${Math.min(...anos)}.</p>` : ""}${top.length ? `<p>As terras que mais aparecem: ${esc(top.join(", "))}.</p>` : ""}<p class="rot">Avança com as setas ou desliza.</p>`]
      .concat(gente.map(id => { const p = P[id], c = (() => { for(const f of p.filhos || []) for(const k of ["pai", "mae"]) if(P[f] && P[f][k] === id) return P[f]["certeza_" + k]; })();
        return `<div class="retrato">${p.foto ? `<img src="${esc(p.foto)}" alt="">` : esc((p.nome || "?")[0])}</div><p class="sobre">${esc(GER[id] < GM.length ? nomeGer(GER[id], p.sexo) : GER[id] + ".ª geração")}</p><h2>${esc(p.nome)}</h2><p class="rot">${esc(datas(p))}</p>${frases(p).map(t => `<p>${esc(t)}</p>`).join("")}${["hip", "duv", "prob"].includes(c) ? `<p class="aviso">Ligação ainda por confirmar.</p>` : ""}`; }))
      .concat([`<p class="sobre">Fim</p><h2>E agora?</h2><p>Quem tem fotografias, cartas ou histórias destas pessoas? Vê o separador «Mistérios».</p>`]);
  }
  function ver(){ cx.innerHTML = `<div class="prog"><i style="width:${(i + 1) / slides.length * 100}%"></i></div><button class="sair" aria-label="Fechar">×</button><article class="cartaoh">${slides[i]}</article><nav><button class="ant" ${i ? "" : "disabled"}>‹</button><span>${i + 1} / ${slides.length}</span><button class="seg" ${i < slides.length - 1 ? "" : "disabled"}>›</button></nav>`;
    cx.querySelector(".sair").onclick = fechar; cx.querySelector(".ant").onclick = () => andar(-1); cx.querySelector(".seg").onclick = () => andar(1); }
  const andar = d => { i = Math.max(0, Math.min(slides.length - 1, i + d)); ver(); };
  function abrir(){ montar(); i = 0; cx.hidden = false; ver(); }
  function fechar(){ cx.hidden = true; }
  window.addEventListener("keydown", e => { if(cx.hidden) return; if(e.key === "ArrowRight" || e.key === " "){ e.preventDefault(); andar(1); } else if(e.key === "ArrowLeft") andar(-1); else if(e.key === "Escape") fechar(); });
  cx.addEventListener("touchstart", e => { x0 = e.touches[0].clientX; }, {passive: true});
  cx.addEventListener("touchend", e => { if(x0 === null) return; const d = e.changedTouches[0].clientX - x0; if(Math.abs(d) > 40) andar(d < 0 ? 1 : -1); x0 = null; });
  document.getElementById("t-hist").onclick = abrir;
  return {abrir, fechar};
})();
function desenhar(){
  const p = P[atual]; const g = GER[atual];
  let h = `<div class="nivel">${mini(p.pai, "Pai", p.certeza_pai)}${mini(p.mae, "Mãe", p.certeza_mae)}</div><div class="seta">↑</div>`;
  h += `<div class="cartao"><h2>${esc(p.nome)}</h2>`;
  if(g !== undefined) h += `<div class="ger">${g === 0 ? "Ponto de partida" : nomeGer(g, p.sexo) + " · geração " + g}</div>`;
  h += fichaCorpo(p) + `</div>`;
  if(p.filhos && p.filhos.length){
    h += `<div class="seta">↓</div><div class="nivel">` + p.filhos.map(f => mini(f, P[f].sexo === "F" ? "Filha" : "Filho")).join("") + `</div>`;
  }
  document.getElementById("vista").innerHTML = h;
}
document.getElementById("voltar").onclick = () => { if(hist.length){ atual = hist.pop(); desenhar(); } };
document.getElementById("inicio").onclick = () => { if(atual !== RAIZ){ hist.push(atual); atual = RAIZ; desenhar(); } };
const sem = s => s.normalize("NFD").replace(/[̀-ͯ]/g,"").toLowerCase();
function buscar(id){
  document.getElementById("resultados").innerHTML = ""; document.getElementById("procura").value = "";
  if(document.getElementById("cima").hidden) ARV.ficha(id);
  else if(!ARV.escolherId(id)){ ARV.mostrar("ficha"); ir(id); }
}
document.getElementById("procura").oninput = e => {
  const q = sem(e.target.value.trim()); const r = document.getElementById("resultados");
  if(q.length < 2){ r.innerHTML = ""; return; }
  const ach = Object.values(P).filter(p => !p.privado && sem(p.nome||"").includes(q)).slice(0, 12);
  r.innerHTML = ach.map(p => `<div onclick="buscar('${p.id}')">${esc(p.nome)} <span style="color:var(--suave)">${esc(datas(p) || ((p.casamento||[]).map(ano).find(Boolean) ? "casou " + (p.casamento||[]).map(ano).find(Boolean) : ""))}</span></div>`).join("") || "<div>Sem resultados</div>";
};

/* ===== Árvore de cima para baixo: tu no topo, os pais por baixo, depois os avós, e assim até ao fim ===== */
const ARV = (() => {
  const NS = "http://www.w3.org/2000/svg";
  const svg = document.getElementById("arv"), g = document.getElementById("arvg"), gl = document.getElementById("arvlab");
  const NW = 232, NH = 90, GX = 14, PITCH = NH + 70, LAB = 12;
  const GL = ["Ponto de partida", "Pais", "Avós", "Bisavós", "Trisavós", "Tetravós", "Pentavós", "Hexavós", "Heptavós", "Octavós"];
  const nos = [], porId = {};
  let notaLados = "", vis = [], rotulos = [], maxG = 0, prof = 0, foco = null, profF = 2, sel = null, T = {x: 0, y: 0, k: 1}, arrastou = false, feito = false;
  const el = (tag, at, pai) => { const e = document.createElementNS(NS, tag); for(const k in at) e.setAttribute(k, at[k]); if(pai) pai.appendChild(e); return e; };
  const linhas = nome => {  // até 2 linhas de ~24 caracteres
    const pal = String(nome || "?").split(/\s+/), out = [""]; const M = 19;
    pal.forEach(w => { const l = out[out.length - 1];
      if((l + " " + w).trim().length <= M) out[out.length - 1] = (l + " " + w).trim();
      else if(out.length < 2) out.push(w); else out[1] = (out[1] + " " + w); });
    return out.map(l => l.length > M ? l.slice(0, M - 1) + "…" : l);
  };
  function dados(){
    const raiz = {id: RAIZ, g: 0, par: null, kids: [], cert: null, lado: null};
    nos.push(raiz); const pilha = [raiz];
    while(pilha.length){
      const s = pilha.pop(), p = P[s.id];
      [["pai", "certeza_pai", "p"], ["mae", "certeza_mae", "m"]].forEach(([c, cc, l]) => {
        const id = p[c]; if(!id || !P[id]) return;
        for(let a = s; a; a = a.par) if(a.id === id) return;  // protege contra ciclos nos dados
        const k = {id, g: s.g + 1, par: s, kids: [], cert: p[cc] || null, lado: s.g === 0 ? l : s.lado};
        s.kids.push(k); nos.push(k); pilha.push(k);
      });
    }
    nos.forEach(s => { (porId[s.id] = porId[s.id] || []).push(s); maxG = Math.max(maxG, s.g); const p = P[s.id]; s.fim = !(p.pai && P[p.pai]) && !(p.mae && P[p.mae]); });
    for(let i = nos.length - 1; i >= 0; i--){ const s = nos[i]; s.total = s.kids.reduce((a, k) => a + 1 + k.total, 0); }  // nos está em pré-ordem: filhos vêm depois
    let ocultas = 0; while(ocultas < maxG && nos.every(s => s.g !== ocultas || P[s.id].privado)) ocultas++;  // gerações só com pessoas vivas ocultas
    prof = Math.min(Math.max(3, 1 + ocultas), maxG);  // a primeira geração com nomes fica à vista  // ao abrir: duas gerações com nomes à vista; o resto abre-se a pedido
    nos.forEach(s => s.aberto = s.g < prof);
  }
  const filhos = s => !s.aberto ? [] : (foco && s.emCam && s !== foco ? s.kids.filter(k => k.emCam) : s.kids);  // com um ramo em foco, só se vê esse caminho
  const sub = (n, f) => { f(n); n.kids.forEach(k => sub(k, f)); };
  function desenhar_(){
    g.textContent = ""; gl.textContent = ""; vis = []; rotulos = [];
    (function ver(s){ vis.push(s); filhos(s).forEach(ver); })(nos[0]);
    let cursor = 0;
    (function lay(s){
      const k = filhos(s);
      if(!k.length){ s.x = cursor; cursor += NW + GX; } else { k.forEach(lay); s.x = k.reduce((a, c) => a + c.x, 0) / k.length; }
      s.y = s.g * PITCH;
    })(nos[0]);
    const topo = Math.max(...vis.map(s => s.g));
    const minx = Math.min(...vis.map(s => s.x)), maxx = Math.max(...vis.map(s => s.x)) + NW;
    for(let i = 0; i <= topo; i += 2) el("rect", {class: "banda", x: minx - 4000, y: i * PITCH - 33, width: maxx - minx + 8000, height: PITCH}, g);
    vis.forEach(s => { if(s.par){
      const x1 = s.par.x + NW / 2, y1 = s.par.y + NH, x2 = s.x + NW / 2, y2 = s.y, m = (y1 + y2) / 2;
      s.ed = el("path", {class: "ed", d: `M${x1} ${y1}C${x1} ${m} ${x2} ${m} ${x2} ${y2}`}, g);
    } });
    vis.forEach(s => {
      const p = P[s.id], priv = !!p.privado, dup = porId[s.id].length > 1, escondidos = !s.aberto ? s.total : 0;
      const gr = el("g", {class: "no" + (priv ? " priv" : ""), transform: `translate(${s.x} ${s.y})`}, g);
      el("rect", {class: "f", width: NW, height: NH, rx: 14, fill: s.g === 0 ? "#fff3d6" : (s.lado === "p" ? "#f7f9fc" : "#fdf7f0")}, gr);
      const cor = s.cert && CERT[s.cert] ? CERT[s.cert][1] : (s.g === 0 ? "#8a5a2b" : "#cfc4ae");
      el("circle", {cx: 34, cy: 34, r: 24, fill: s.lado === "p" ? "#dde7f3" : "#f3e1cc", stroke: cor, "stroke-width": 2.5}, gr);
      const ini = String(p.nome || "?").split(/\s+/).filter(w => !/^(d[aeo]s?|e)$/i.test(w));
      el("text", {x: 34, y: 40, "font-size": 17, "text-anchor": "middle"}, gr).textContent = priv ? "•" : (ini[0][0] + (ini.length > 1 ? ini[ini.length - 1][0] : "")).toUpperCase();
      if(p.foto){ const cp = el("clipPath", {id: "c" + vis.indexOf(s)}, gr); el("circle", {cx: 34, cy: 34, r: 23}, cp);
        el("image", {href: p.foto, x: 10, y: 10, width: 48, height: 48, preserveAspectRatio: "xMidYMid slice", "clip-path": `url(#c${vis.indexOf(s)})`}, gr); }
      const nl = linhas(p.nome), d = datas(p);
      nl.forEach((t, i) => { el("text", {x: 68, y: (nl.length === 2 ? 27 : 36) + i * 18, "font-size": 16}, gr).textContent = t; });
      if(d) el("text", {class: "d", x: 68, y: 68, "font-size": 13}, gr).textContent = d;
      const onde = String((p.nascimento || {}).local || (p.obito || {}).local || "");
      if(onde) el("text", {class: "l", x: 68, y: 83, "font-size": 11}, gr).textContent = onde.length > 25 ? onde.slice(0, 24) + "…" : onde;
      if(dup){ el("circle", {cx: NW - 6, cy: 6, r: 9, fill: "#b8860b"}, gr);
        el("text", {x: NW - 6, y: 10, "font-size": 10, "text-anchor": "middle", style: "fill:#fff;font-weight:bold"}, gr).textContent = porId[s.id].length + "×"; }
      if(escondidos){  // há antepassados escondidos: botão para os mostrar
        const b = el("g", {class: "mais", transform: `translate(${s.x + NW / 2} ${s.y + NH + 20})`}, g);
        el("circle", {r: 15, fill: "#8a5a2b"}, b); el("text", {y: 4, "text-anchor": "middle", "font-size": 12, style: "fill:#fff;font-family:Georgia,serif"}, b).textContent = "+" + escondidos;
        b.addEventListener("click", ev => { ev.stopPropagation(); if(!arrastou) abrir(s); });
        el("path", {d: `M${NW / 2} ${NH}v3`, stroke: "#8a5a2b", "stroke-width": 2}, gr);
      } else if(s.fim){
        el("path", {d: `M${NW / 2} ${NH}v16`, stroke: "#d9692f", "stroke-width": 2, "stroke-dasharray": "3 3"}, gr);
        el("circle", {cx: NW / 2, cy: NH + 20, r: 4, fill: "#d9692f"}, gr);
      }
      gr.addEventListener("click", () => { if(!arrastou) escolher(s); });
      gr.addEventListener("mouseenter", () => realcar(s.id, true)); gr.addEventListener("mouseleave", () => realcar(s.id, false));
      s.gr = gr;
    });
    vis.forEach(s => {  // o ano do casamento fica entre os dois pais
      const k = filhos(s); if(k.length !== 2) return;
      const c = (P[k[0].id].casamento || []).find(c => c.conjuge === k[1].id) || (P[k[1].id].casamento || []).find(c => c.conjuge === k[0].id);
      if(c && ano(c)) el("text", {class: "cas", x: (k[0].x + k[1].x) / 2 + NW / 2, y: k[0].y - 10, "text-anchor": "middle"}, g).textContent = "casados em " + ano(c);
    });
    for(let i = 0; i <= topo; i++){
      const n = nos.filter(s => s.g === i).length, nv = vis.filter(s => s.g === i).length;
      const t = el("text", {x: 14, class: "gl"}, gl);
      el("tspan", {class: "t"}, t).textContent = i === 0 ? "Ponto de partida" : (GL[i] || i + ".ª geração");
      el("tspan", {class: "s"}, t).textContent = " · " + n + (n === 1 ? " pessoa" : " pessoas") + (nv < n ? ` (${nv} à vista)` : "");
      rotulos.push(t);
    }
    legenda(); estado();
    if(sel){ if(vis.includes(sel)) marcar(sel); else fechar(); }
    aplicar();
  }
  function estado(){
    if(foco){ const n = new Set(); sub(foco, a => { if(a !== foco) n.add(a.id); });
      document.getElementById("prof").textContent = `A ver só o ramo de ${P[foco.id].nome} (${n.size} antepassado${n.size === 1 ? "" : "s"} conhecido${n.size === 1 ? "" : "s"}). No menu ⋯, «Os dois lados» volta atrás.`; return; }
    document.getElementById("prof").textContent = prof >= maxG ? `A mostrar todas as ${maxG} gerações.${nos.length > 150 ? " São muitas pessoas de uma vez: usa «Só o lado…» no menu ⋯ ou «Ver só este ramo»; o botão ⌂ volta ao início." : ""}` : `A mostrar ${prof} de ${maxG} gerações (carrega em «+» por baixo de um cartão para ver os pais dessa pessoa).`;
  }
  function legenda(){
    const v = new Set(nos.map(s => s.cert).filter(Boolean)), l = [];
    l.push(`<span><i style="background:#e6eef7"></i>linha do pai</span><span><i style="background:#f8ead6"></i>linha da mãe</span>`);
    Object.keys(CERT).filter(c => v.has(c)).forEach(c => l.push(`<span><i style="background:${CERT[c][1]}"></i>${CERT[c][0]}</span>`));
    if(nos.some(s => s.g > 0 && !CERT[s.cert])) l.push(`<span><i style="background:#b9b0a0"></i>sem grau indicado</span>`);
    l.push(`<span style="flex-basis:100%;justify-content:center">A barra colorida à esquerda de cada cartão mostra a certeza da ligação ao filho/filha por cima.</span>`);
    if(nos.some(s => s.fim)) l.push(`<span><i style="background:#d9692f;border-radius:50%"></i>aqui a linha pára (pais por descobrir)</span>`);
    if(Object.values(porId).some(a => a.length > 1)) l.push(`<span><i style="background:#b8860b;border-radius:50%"></i>2× = o mesmo antepassado por mais de um caminho</span>`);
    if(notaLados) l.push(`<span style="flex-basis:100%;justify-content:center">${esc(notaLados)}</span>`);
    l.push(`<span style="flex-basis:100%;justify-content:center">Carrega numa pessoa para ver os detalhes · arrasta para mover · roda ou aperta com dois dedos para ampliar.</span>`);
    document.getElementById("arvleg").innerHTML = l.join("");
  }
  function aplicar(){
    g.setAttribute("transform", `translate(${T.x} ${T.y}) scale(${T.k})`);
    const h = svg.getBoundingClientRect().height;
    rotulos.forEach((t, i) => { const y = T.y + i * PITCH * T.k - 8; t.style.display = (y < -20 || y > h + 20 || T.k < 0.3) ? "none" : ""; /* muito afastado: as etiquetas empilham-se */ t.setAttribute("transform", `translate(0 ${y})`); });
  }
  let pend = false; const agendar = () => { if(!pend){ pend = true; requestAnimationFrame(() => { pend = false; aplicar(); }); } };
  function ajustar(ate, minK){
    const b = svg.getBoundingClientRect(), lim = ate === undefined ? Math.max(...vis.map(s => s.g)) : ate;
    const sub = vis.filter(s => s.g <= lim);
    const x0 = Math.min(...sub.map(s => s.x)), x1 = Math.max(...sub.map(s => s.x)) + NW, y1 = lim * PITCH + NH + 40;
    let k = Math.min(1.1, (b.width - LAB - 16) / (x1 - x0), (b.height - 40) / y1);
    if(minK && k < minK){ k = minK; T.k = k; const alvo = vis.find(s => !P[s.id].privado && s.g <= lim) ? [...vis].sort((a, b) => a.g - b.g).find(s => !P[s.id].privado) : nos[0]; T.x = (b.width + LAB) / 2 - (alvo.x + NW / 2) * k; T.y = 30; aplicar(); return; }  // pequeno demais: aproxima e centra na primeira pessoa com nome
    T.k = k; T.x = LAB + (b.width - LAB - 8 - (x1 - x0) * k) / 2 - x0 * k; T.y = 30; aplicar();
  }
  function inicio(){  // sempre centrado no ponto de partida (ou no ramo em foco), com os cartões legíveis
    const b = svg.getBoundingClientRect(), topo = Math.max(...vis.map(s => s.g)), r = foco || nos[0];
    const x0 = Math.min(...vis.map(s => s.x)), x1 = Math.max(...vis.map(s => s.x)) + NW;
    const kTudo = Math.min((b.width - 24) / (x1 - x0), (b.height - 60) / (topo * PITCH + NH + 60));
    T.k = Math.min(1.1, Math.max(b.width < 600 ? 0.62 : 0.6, kTudo));
    T.x = b.width / 2 - (r.x + NW / 2) * T.k; T.y = 40; aplicar();
  }
  function zoom(f, mx, my){
    const b = svg.getBoundingClientRect(); if(mx === undefined){ mx = b.width / 2; my = b.height / 2; }
    const k = Math.min(4, Math.max(0.02, T.k * f));
    T.x = mx - (mx - T.x) * (k / T.k); T.y = my - (my - T.y) * (k / T.k); T.k = k; agendar();
  }
  function centrar(s){
    const b = svg.getBoundingClientRect(), k = Math.max(T.k, 0.8);
    T.k = k; T.x = (b.width + LAB) / 2 - (s.x + NW / 2) * k; T.y = (window.innerWidth < 900 ? b.height * 0.18 : b.height / 3) - (s.y + NH / 2) * k; aplicar();
  }
  function realcar(id, on){ (porId[id] || []).forEach(s => { if(s.gr) s.gr.classList.toggle("hl", on && porId[id].length > 1); }); }
  function mudar(fn, ancora){  // refaz a disposição mantendo um cartão no mesmo sítio do ecrã
    const ax = ancora ? T.x + ancora.x * T.k : 0, ay = ancora ? T.y + ancora.y * T.k : 0;
    fn(); desenhar_();
    if(ancora && vis.includes(ancora)){ T.x = ax - ancora.x * T.k; T.y = ay - ancora.y * T.k; aplicar(); }
  }
  function abrir(s){ mudar(() => { s.aberto = true; }, s); if(sel === s) escolher(s); }
  function recolher(s){ mudar(() => { s.aberto = false; }, s); if(sel === s) escolher(s); }
  function focar(n){
    mudar(() => {
      nos.forEach(a => a.emCam = false);
      if(!n || n === nos[0]){ foco = null; nos.forEach(a => a.aberto = a.g < prof); return; }
      foco = n; profF = 2; for(let a = n; a; a = a.par){ a.emCam = true; a.aberto = true; }
      sub(n, a => { a.aberto = a.g - n.g < profF; });
    }); inicio();
  }
  function geracoes(d){
    if(foco){ mudar(() => { profF = Math.max(1, Math.min(maxG - foco.g + 1, profF + d)); sub(foco, a => { a.aberto = a.g - foco.g < profF; }); }); if(d > 0) inicio(); return; }
    mudar(() => { prof = Math.max(1, Math.min(maxG, prof + d)); nos.forEach(s => s.aberto = s.g < prof); }); if(d > 0) inicio(); }
  function marcar(s){
    nos.forEach(a => { if(a.gr) a.gr.classList.remove("sel", "cam"); if(a.ed) a.ed.classList.remove("cam"); });
    s.gr.classList.add("sel");
    for(let a = s; a; a = a.par){ if(!a.gr) continue; a.gr.classList.add("cam"); if(a.ed){ a.ed.classList.add("cam"); g.appendChild(a.ed); } g.appendChild(a.gr); }
  }
  function escolher(s, ccentrar){
    sel = s; marcar(s);
    const p = P[s.id], rep = porId[s.id].length;
    const sub = s.g === 0 ? "Ponto de partida" : (s.g < GM.length ? `${nomeGer(s.g, p.sexo)} · ${s.g}.ª geração` : `${s.g}.ª geração`);
    let h = `<button class="fecha" aria-label="Fechar" onclick="ARV.fechar()">×</button><h2>${esc(p.nome)}</h2><div class="ger">${esc(sub)}${s.cert && CERT[s.cert] ? selo(s.cert) : ""}</div>`;
    if(datas(p)) h += `<div class="linha">${esc(datas(p))}</div>`; else if(!p.privado) h += `<div class="linha rot">Ainda sem datas conhecidas.</div>`;
    h += fichaCorpo(p);
    if(rep > 1) h += `<div class="linha" style="color:#8a5a00">Este antepassado aparece ${rep}× na árvore (famílias que se cruzam).</div>`;
    if(s.fim && s.g > 0) h += `<div class="linha" style="color:#b04a12">Aqui a linha pára: ainda não se conhecem os pais.</div>`;
    else if(s.total) h += `<div class="linha rot">${s.total} antepassado${s.total > 1 ? "s" : ""} por cima desta pessoa.</div>`;
    h += `<div class="acoes">${p.privado ? "" : `<button onclick="ARV.ficha('${s.id}')">Ver a ficha completa</button>`}` +
      (s.kids.length && s.g > 0 && s !== foco ? `<button onclick="ARV.focarSel()">Ver só este ramo</button>` : "") +
      (s.kids.length ? (s.aberto ? `<button onclick="ARV.recolher()">Esconder os antepassados</button>` : `<button onclick="ARV.abrirSel()">Mostrar os antepassados (+${s.total})</button>`) : "") +
      `<button onclick="ARV.centrarSel()">Centrar</button></div>`;
    document.getElementById("painel").innerHTML = h; document.getElementById("painel").hidden = false;
    document.getElementById("area").classList.add("com");
    if(ccentrar) centrar(s);
  }
  function fechar(){
    sel = null; nos.forEach(a => { if(a.gr) a.gr.classList.remove("sel"); });
    document.getElementById("painel").hidden = true; document.getElementById("area").classList.remove("com");
  }
  function escolherId(id){
    const lista = porId[id]; if(!lista) return false; mostrar("arvore");
    if(foco && !lista.some(a => vis.includes(a))) focar(null);  // a pessoa procurada pode estar fora do ramo em foco
    let s = lista.find(a => vis.includes(a));
    if(!s){ s = lista[0]; mudar(() => { for(let a = s.par; a; a = a.par) a.aberto = true; }); }  // abre o caminho até esta pessoa
    escolher(s, true); return true;
  }
  const ficha = id => { if(id !== atual){ hist.push(atual); atual = id; } mostrar("ficha"); window.scrollTo({top: 0}); };
  // zoom e arrastar (rato e toque); sem "pointer capture", para os cliques nos cartões funcionarem
  const ptrs = new Map(); let ult = null, ini = null;
  svg.addEventListener("wheel", e => { e.preventDefault(); const b = svg.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * 0.0015), e.clientX - b.left, e.clientY - b.top); }, {passive: false});
  svg.addEventListener("pointerdown", e => { ptrs.set(e.pointerId, [e.clientX, e.clientY]); if(ptrs.size === 1){ ini = [e.clientX, e.clientY]; arrastou = false; } ult = null; });
  window.addEventListener("pointermove", e => {
    if(!ptrs.has(e.pointerId)) return;
    const antes = ptrs.get(e.pointerId);
    if(ptrs.size === 1){
      if(!arrastou && Math.hypot(e.clientX - ini[0], e.clientY - ini[1]) < 6) return;
      arrastou = true; ptrs.set(e.pointerId, [e.clientX, e.clientY]);
      T.x += e.clientX - antes[0]; T.y += e.clientY - antes[1]; agendar();
    } else {
      ptrs.set(e.pointerId, [e.clientX, e.clientY]); arrastou = true;
      if(ptrs.size === 2){
        const [a, b2] = [...ptrs.values()], d = Math.hypot(a[0] - b2[0], a[1] - b2[1]), cx = (a[0] + b2[0]) / 2, cy = (a[1] + b2[1]) / 2;
        if(ult){ const bb = svg.getBoundingClientRect(), mx = cx - bb.left, my = cy - bb.top, k = Math.min(4, Math.max(0.02, T.k * d / ult.d));
          T.x = mx - (mx - T.x) * (k / T.k) + (cx - ult.cx); T.y = my - (my - T.y) * (k / T.k) + (cy - ult.cy); T.k = k; agendar(); }
        ult = {d, cx, cy};
      }
    }
  });
  const fim = e => { ptrs.delete(e.pointerId); ult = null; };
  window.addEventListener("pointerup", fim); window.addEventListener("pointercancel", fim);
  let larg = 0;  // ao abrir/fechar o painel a tela muda de largura: mantém o centro onde estava
  new ResizeObserver(() => { const w = svg.getBoundingClientRect().width; if(larg && Math.abs(w - larg) > 1){ T.x += (w - larg) / 2; agendar(); } larg = w; }).observe(svg);
  function mostrar(modo){
    const arv = modo === "arvore";
    document.getElementById("cima").hidden = !arv; document.getElementById("vista").hidden = arv;
    document.getElementById("navfic").hidden = modo !== "ficha";
    [["t-arv", "arvore"], ["t-fic", "ficha"], ["t-leque", "leque"], ["t-falta", "falta"], ["t-terras", "terras"]].forEach(([b, m]) => document.getElementById(b).className = m === modo ? "on" : "");
    if(modo === "ficha") desenhar();
    if(modo === "falta") document.getElementById("vista").innerHTML = misterios() + listaFalta();
    if(modo === "leque") leque();
    if(modo === "terras") document.getElementById("vista").innerHTML = listaTerras();
    if(arv && !feito){ feito = true; dados(); rotularLados(); desenhar_(); requestAnimationFrame(inicio); }
  }
  const ferr = document.getElementById("ferr");
  [["Ver tudo", () => ajustar(undefined, 0.08)], ["+ geração", () => geracoes(1)], ["− geração", () => geracoes(-1)], ["Abrir tudo", () => geracoes(999)], ["Imprimir", () => window.print()]].forEach(([n, f]) => {
    const b = document.createElement("button"); b.textContent = n; b.onclick = f; ferr.appendChild(b);
  });
  [["＋", "Aproximar", () => zoom(1.3)], ["－", "Afastar", () => zoom(1 / 1.3)], ["⌂", "Voltar ao início", () => inicio()]].forEach(([n, t, f]) => {
    const b = document.createElement("button"); b.textContent = n; b.title = t; b.setAttribute("aria-label", t); b.onclick = f; document.getElementById("flut").appendChild(b);
  });
  const conta = l => new Set(nos.filter(a => a.lado === l).map(a => a.id)).size;  // pessoas diferentes (um antepassado repetido conta uma vez)
  const lados = document.createElement("div"); lados.className = "ferr"; lados.id = "lados"; ferr.parentNode.insertBefore(lados, ferr);
  const botLado = [["Os dois lados", null], ["", "p"], ["", "m"]].map(([n, l]) => {
    const b = document.createElement("button"); b.textContent = n; b.dataset.lado = l || "";
    b.onclick = () => focar(l ? nos[0].kids.find(k => k.lado === l) : null); lados.appendChild(b); return b;
  });
  function rotularLados(){  // depois de dados(): só então se sabe quantos antepassados tem cada lado
    botLado.forEach(b => { const l = b.dataset.lado; if(!l) return; const tem = nos[0].kids.some(k => k.lado === l);
      b.hidden = !tem; b.textContent = `Só o lado ${l === "p" ? "do pai" : "da mãe"} (${conta(l)})`; });
    const t = new Set(nos.map(x => x.id)).size - 1, soma = conta("p") + conta("m");
    if(soma > t){ notaLados = `Alguns antepassados estão nos dois lados (famílias que se cruzam), por isso ${conta("p")} + ${conta("m")} passa dos ${t}.`; }
  }
  const dica = document.getElementById("nota"); const prof_ = document.createElement("span"); prof_.id = "prof"; dica.appendChild(prof_);
  document.getElementById("t-arv").onclick = () => mostrar("arvore");
  document.getElementById("t-fic").onclick = () => mostrar("ficha");
  document.getElementById("t-falta").onclick = () => mostrar("falta");
  document.getElementById("t-leque").onclick = () => mostrar("leque");
  document.getElementById("t-terras").onclick = () => mostrar("terras");
  window.addEventListener("resize", () => { if(feito && !document.getElementById("cima").hidden) aplicar(); });
  return {mostrar, escolherId, ficha, fechar, abrirSel: () => sel && abrir(sel), recolher: () => sel && recolher(sel), centrarSel: () => sel && centrar(sel), focarSel: () => sel && focar(sel)};
})();

desenhar();
ARV.mostrar("arvore");
</script>
</body>
</html>
"""


def caixa_contar(pessoas, raiz):
    """Caixa fechada com os destaques da família (só falecidos); vazia se não houver nenhum."""
    from destaques_familia import destaques  # importado aqui: destaques_familia também importa este ficheiro
    linhas = destaques(pessoas, raiz)[0]
    if not linhas:
        return ""
    itens = "".join(f"<li>{html.escape(linha)}</li>" for linha in linhas)
    return ('<details class="contar"><summary>✨ Para contar à família</summary>'
            f'<ul style="display:inline-block;text-align:left;margin:8px 0">{itens}</ul>'
            '<div class="sub">Só o que está no ficheiro. O que aparece entre [ ] ainda não está provado.</div></details>')


def main():
    ap = argparse.ArgumentParser(description="Gera uma árvore genealógica interativa em HTML.")
    ap.add_argument("json")
    ap.add_argument("saida")
    ap.add_argument("--raiz", required=True, help="id da pessoa onde a árvore começa")
    ap.add_argument("--titulo", default="A nossa família")
    ap.add_argument("--incluir-vivos", action="store_true", help="desliga a proteção de pessoas possivelmente vivas")
    ap.add_argument("--so-falecidos", action="store_true", help=argparse.SUPPRESS)  # compatibilidade; é o comportamento por defeito
    a = ap.parse_args()
    pessoas = ler(a.json)
    if a.raiz not in pessoas:
        raise SystemExit(f"A raiz '{a.raiz}' não existe no ficheiro.")
    prep = preparar(pessoas, not a.incluir_vivos)
    js = json.dumps(prep, ensure_ascii=False).replace("</", "<\\/")
    pagina = (PAGINA.replace("__CONTAR__", caixa_contar(pessoas, a.raiz))
              .replace("__GRAUS__", html.escape(texto_por_grau(contar_por_grau(pessoas, a.raiz))))
              .replace("__DADOS__", js)
              .replace("__RAIZ__", PREP_IDS[a.raiz])
              .replace("__CERTEZA__", json.dumps(CERTEZA, ensure_ascii=False))
              .replace("__TITULO__", html.escape(a.titulo)))
    with open(a.saida, "w", encoding="utf-8") as f:
        f.write(pagina)
    vivos = sum(1 for p in prep.values() if p.get("privado"))
    print(f"Árvore escrita: {a.saida} ({len(prep)} pessoas, {vivos} com dados privados)")
    if vivos:
        print(f"{vivos} pessoa(s) possivelmente viva(s) ficaram ocultas na página. Para uso só teu, junta --incluir-vivos.")
    print("Aviso: a proteção só esconde as pessoas dadas como possivelmente vivas. Revê as notas, curiosidades e fontes dos falecidos (podem citar vivos) antes de partilhar.")


if __name__ == "__main__":
    main()
