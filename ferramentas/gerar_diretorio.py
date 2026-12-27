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
    "comparar_leituras": "a ferramenta de comparação de leituras",
    "remover_verso": "a ferramenta de limpeza do verso",
    "nivelar_fundo": "a ferramenta de nivelamento do fundo",
    "ler_com_duvidas": "a ferramenta de leitura com dúvidas",
    "auditoria_arvore": "a ferramenta de auditoria da árvore",
    "amostra_cega": "a ferramenta de amostra cega",
    "json_para_gedcom": "a ferramenta de exportação GEDCOM",
    "gerar_arvore_html": "a ferramenta da árvore interativa",
    "conv_calendario": "a ferramenta de conversão de calendários",
    "verificar_ligacoes": "a ferramenta de verificação de ligações",
}
NOTA = ("> Esta edição não traz programas. Onde o texto fala de uma «ferramenta», faz o passo "
        "à mão ou escreve tu o código. A edição com as ferramentas está em "
        "https://github.com/sipearba-byte/genealogia-portuguesa\n")
LEIAME = """# genealogia-portuguesa

Skill para pesquisar antepassados em registos portugueses (continente, Madeira e Açores) com método de prova. Ajuda a encontrar os assentos, a lê-los e a não ligar a pessoa errada.

Portuguese genealogy skill for Claude: find parish and civil records, read old handwriting and prove each link before adding it to the tree.

Para começar, diz ao Claude o nome dos teus avós e a terra deles.

## Privacidade

Esta edição é só texto: não corre programas e não tem servidores. Não publiques dados de pessoas vivas.

## Serviços para onde podem ir dados / Services that may receive data

Quando pedes uma pesquisa, o Claude pode escrever nomes, datas e lugares nestes serviços, cada um com a sua política de privacidade. When you ask for a search, Claude may type names, dates and places into:

- FamilySearch (familysearch.org)
- DigitArq e arquivos distritais (digitarq.arquivos.pt), Torre do Tombo, tombo.pt
- Arquivo Regional da Madeira (ABM) e Cultura Açores (culturacores.azores.gov.pt)
- Outros arquivos, bibliotecas e sites de genealogia referidos nas skills, em Portugal e nos países de emigração / other archives and genealogy sites named in the skill
- O motor de pesquisa do teu agente / your agent's web search

Sites que proíbem agentes de IA, como o MyHeritage e o Geni, ficam para pesquisares tu. Sites that forbid AI agents, such as MyHeritage and Geni, are left for you to search yourself.

Mais / More: https://github.com/sipearba-byte/genealogia-portuguesa/blob/main/PRIVACY.md

Edição com ferramentas e exemplo: https://github.com/sipearba-byte/genealogia-portuguesa

Licença MIT.
"""


def adaptar(texto):
    # o bloco de instalação do kraken passa a uma frase
    texto = re.sub(r"```bash\n.*?\n```", "Instala o kraken e descarrega o modelo TraPrInq "
                   "(registo 14538271 do Zenodo) seguindo as instruções de cada projeto.",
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
    return texto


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
            texto = adaptar(f.read_text(encoding="utf-8"))
            if f.name == "SKILL.md":
                partes = texto.split("---\n", 2)
                texto = "---\n" + partes[1] + "---\n\n" + NOTA + partes[2]
            alvo.write_text(texto, encoding="utf-8")
    manifesto = json.loads((RAIZ / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    manifesto["skills"] = "./skills/"
    (destino / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (destino / ".claude-plugin/plugin.json").write_text(
        json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.copy(RAIZ / ".claude-plugin/icon.png", destino / ".claude-plugin/icon.png")
    shutil.copy(RAIZ / "LICENSE", destino / "LICENSE")
    (destino / "README.md").write_text(LEIAME, encoding="utf-8")


if __name__ == "__main__":
    gerar(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "diretorio")
