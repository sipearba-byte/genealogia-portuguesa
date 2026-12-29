import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def ficheiros(pasta):
    return {p.relative_to(pasta): p.read_bytes() for p in pasta.rglob("*") if p.is_file()}


def test_edicao_do_diretorio_em_dia(tmp_path):
    """Se falhar, corre: python3 ferramentas/gerar_diretorio.py"""
    subprocess.run([sys.executable, str(RAIZ / "ferramentas/gerar_diretorio.py"), str(tmp_path / "d")], check=True)
    assert ficheiros(tmp_path / "d") == ficheiros(RAIZ / "diretorio")


def test_texto_do_diretorio_sem_nomes_de_imagem():
    padrao = re.compile(r"\.(png|jpe?g|gif|webp|svg|ico|bmp|tiff?)\b", re.I)
    for f in (RAIZ / "diretorio").rglob("*"):
        if f.is_file() and f.suffix != ".png":
            achado = padrao.search(f.read_text(encoding="utf-8"))
            assert not achado, f"{f}: {achado.group(0)}"


def test_texto_do_diretorio_sem_comandos_nem_codigos():
    padrao = re.compile(r"`|(?<![\w-])--[a-z]|%[0-9A-F]{2}|[?&][A-Za-z_.]+=|\{|\$")
    for f in (RAIZ / "diretorio").rglob("*.md"):
        achado = padrao.search(f.read_text(encoding="utf-8"))
        assert not achado, f"{f}: {achado.group(0)}"


def test_skills_do_diretorio_sem_moradas_nem_ligacoes():
    padrao = re.compile(r"https?:|www\.|\]\(|@[\w-]+\.|\b(links?|downloads?)\b|\.(pt|com|org|net|gov|eu|br|edu|mo)\b", re.I)
    for f in (RAIZ / "diretorio/skills").rglob("*"):
        if f.is_file():
            achado = padrao.search(f.read_text(encoding="utf-8"))
            assert not achado, f"{f}: {achado.group(0)}"


def test_leiame_e_manifesto_do_diretorio_sem_moradas():
    leiame = (RAIZ / "diretorio/README.md").read_text(encoding="utf-8")
    achado = re.search(r"https?:|www\.|\]\(|\.(pt|com|org|net|gov|eu)\b", leiame, re.I)
    assert not achado, achado.group(0)
    manifesto = json.loads((RAIZ / "diretorio/.claude-plugin/plugin.json").read_text(encoding="utf-8"))
    assert "repository" not in manifesto and "homepage" not in manifesto
