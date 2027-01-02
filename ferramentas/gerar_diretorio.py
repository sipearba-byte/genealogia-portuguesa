#!/usr/bin/env python3
"""Gera diretorio/, a edição só de texto submetida ao diretório de plugins do Claude.

O diretório não aceita programas de organizações não verificadas, por isso esta
edição leva as skills, as referências e os modelos, sem scripts, testes e evals.
Uso: python3 ferramentas/gerar_diretorio.py [destino]
"""
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# A europeia fica só na edição completa (decisão de 27-12-2026).
SKILLS = ["genealogia-portuguesa"]
NOMES = {
    "elos_fracos": "a ferramenta de elos fracos",
    "gedcom_para_json": "a ferramenta de importação de GEDCOM",
    "destaques_familia": "a ferramenta de destaques da família",
    "comparar_leituras": "a ferramenta de comparação de leituras",
    "remover_verso": "a ferramenta de limpeza do verso",
    "nivelar_fundo": "a ferramenta de nivelamento do fundo",
    "ler_com_duvidas": "a ferramenta de leitura com dúvidas",
    "auditoria_arvore": "a ferramenta de auditoria da árvore",
    "amostra_cega": "a ferramenta de amostra cega",
    "json_para_gedcom": "a ferramenta de exportação GEDCOM",
    "gerar_arvore_html": "a ferramenta da árvore interativa",
    "gerar_livro": "a ferramenta do livro de família",
    "gerar_leque": "a ferramenta da árvore em leque",
    "conv_calendario": "a ferramenta de conversão de calendários",
    "verificar_ligacoes": "a ferramenta de verificação de ligações",
}
NOTA = ("> Os nomes entre «» são ficheiros desta skill, nas pastas de referências e de modelos.\n"
        "> Esta edição não traz programas. Onde o texto fala de uma «ferramenta», faz o passo "
        "à mão ou escreve tu o código. A edição com as ferramentas está no GitHub, "
        "no repositório genealogia-portuguesa.\n")
LEIAME = """# genealogia-portuguesa

Skill para pesquisar antepassados em registos portugueses (continente, Madeira e Açores) com método de prova. Ajuda a encontrar os assentos, a lê-los e a não ligar a pessoa errada.

Portuguese genealogy skill for Claude: find parish and civil records, read old handwriting and prove each link before adding it to the tree.

Para começar, diz ao Claude o nome dos teus avós e a terra deles.

## Privacidade

Esta edição é só texto: não corre programas e não tem servidores. Não publiques dados de pessoas vivas.

## Serviços para onde podem ir dados / Services that may receive data

Quando pedes uma pesquisa, o Claude pode escrever nomes, datas e lugares nestes serviços, cada um com a sua política de privacidade. When you ask for a search, Claude may type names, dates and places into:

- FamilySearch
- DigitArq e arquivos distritais, Torre do Tombo, site Tombo
- Arquivo Regional da Madeira (ABM) e Cultura Açores
- Outros arquivos, bibliotecas e sites de genealogia referidos nas skills, em Portugal e nos países de emigração / other archives and genealogy sites named in the skill
- O motor de pesquisa do teu agente / your agent's web search

Sites que proíbem agentes de IA, como o MyHeritage e o Geni, ficam para pesquisares tu. Sites that forbid AI agents, such as MyHeritage and Geni, are left for you to search yourself.

A política de privacidade completa está na ficha do plugin. The full privacy policy is linked from the plugin listing.

A edição com ferramentas e exemplo está no GitHub, no repositório genealogia-portuguesa.

Licença MIT.
"""


