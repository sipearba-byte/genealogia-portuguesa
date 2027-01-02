"""A edição do diretório não pode ter nada que a revisão automática leia como comando, ficheiro ou morada."""
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
GATILHOS = {
    "morada web": r"https?:|www\.",
    "nome com ponto (ficheiro, domínio ou abreviatura)": r"[^\W\d_]\.[^\W\d_]|\w\.(?:md|json|html|py|ged)\b",
    "barra": r"/",
    "palavra vigiada": r"(?i)\b(download\w*|descarreg\w*|descargas?|links?|urls?|endereços?|instal\w*|\w*agentes?|\w*agents?|pdfs?|readme|cargo)\b",
    "dois pontos colados (lê-se como esquema)": r"\w:\w",
    "código, variável, ligação ou marca": r"`|\$[A-Za-z({]|&#|\]\(|<[A-Za-z!/]|[{}]|@\w",
}


def test_edicao_do_diretorio_sem_gatilhos(tmp_path):
    subprocess.run([sys.executable, str(RAIZ / "ferramentas/gerar_diretorio.py"), str(tmp_path / "d")], check=True)
    achados = []
    for f in sorted((tmp_path / "d").rglob("*")):
        if not f.is_file() or f.suffix == ".png" or f.name == "LICENSE":
            continue
        for n, linha in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for nome, padrao in GATILHOS.items():
                if f.suffix == ".json" and nome not in ("morada web", "barra"):
                    continue
                m = re.search(padrao, linha)
                if m:
                    achados.append(f"{f.name}:{n} {nome}: {linha[max(0, m.start() - 20):m.end() + 20]}")
    assert not achados, f"{len(achados)} gatilhos\n" + "\n".join(achados[:40])


def test_manifesto_do_diretorio_so_com_o_preciso(tmp_path):
    subprocess.run([sys.executable, str(RAIZ / "ferramentas/gerar_diretorio.py"), str(tmp_path / "d")], check=True)
    manifesto = json.loads((tmp_path / "d/.claude-plugin/plugin.json").read_text(encoding="utf-8"))
    assert set(manifesto) <= {"name", "description", "version", "author", "license", "keywords"}


def test_cada_nome_entre_aspas_de_ficheiro_existe(tmp_path):
    subprocess.run([sys.executable, str(RAIZ / "ferramentas/gerar_diretorio.py"), str(tmp_path / "d")], check=True)
    ficheiros = {f.stem for f in (tmp_path / "d").rglob("*") if f.is_file()}
    originais = {f.stem for f in (RAIZ / "genealogia-portuguesa").rglob("*.md")}
    for f in (tmp_path / "d").rglob("*.md"):
        for nome in re.findall(r"«([a-z0-9]+(?:-[a-z0-9]+)+)»", f.read_text(encoding="utf-8")):
            assert nome not in originais or nome in ficheiros, f"{f.name} aponta para {nome}, que não está"


def test_edicao_do_diretorio_avisa_que_na_travessa_pesquisa_a_pessoa(tmp_path):
    subprocess.run([sys.executable, str(RAIZ / "ferramentas/gerar_diretorio.py"), str(tmp_path / "d")], check=True)
    receita = (tmp_path / "d/skills/genealogia-portuguesa/references/madeira-abm-por-endereco.md").read_text(encoding="utf-8")
    assert "Na Travessa é sempre a pessoa que pesquisa" in receita
