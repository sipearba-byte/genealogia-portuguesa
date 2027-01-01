import json
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from gerar_arvore_html import indexar, preparar  # noqa: E402


def test_arvore_grande_sem_datas_nao_demora(tmp_path):
    pessoas = [{"id": str(i), "nome": f"Pessoa Numero {i} Silva", "notas": "Texto longo sem ninguém.",
                **({"pai": str(2 * i + 1)} if 2 * i + 1 < 2500 else {}),
                **({"mae": str(2 * i + 2)} if 2 * i + 2 < 2500 else {})} for i in range(2500)]
    for p in pessoas[1200:]:
        p["obito"] = {"data": "1800"}
    f = tmp_path / "a.json"
    f.write_text(json.dumps(pessoas), encoding="utf-8")
    t = time.time()
    subprocess.run([sys.executable, str(SCRIPTS / "gerar_arvore_html.py"), str(f), str(tmp_path / "a.html"),
                    "--raiz", "0"], check=True, capture_output=True)
    assert time.time() - t < 25


def um(**extra):
    return indexar([{"id": "1", "nome": "Ana", "nascimento": {"data": "1800"}, **extra}])


def test_fotografia_so_de_caminho_seguro():
    assert next(iter(preparar(um(foto="fotos/ana.jpg"), True).values()))["foto"] == "fotos/ana.jpg"
    for mau in ("javascript:alert(1)", "/etc/x.png", "file:///a.jpg"):
        assert "foto" not in next(iter(preparar(um(foto=mau), True).values()))


def test_fotografia_de_quem_pode_estar_vivo_nao_passa():
    p = indexar([{"id": "1", "nome": "Rui", "nascimento": {"data": "2000"}, "foto": "rui.jpg"}])
    assert "foto" not in next(iter(preparar(p, True).values()))
