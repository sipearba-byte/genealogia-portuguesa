#!/usr/bin/env python3
"""Auditoria de coerência de uma árvore genealógica em JSON.

Uso: python auditoria_arvore.py arvore.json

Formato: lista de pessoas (ou {"pessoas": [...]}) com os campos descritos em
references/provas-e-organizacao.md. Só usa a biblioteca padrão.
"""
import re
import sys
from collections import defaultdict
from datetime import date

from gerar_arvore_html import _SEM_TETO, _ano_mais_tardio, contar_por_grau, ler, texto_por_grau


VALIDOS = {"orig", "indice", "prob", "hip", "duv", "refut", "prov"}
MARGEM = 5  # anos de folga quando uma das datas é aproximada («c. 1829»)
# «bat. 1716-09-16» tem dia certo: o prefixo diz o acontecimento, não que a data é duvidosa.
DATA_COMPLETA = re.compile(r"\s*(?:(bat|batismo|b|nasc|n|fal|f|[oó]b|sep|cas)\.?\s+)?(\d{4})-(\d{2})-(\d{2})\s*", re.I)
EXPLICA_HOMONIMO = re.compile(r"hom[oó]nim|outra pessoa|pessoa diferente|morreu (em )?(crian|beb|pequen)|g[eé]meo", re.I)


def ano(valor):
    """Extrai o ano de '1781', '1781-03-02', 'c. 1781', {'data': ...}. Devolve (ano, aproximado)."""
    if isinstance(valor, dict):
        valor = valor.get("data")
    if not valor:
        return None, False
    s = str(valor)
    m = re.search(r"(\d{4})", s)
    if not m:
        return None, False
    aprox = bool(re.search(r"c\.|cerca|~|\?|ant|dep", s, re.I))
    return int(m.group(1)), aprox


def ano_obito(valor):
    """Como `ano`, mas para o óbito: «depois de 1950» não tem ano certo (None) e num intervalo conta o último."""
    s = str((valor.get("data") if isinstance(valor, dict) else valor) or "")
    if _SEM_TETO.search(s):
        return None, False
    if re.search(r"entre|\bou\b|d[eé]cada|\d{4}\s*[-/]\s*(?:\d{4}|\d{2}(?![-\d]))", s, re.I) \
            and not DATA_COMPLETA.fullmatch(s) and not re.fullmatch(r"\s*\d{4}-\d{2}\s*", s):
        tarde = _ano_mais_tardio(s)
        if tarde:
            return tarde, True
    return ano(valor)


def dia(valor):
    """A data completa ('1781-03-02') como date; None se faltar o mês ou o dia, ou se for aproximada."""
    if isinstance(valor, dict):
        valor = valor.get("data")
    m = DATA_COMPLETA.fullmatch(str(valor or ""))
    if not m:
        return None
    try:
        return date(*map(int, m.groups()[1:]))
    except ValueError:
        return None


def carregar(caminho):
    return ler(caminho)


def de_batismo(registo):
    """True se o nascimento registado é a data do batismo."""
    texto = registo.get("data") if isinstance(registo, dict) else registo
    m = DATA_COMPLETA.fullmatch(str(texto or ""))
    return bool((isinstance(registo, dict) and registo.get("tipo") == "batismo")
                or (m and (m.group(1) or "").lower() in ("bat", "batismo", "b")))


def aproximada(*valores):
    return any(ano(v)[1] for v in valores)


def nivel_de(diferenca, folga):
    """Uma impossibilidade dentro da folga das datas aproximadas é só um aviso."""
    return "AVISO" if diferenca <= folga else "ERRO"


def casou_com(p, outro):
    """Anos dos casamentos de `p`; se algum for com `outro`, só esses (há quem case duas vezes)."""
    com = [a for a, _ in (ano(c) for c in p.get("casamento", []) or [] if outro and c.get("conjuge") == outro) if a]
    return com or anos_casamento(p)


def anos_casamento(p):
    return [a for a, _ in (ano(c) for c in p.get("casamento", []) or []) if a]


