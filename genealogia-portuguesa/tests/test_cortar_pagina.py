import math
import subprocess
import sys
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "cortar_pagina.py"


def cortar(tmp_path, tamanho, *extra):
    pagina = tmp_path / "pagina.png"
    Image.new("L", tamanho, 255).save(pagina)
    subprocess.run([sys.executable, str(SCRIPT), str(pagina), str(tmp_path / "t.png"), *extra], check=True)
    return [Image.open(p).size for p in sorted(tmp_path.glob("t-*.png"))]


def tokens(w, h):
    return math.ceil(w / 28) * math.ceil(h / 28)


def test_cada_tira_cabe_sem_o_modelo_reduzir(tmp_path):
    tiras = cortar(tmp_path, (2400, 3600))
    assert len(tiras) > 1
    for w, h in tiras:
        assert w == 2400
        assert max(w, h) <= 2576 and tokens(w, h) <= 4784


def test_as_tiras_cobrem_a_pagina_toda_com_sobreposicao(tmp_path):
    tiras = cortar(tmp_path, (2000, 5000))
    assert sum(h for _, h in tiras) > 5000


def test_limite_menor_da_mais_tiras(tmp_path):
    grandes = cortar(tmp_path, (2000, 3000))
    for p in tmp_path.glob("t-*.png"):
        p.unlink()
    assert len(cortar(tmp_path, (2000, 3000), "--limite", "1568")) > len(grandes)


def test_pagina_mais_larga_que_o_limite_parte_ao_meio(tmp_path):
    tiras = cortar(tmp_path, (4000, 3000))
    for w, h in tiras:
        assert max(w, h) <= 2576 and tokens(w, h) <= 4784
    assert max(w for w, _ in tiras) < 4000


def test_pagina_pequena_fica_inteira(tmp_path):
    assert cortar(tmp_path, (900, 1200)) == [(900, 1200)]