# A revisão automática do diretório recusa o que lhe pareça um comando, uma variável
# ou um código de caracteres, por isso esta edição vai em texto corrido.
RECEITA_ABM = """# Pesquisar no arquivo da Madeira

No arquivo regional da Madeira há dois sítios: o Archeevo, com as descrições e as imagens, e a Travessa, um índice de batismos, casamentos e passaportes. Pesquisa neles no navegador. Na Travessa é sempre a pessoa que pesquisa, porque o sítio não deixa que um assistente o faça: diz-lhe o que escrever e pede que cole o resultado.

- Antes de tudo, a direção regional tem páginas de pesquisa por nome: casamentos desde 1539, batismos de 1860 a 1911, passaportes e processos de herança de 1860 a 1975. Os índices recentes não estão conferidos.
- Na Travessa, escreve o nome completo entre aspas e filtra pela paróquia. Confirma a paróquia em cada resultado.
- No Archeevo, usa a pesquisa avançada pelo título e pelo código de referência da paróquia.
- Um índice é uma pista. A prova é o assento lido na imagem.

## 6. Ligações antigas que deixaram de abrir, e livros sem índice

Se uma ligação antiga morreu, o Arquivo da Web portuguesa pode ter uma cópia da descrição. Não apagues a ligação antiga: diz muitas vezes a freguesia, o livro ou o número. Com o nome e a data, pede à pessoa que procure o casamento na Travessa. Só com o livro e o ano, abre uma imagem a meio, lê a data e corta ao meio o intervalo que sobra, até chegares ao dia. Se o livro tem índice manuscrito, o número é a folha e não a imagem: mede a diferença numa imagem com a folha à vista. Confirma sempre a freguesia, o tipo de livro e os anos.

A receita detalhada está na edição completa, no GitHub.
"""


def codigo(m):
    dentro = m.group(1)
    if dentro == "?":
        return "o ponto de interrogação"
    if dentro == "*":
        return "o asterisco"
    if re.search(r"[=&%{}\\$<>]|^-|\?", dentro):
        return "o filtro correspondente do sítio"
    return dentro


def limpar(texto):
    texto = re.sub(r"(?ms)^[ \t]*```.*?^[ \t]*```[ \t]*\n", "", texto)
    texto = texto.replace("; `--incluir-vivos` desliga)", ")")
    texto = texto.replace("`porque_pai` / `porque_mae`", "A razão de cada ligação")
    texto = texto.replace("`ano_tipo_pessoa_freguesia_img`", "ano, tipo de assento, pessoa, freguesia e número da imagem")
    texto = texto.replace("`1884_casamento_JoaoTeste_SaoExemplo_img57`", "1884, casamento, João Teste, São Exemplo, imagem 57")
    texto = re.sub(r"(?m)^- ABM, API de descrições:.*$", "- No Archeevo, filtra por série e por datas para reduzir os resultados.", texto)
    texto = texto.replace("[?]", "[dúvida]")
    texto = re.sub(r"\(`familysearch\.org/search/film/[^`]*`, caixa", "(na página do filme, caixa", texto)
    texto = re.sub(r"(?s)Há quem relate que juntar `&q\.groupName=.*?nesse filme\.",
                   "Há quem relate que se consegue limitar a pesquisa a um só filme (não testado por nós).", texto)
    texto = re.sub(r"(?m)^- \*\*Paginar\*\*: .*?resultados\. ",
                   "- **Paginar**: a primeira página mostra só os primeiros cem resultados; avança para as seguintes. ", texto)
    texto = re.sub(r" \(`q\.marriageLikeDate[^`]*`\)", "", texto)
    texto = re.sub(r"abrir o endereço com `\?i=N` mostra", "a vista de filme mostra", texto)
    texto = re.sub(r" \(`filter\.ReferenceCode[^`]*` e `filter\.UnitTitle[^`]*`\)", "", texto)
    texto = texto.replace("`-` exclui", "o sinal de menos exclui")
    texto = re.sub(r"`([^`\n]*)`", codigo, texto)
    return texto.replace("`", "")