def auditar(pessoas):
    avisos = []
    def aviso(nivel, pid, msg):
        avisos.append((nivel, pid, msg))

    for pid, p in pessoas.items():
        nasc, nasc_aprox = ano(p.get("nascimento"))
        obito, obito_aprox = ano_obito(p.get("obito"))
        casam = anos_casamento(p)
        casam_aprox = aproximada(*(p.get("casamento") or []))

        # Referências partidas
        for campo in ("pai", "mae"):
            ref = p.get(campo)
            if ref and ref not in pessoas:
                aviso("ERRO", pid, f"{campo} '{ref}' não existe no ficheiro")
        for c in p.get("casamento", []) or []:
            conj = c.get("conjuge")
            if conj and conj not in pessoas:
                aviso("ERRO", pid, f"cônjuge '{conj}' não existe no ficheiro")

        # Datas que não existem no calendário (31 de fevereiro, mês 13)
        for rotulo, ev in [("nascimento", p.get("nascimento")), ("óbito", p.get("obito"))] + \
                [("casamento", c) for c in p.get("casamento") or []]:
            texto = str((ev.get("data") if isinstance(ev, dict) else ev) or "")
            if DATA_COMPLETA.fullmatch(texto) and not dia(texto):
                aviso("ERRO", pid, f"a data de {rotulo} {texto.strip()} não existe no calendário")

        # Cronologia da própria pessoa
        if nasc and obito and obito < nasc:
            folga = MARGEM if nasc_aprox or obito_aprox else 0
            aviso(nivel_de(nasc - obito, folga), pid, f"óbito ({obito}) antes do nascimento ({nasc})")
        for a in casam:
            if nasc and a < nasc:
                folga = MARGEM if nasc_aprox or casam_aprox else 0
                aviso(nivel_de(nasc - a, folga), pid, f"casamento ({a}) antes do nascimento ({nasc})")
            elif nasc and a - nasc < 12 - (MARGEM if nasc_aprox or casam_aprox else 0):
                aviso("AVISO", pid, f"casou com {a - nasc} anos")
            if obito and a > obito:
                folga = MARGEM if obito_aprox or casam_aprox else 0
                aviso(nivel_de(a - obito, folga), pid, f"casamento ({a}) depois do óbito ({obito})")
        if nasc and obito and obito - nasc > 105 + (MARGEM if nasc_aprox or obito_aprox else 0):
            aviso("AVISO", pid, f"viveu {obito - nasc} anos — confirmar")

        # Relação com os pais
        for campo, minimo, maximo, comum in (("pai", 14, 75, 50), ("mae", 13, 52, 45)):
            ref = pessoas.get(p.get(campo) or "")
            if not ref or p.get(f"certeza_{campo}") == "refut":
                continue
            pnasc, pnasc_aprox = ano(ref.get("nascimento"))
            pobito, pobito_aprox = ano_obito(ref.get("obito"))
            idade_comum = False
            if nasc and pnasc:
                idade = nasc - pnasc
                folga = MARGEM if nasc_aprox or pnasc_aprox else 0
                idade_comum = minimo <= idade <= comum
                if idade < 0:
                    aviso(nivel_de(-idade, folga), pid, f"{campo} ({ref['id']}) nasceu depois do filho")
                elif idade < minimo - folga or idade > maximo + folga:
                    aviso("AVISO", pid, f"{campo} tinha {idade} anos ao nascimento — confirmar")
            if nasc and pobito:
                limite = pobito + (1 if campo == "pai" else 0)
                if nasc > limite:
                    folga_morte = MARGEM if nasc_aprox or pobito_aprox else 0
                    aviso(nivel_de(nasc - limite, folga_morte), pid, f"nasceu ({nasc}) depois da morte {'do pai' if campo == 'pai' else 'da mãe'} ({pobito})")
                else:
                    registo = p.get("nascimento")
                    ndia, odia = dia(registo), dia(ref.get("obito"))
                    batismo = de_batismo(registo)
                    # Pai: até ~10 meses depois (filho póstumo). Mãe: nunca depois; um batismo pode ser dias depois.
                    folga = 310 if campo == "pai" else (60 if batismo else 0)
                    if ndia and odia and (ndia - odia).days > folga:
                        aviso("ERRO", pid, f"nasceu ({ndia}) depois da morte {'do pai' if campo == 'pai' else 'da mãe'} ({odia})")
            # Gerações em falta
            # Se o pai ou a mãe tinha uma idade comum ao nascimento, a distância vem de um casamento tardio do filho.
            pcasam = casou_com(ref, p.get("mae" if campo == "pai" else "pai"))
            # Quem casou duas vezes: o filho nascido já no outro casamento pode ter a mãe (ou o pai) trocada.
            outro = p.get("mae" if campo == "pai" else "pai")
            antes = [(a, c.get("conjuge")) for c in ref.get("casamento", []) or []
                     for a in [ano(c)[0]] if a and nasc and not nasc_aprox and a < nasc]
            if outro and antes and max(antes, key=lambda x: x[0])[1] not in (outro, None, ""):
                quando, conjuge = max(antes, key=lambda x: x[0])
                quem = pessoas.get(conjuge, {}).get("nome", conjuge)
                aviso("AVISO", pid, f"nasceu em {nasc}, quando {'o pai' if campo == 'pai' else 'a mãe'} "
                                    f"estava casado com {quem} desde {quando}: confirma no batismo quem é "
                                    f"{'a mãe' if campo == 'pai' else 'o pai'}")
            # Com o nascimento conhecido, conta esse (há quem case tarde); sem ele, o casamento.
            if not idade_comum and pcasam:
                if nasc and not nasc_aprox and nasc - min(pcasam) > 40:
                    aviso("AVISO", pid, f"nasceu {nasc - min(pcasam)} anos depois do casamento dos pais — falta uma geração?")
                elif not nasc and casam and min(casam) - min(pcasam) > 60:
                    aviso("AVISO", pid, f"casou {min(casam) - min(pcasam)} anos depois dos pais — falta uma geração?")
            # Sexo
            sexo_esperado = "M" if campo == "pai" else "F"
            if ref.get("sexo") and ref["sexo"] != sexo_esperado:
                aviso("ERRO", pid, f"{campo} ({ref['id']}) tem sexo '{ref['sexo']}'")

        # Graus de certeza e níveis de prova
        factos = p.get("factos", []) or []
        niveis = {f.get("nivel") for f in factos}
        grupos = {f.get("grupo") or f.get("fonte") for f in factos if f.get("grupo") or f.get("fonte")}
        for campo in ("certeza_pai", "certeza_mae"):
            cod = p.get(campo)
            if not cod:
                continue
            if cod not in VALIDOS:
                aviso("AVISO", pid, f"{campo}='{cod}' não é um código conhecido ({', '.join(sorted(VALIDOS))})")
            if cod == "prov":
                aviso("AVISO", pid, f"{campo}='prov' é o código antigo: usa 'orig' (visto na imagem) ou 'indice'")
            if cod in ("orig", "prov") and factos and "imagem" not in niveis:
                aviso("AVISO", pid, f"{campo} está como provado no original, mas nenhum facto tem nivel 'imagem'")
            if cod in ("orig", "prov") and not factos:
                aviso("AVISO", pid, f"{campo} está como provado, mas a pessoa não tem factos com fonte")
            if cod == "prob" and len(grupos) < 2:
                aviso("AVISO", pid, f"{campo}='prob' com menos de dois grupos de prova independentes")

        # Ligação a si próprio / ao irmão
        if p.get("pai") == pid or p.get("mae") == pid:
            aviso("ERRO", pid, "é pai/mãe de si próprio")

    # Irmãos pela mãe com datas completas: entre 10 dias e 8 meses não há segunda gravidez.
    filhos = defaultdict(list)
    for pid, p in pessoas.items():
        d = dia(p.get("nascimento"))
        if d and p.get("mae") in pessoas and p.get("certeza_mae") != "refut":
            filhos[p["mae"]].append((d, str(pid)))
    for irmaos in filhos.values():
        irmaos.sort()
        for (d1, a), (d2, b) in zip(irmaos, irmaos[1:]):
            if 10 < (d2 - d1).days < 240:
                aviso("AVISO", f"{a} / {b}", f"filhos da mesma mãe com {(d2 - d1).days} dias de diferença — "
                      "um batismo tardio, outra mãe com o mesmo nome ou uma data mal lida?")

    # Possíveis duplicados
    por_nome = defaultdict(list)
    for pid, p in pessoas.items():
        por_nome[" ".join(p.get("nome", "").lower().split())].append(pid)
    for nome, ids in por_nome.items():
        if len(ids) < 2 or not nome:
            continue
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = pessoas[ids[i]], pessoas[ids[j]]
                na, na_aprox = ano(a.get("nascimento"))
                nb, nb_aprox = ano(b.get("nascimento"))
                # Duas datas de óbito diferentes: são duas pessoas (ninguém morre duas vezes).
                oa, ob = dia(a.get("obito")), dia(b.get("obito"))
                ya, ya_aprox = ano(a.get("obito"))
                yb, yb_aprox = ano(b.get("obito"))
                if (oa and ob and oa != ob) or (ya and yb and ya != yb and not (ya_aprox or yb_aprox)):
                    continue
                if EXPLICA_HOMONIMO.search(f"{a.get('notas') or ''} {b.get('notas') or ''}"):
                    continue  # já está explicado nas notas
                # O primeiro morreu antes de o segundo nascer: é o nome dado outra vez a um irmão.
                if na and nb and na != nb and not (na_aprox or nb_aprox):
                    morte, morte_aprox = ano((a if na < nb else b).get("obito"))
                    if morte and not morte_aprox and morte <= max(na, nb):
                        continue
                # Dois homónimos sem pais registados não são "os mesmos pais": numa árvore real
                # isso dava dezenas de falsos duplicados. Exige-se pelo menos um pai conhecido.
                mesmos_pais = ((a.get("pai"), a.get("mae")) == (b.get("pai"), b.get("mae"))
                               and (a.get("pai") or a.get("mae")))
                datas_perto = na and nb and abs(na - nb) <= 2
                if mesmos_pais and na and na == nb:
                    aviso("AVISO", f"{ids[i]} / {ids[j]}",
                          "mesmo nome, pais e ano — quase certo a mesma pessoa registada duas vezes")
                elif mesmos_pais and (datas_perto or not (na and nb)):
                    aviso("AVISO", f"{ids[i]} / {ids[j]}",
                          "mesmo nome e mesmos pais — duplicado, ou irmão que morreu em criança?")

    return list(dict.fromkeys(avisos))  # o pai e a mãe podem gerar a mesma frase


