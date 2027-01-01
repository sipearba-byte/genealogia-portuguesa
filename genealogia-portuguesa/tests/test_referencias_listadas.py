from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def test_todas_as_referencias_estao_na_tabela_do_skill():
    texto = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    tabela = texto.split("## Ficheiros desta skill")[1]
    for f in sorted((SKILL / "references").glob("*.md")):
        assert f"references/{f.name}" in tabela, f.name


def test_guias_novos_existem():
    for nome in ("references/destinos-brasil-venezuela-eua.md", "references/fotografias.md",
                 "templates/prompt-para-qualquer-ia.md"):
        assert (SKILL / nome).is_file(), nome