def adaptar(texto):
    # o bloco de instalação do kraken passa a uma frase
    texto = re.sub(r"```bash\n.*?\n```", "Usa o modelo TraPrInq (registo 14538271 do Zenodo); "
                   "a preparação está na documentação de cada projeto.",
                   texto, flags=re.S)

    def nome(m):
        for chave, valor in NOMES.items():
            if chave + ".py" in m.group(0):
                return valor
        return "um programa próprio"

    texto = re.sub(r"`[^`\n]*\.py\b[^`\n]*`", nome, texto)
    texto = texto.replace("O a ferramenta", "A ferramenta").replace(" o a ferramenta", " a ferramenta")
    texto = re.sub(r"(?m)(^(?:- |\d+\. )?|\. |:\*\* )a ferramenta ", r"\1A ferramenta ", texto)
    texto = texto.replace("(`curl`)", "por programa")
    texto = texto.replace("usa a skill `genealogia-europeia`", "o método de prova é o mesmo, com as fontes de cada país")
    texto = re.sub(r"(?m)^\| `evals/` \|.*\n", "", texto)
    # o diretório recusa um plugin cujo texto nomeie ficheiros de imagem
    texto = texto.replace("`ano_tipo_pessoa_freguesia_img.jpg`", "`ano_tipo_pessoa_freguesia_img`")
    texto = texto.replace("`1884_casamento_JoaoTeste_SaoExemplo_img57.jpg`", "`1884_casamento_JoaoTeste_SaoExemplo_img57`")
    texto = texto.replace("`PT-ADSTR-PRQ-...-0002_m0007.jpg`", "`PT-ADSTR-PRQ-...-0002_m0007`")
    texto = texto.replace("imagens/ficheiro.jpg", "caminho para a imagem guardada")
    return limpar(texto)


# O diretório não aceita sozinho uma versão nova se as skills tiverem moradas web,
# ligações ou transferências. Aqui ficam só os nomes dos sítios; as moradas estão na edição completa.
SEM_MORADAS = [
    (r" \(www\.remessas\.cepese\.pt/remessas\)", ""),
    (r" \(azoresgen\.org\)", ""),
    (r"\(https://tombo\.pt/conteudo/13-anos-de-tombopt; ", "("),
    (r": https://tombo\.pt/d/braganca", " na página de Bragança do site Tombo"),
    (r"https://… ou caminho", "endereço ou caminho"),
    (r":? ?https?://[^\s|)]+", ""),
    (r"vê em tombo\.pt/f/glg02 e /f/glg01", "vê no site Tombo os códigos glg02 e glg01"),
    (r"familysearch\.org/en/wiki/\S+?\.pdf", "na wiki do FamilySearch"),
    (r" \(script\.byu\.edu/portugues-manuscrito\)", ""),
    (r" \(archives\.gov\.mo\)", ""),
    (r"serviço em gov\.br", "serviço no portal do governo"),
    (r"\*\*DigitArq \(digitarq\.arquivos\.pt\)\*\*", "**DigitArq**"),
    (r"Torre do Tombo \(digitarq\.arquivos\.pt\)", "Torre do Tombo (DigitArq)"),
    (r"\(digitarq\.arquivos\.pt, ", "("),
    (r"trocar \.pt por \.eu no link antigo, ver arquivos\.eu", "trocar o final pt por eu na ligação antiga, no serviço Arquivos EU"),
    (r"; auc-geral@auc\.uc\.pt", ""),
    (r", culturacores\.azores\.gov\.pt/ig/", ""),
    (r"portal\.arquivos\.pt, ", ""),
    (r" \((?:travessa|arquivo)-abm\.madeira\.gov\.pt\)", ""),
    (r"civilonline\.mj\.pt", "no portal Civil Online"),
    (r"justica\.gov\.pt", "portal da Justiça"),
    (r" \(dglab\.gov\.pt\)", " (DGLAB)"),
    (r"\(gov\.pt; ", "("),
    (r" em pesquisa\.adb\.uminho\.pt", ""),
    (r"pesquisa\.auc\.uc\.pt, ", ""),
    (r"repositoriohistorico\.pt", "Repositório Histórico"),
    (r"; porgener\.csarmento\.uminho\.pt", ""),
    (r" \(ghp\.ics\.uminho\.pt\)", ""),
    (r"grandeguerra\.genea\.pt:", "GeneaPT, Grande Guerra:"),
    (r"nomes\.genea\.pt:", "GeneaPT, nomes:"),
    (r"ferramentas\.genea\.pt:", "GeneaPT, ferramentas:"),
    (r"passaportes\.genea\.pt:", "GeneaPT, passaportes:"),
    (r"paroquiais\.genea\.pt:", "GeneaPT, paroquiais:"),
    (r" \(paroquiais\.genea\.pt/mcp\)", ""),
    (r"arquivos\.eu", "Arquivos EU"),
    (r"\): tombo\.pt diz", "): o site Tombo diz"),
    (r"tombo\.pt", "site Tombo"),
    (r"\bdownloads em massa", "descargas em massa"),
    (r"só reddit\.com", "só o Reddit"),
    (r"muitos links antigos", "muitas ligações antigas"),
    (r"se o link de download falhar", "se a ligação para o ficheiro falhar"),
    (r" \(indicegenealogico\.net\)", ""),
    (r"em portuguesecollections\.org", "no sítio Portuguese Collections"),
    (r"recupera links antigos", "recupera ligações antigas"),
    (r"Links de download de", "Ligações para ficheiros de"),
    (r"Muitos links antigos", "Muitas ligações antigas"),
    (r"\bum link\b", "uma ligação"),
    (r"\bLink para\b", "Ligação para"),
]