def antepassados(pessoas, raiz):
    """Conta quantas vezes cada antepassado aparece acima de `raiz`."""
    contagem = defaultdict(int)
    pilha = [raiz]
    while pilha:
        atual = pessoas[pilha.pop()]
        for campo in ("pai", "mae"):
            ref = atual.get(campo)
            if ref in pessoas and atual.get(f"certeza_{campo}") != "refut":
                contagem[ref] += 1
                pilha.append(ref)
    return contagem


def colapso(pessoas):
    """Escolhe como raiz a pessoa com mais antepassados e devolve os que entram mais de uma vez."""
    melhor, contagem_melhor = None, {}
    for pid in pessoas:
        c = antepassados(pessoas, pid)
        if len(c) > len(contagem_melhor):
            melhor, contagem_melhor = pid, c
    return melhor, {pid: n for pid, n in contagem_melhor.items() if n > 1}


# O que fazer com cada tipo de aviso: um principiante não sabe o que um aviso lhe pede.
O_QUE_FAZER = (
    ("menos de dois grupos", "procura um segundo documento independente (batismo de um irmão, óbito, passaporte) "
                             "ou, se só há o assento que nomeia os pais e foi visto na imagem, marca 'orig'."),
    ("não tem factos com fonte", "regista no campo 'factos' o documento que viste; sem ele, baixa o grau."),
    ("nenhum facto tem nivel", "vê a imagem e marca o facto com nivel 'imagem', ou usa 'indice'."),
    ("mesmo nome e mesmos pais", "compara as datas: um óbito em criança explica dois irmãos com o mesmo nome; "
                                 "senão, junta as duas fichas."),
    ("quase certo a mesma pessoa", "compara a referência do documento; só ficam as duas se forem gémeos com dois assentos."),
    ("código antigo", "troca 'prov' por 'orig' (visto na imagem) ou 'indice'."),
    ("confirmar", "relê as datas no assento; se estiverem certas, pode ser outra pessoa com o mesmo nome."),
    ("estava casado com", "lê o nome do pai e da mãe no batismo do filho e vê se o primeiro cônjuge já tinha morrido."),
    ("falta uma geração", "procura o casamento que falta entre as duas datas."),
)


