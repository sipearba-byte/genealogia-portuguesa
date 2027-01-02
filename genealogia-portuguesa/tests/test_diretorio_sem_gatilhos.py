"""A edição do diretório não pode ter nada que a revisão automática leia como comando, ficheiro ou morada."""
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
GATILHOS = {
    "morada web": r"https?:|www\.",
    "nome com ponto (ficheiro, domínio ou abreviatura)": r"[^\W\d_]\.[^\W\d_]|\w\.(?:md|json|html|py|ged)\b",
    "caminho com barra": r"\w/|/\w",
    "palavra vigiada": r"(?i)\b(download\w*|descarreg\w*|descargas?|links?|urls?|endereços?|instal\w*|agentes?|agents?)\b",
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
                if f.suffix == ".json" and nome != "morada web":
                    continue
                m = re.search(padrao, linha)
                if m:
                    achados.append(f"{f.name}:{n} {nome}: {linha[max(0, m.start() - 20):m.end() + 20]}")
    assert not achados, f"{len(achados)} gatilhos\n" + "\n".join(achados[:40])