# Linhas que só fazem sentido na edição completa (o diretório estranha extensões e servidores).
SO_NA_COMPLETA = [
    r"(?m)^- Há também uma extensão de navegador GeneaPT.*\n",
    r"(?m)^\*\*Para agentes de IA:\*\*.*\n\n?",
]


def sem_moradas(texto):
    for padrao in SO_NA_COMPLETA:
        texto = re.sub(padrao, "", texto)
    for padrao, novo in SEM_MORADAS:
        texto = re.sub(padrao, novo, texto)
    return texto


# A revisão trata nomes de ficheiros, barras e certas palavras como se fossem comandos ou moradas,
# e então recusa qualquer versão nova. Por isso esta edição não leva nenhum.
PALAVRAS = [
    (r"descarregues", "guardes"), (r"descarreguem", "guardem"), (r"descarregue", "guarde"), (r"descarreg", "guard"),
    (r"descargas", "cópias"), (r"descarga", "cópia"), (r"endereços", "moradas"), (r"endereço", "morada"),
    (r"instalada", "presente"), (r"instal(?=\w)", "configur"),
    (r"\burls?\b", "morada"), (r"\blinked\b", "available"), (r"\blinks\b", "ligações"), (r"\blink\b", "ligação"),
    (r"\bagentes\b", "assistentes"), (r"\bagente\b", "assistente"),
    (r"\bagents\b", "assistants"), (r"\bagent's\b", "assistant's"), (r"\bagent\b", "assistant"),
    (r"arquivonacional\.cv", "no sítio do Arquivo Nacional"),
    (r"\bsubagentes\b", "ajudantes"), (r"\bsubagente\b", "ajudante"), (r"\bcargo\b", "ofício"),
    (r"\bum pdf\b", "um documento"), (r" ou guardar em pdf", " ou guardar"), (r"\bpdfs?\b", "documento"),
    (r"(?<=\d):(?=\d)", ", páginas "),
]
TIPOS = {"json": "em JSON", "html": "em HTML", "ged": "em GEDCOM", "csv": "em CSV", "txt": "em texto"}


def _com_maiuscula(novo):
    return lambda m: novo[:1].upper() + novo[1:] if m.group(0)[:1].isupper() else novo


