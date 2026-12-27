import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("PIL")
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import realcar_nitidez  # noqa: E402


def test_guarda_o_traco_nitido_e_apaga_a_mancha_desfocada():
    mancha = Image.new("L", (300, 200), 220)
    ImageDraw.Draw(mancha).rectangle([160, 60, 240, 140], fill=80)
    im = mancha.filter(ImageFilter.GaussianBlur(8))
    ImageDraw.Draw(im).line([60, 40, 60, 160], fill=60, width=2)
    saida = np.asarray(realcar_nitidez.realcar(im, escala=1), np.float32)
    assert saida[100, 60] < 100    # traço fino fica escuro
    assert saida[100, 200] > 200   # centro da mancha fica claro
