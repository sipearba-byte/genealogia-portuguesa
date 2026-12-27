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