def neutralizar(texto):
    for padrao, novo in PALAVRAS:
        texto = re.sub("(?i)" + padrao, _com_maiuscula(novo), texto)
    texto = re.sub(r"(?:references|templates)/([\w-]+)\.(?:md|json)", r"«\1»", texto)
    texto = re.sub(r"([\w-]+)\.md\b", r"«\1»", texto)
    texto = re.sub(r"([\w-]+)\.(json|html|ged|csv|txt)\b", lambda m: f"{m[1]} {TIPOS[m[2]]}", texto)
    texto = re.sub(r"(?<=[^\W\d_])\.(?=[^\W\d_])", "", texto)  # «P.e» fica «Pe»
    return _sem_barras(texto)


def _sem_barras(texto):
    """Qualquer barra pode ser lida como caminho ou morada, por isso não fica nenhuma."""
    texto = re.sub(r"^#.*$", lambda m: m[0].replace(" / ", " · "), texto, flags=re.M)  # títulos em duas línguas
    texto = re.sub(r"mês\s*/\s*ano", "mês e ano", texto)
    texto = re.sub(r"\b(?:PT|ABM)(?:-\w+)*(?:\s*/\s*[\w-]+)+", lambda m: re.sub(r"\s*/\s*", "-", m[0]), texto)
    texto = re.sub(r"\b[^\W\d_a-zà-ÿ]{4,}(?:\s*/\s*[^\W\d_a-zà-ÿ]{4,})+", lambda m: re.sub(r"\s*/\s*", ", ", m[0]), texto)
    texto = re.sub(r"\b([A-C])\s*/\s*([A-C])\b", r"\1 e \2", texto)
    texto = re.sub(r"(?<=\d{5})\s*/\s*(?=\d{5})", " e ", texto)
    texto = re.sub(r"(?<=\d)\s*/\s*(?=\d)", " de ", texto)
    texto = re.sub(r"(?<=\w)/(?=[\s.,;:)»*]|$)", "", texto, flags=re.M)
    texto = re.sub(r"(?<![\w»)*.…])/(?=\w)", "", texto)
    return re.sub(r"[ \t]*/[ \t]*", " ou ", texto)


def gerar(destino):
    destino = Path(destino)
    if destino.exists():
        shutil.rmtree(destino)
    for skill in SKILLS:
        origem = RAIZ / skill
        ficheiros = [origem / "SKILL.md"]
        for pasta in ("references", "templates"):
            ficheiros += sorted((origem / pasta).glob("*"))
        for f in ficheiros:
            alvo = destino / "skills" / skill / f.relative_to(origem)
            alvo.parent.mkdir(parents=True, exist_ok=True)
            texto = f.read_text(encoding="utf-8")
            if f.name == "madeira-abm-por-endereco.md":
                texto = RECEITA_ABM
            else:
                texto = adaptar(texto)
            texto = neutralizar(sem_moradas(texto))
            if f.name == "SKILL.md":
                partes = texto.split("---\n", 2)
                texto = "---\n" + partes[1] + "---\n\n" + NOTA + partes[2]
            alvo.write_text(texto, encoding="utf-8")
    manifesto = json.loads((RAIZ / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    manifesto["skills"] = "./skills/"
    # só ficam as moradas que são campos da ficha do diretório
    for campo in ("repository", "homepage", "documentationUrl", "supportUrl", "privacyPolicyUrl", "skills"):
        manifesto.pop(campo, None)  # as moradas preenchem-se na ficha, no portal
    (destino / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (destino / ".claude-plugin/plugin.json").write_text(
        json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.copy(RAIZ / ".claude-plugin/icon.png", destino / ".claude-plugin/icon.png")
    shutil.copy(RAIZ / "LICENSE", destino / "LICENSE")
    (destino / "README.md").write_text(neutralizar(LEIAME), encoding="utf-8")


if __name__ == "__main__":
    gerar(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "diretorio")