def o_que_fazer(msg):
    return next((dica for trecho, dica in O_QUE_FAZER if trecho in msg), "")


def main():
    if len([a for a in sys.argv[1:] if a != "--todos"]) != 1:
        print(__doc__)
        sys.exit(1)
    pessoas = carregar([a for a in sys.argv[1:] if a != "--todos"][0])
    avisos = auditar(pessoas)
    certezas = defaultdict(int)
    for p in pessoas.values():
        for campo in ("certeza_pai", "certeza_mae"):
            if p.get(campo):
                certezas[p[campo]] += 1

    print(f"Pessoas: {len(pessoas)}")
    print("Ligações por grau de certeza: " +
          (", ".join(f"{k}={v}" for k, v in sorted(certezas.items())) or "nenhuma registada"))
    erros = [a for a in avisos if a[0] == "ERRO"]
    print(f"Erros: {len(erros)}   Avisos: {len(avisos) - len(erros)}\n")
    # Numa árvore real o mesmo aviso repete-se centenas de vezes e esconde os poucos que importam.
    # Por isso agrupa-se por tipo e mostram-se exemplos; --todos imprime a lista inteira.
    todos = "--todos" in sys.argv
    ordenados = sorted(avisos, key=lambda a: (a[0] != "ERRO", str(a[1])))
    def linha(nivel, pid, msg):
        nome = pessoas.get(pid, {}).get("nome", "")
        return f"[{nivel}] {pid} {('(' + nome + ')') if nome else ''}: {msg}"
    if todos:
        for nivel, pid, msg in ordenados:
            print(linha(nivel, pid, msg))
    else:
        tipos = defaultdict(list)
        for nivel, pid, msg in ordenados:
            # Pai e mãe pedem o mesmo trabalho: contam-se juntos.
            chave = (nivel, re.sub(r"'[^']*'", "'…'", re.sub(r"certeza_(pai|mae)", "certeza do pai ou da mãe", msg)))
            tipos[chave].append((nivel, pid, msg))
        for (nivel, chave), itens in sorted(tipos.items(), key=lambda x: -len(x[1])):
            print(f"[{nivel}] {len(itens)}x  {chave}")
            for a in itens[:3]:
                print("    " + linha(*a))
            if len(itens) > 3:
                print(f"    … mais {len(itens) - 3}. Para ver todos: --todos")
            if o_que_fazer(chave):
                print(f"    O que fazer: {o_que_fazer(chave)}")
            print()

    raiz, repetidos = colapso(pessoas)
    if raiz in pessoas:
        contas = contar_por_grau(pessoas, raiz)
        print(f"\nAntepassados de {raiz} ({pessoas[raiz].get('nome', '')}): {sum(contas.values())}, "
              f"pelo elo mais fraco do caminho: {texto_por_grau(contas)}")
    if repetidos:
        print(f"\nColapso de árvore acima de {raiz} ({pessoas[raiz].get('nome', '')}) "
              "— antepassados que entram mais de uma vez (normal quando casam parentes; não é erro):")
        ordem = sorted(repetidos.items(), key=lambda x: -x[1])
        for pid, n in ordem if todos else ordem[:10]:
            print(f"  {pid} ({pessoas[pid].get('nome', '')}): {n} vezes")
        if not todos and len(ordem) > 10:
            print(f"  … e mais {len(ordem) - 10}. Para ver todos: --todos")
    sem_pais = [pid for pid, p in pessoas.items() if not p.get("pai") and not p.get("mae")]
    print(f"\nPontas da árvore (sem pai nem mãe registados): {len(sem_pais)}")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
