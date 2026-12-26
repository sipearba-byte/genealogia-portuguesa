import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("PIL")
from PIL import Image, ImageDraw  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import nivelar_fundo  # noqa: E402


def test_reforca_tinta_desbotada_e_limpa_o_papel():
    im = Image.new("RGB", (400, 200), (200, 180, 140))
    d = ImageDraw.Draw(im)
    for x in range(20, 380, 30):
        d.line([x, 40, x, 160], fill=(175, 150, 110), width=4)
    saida = np.asarray(nivelar_fundo.nivelar(im), np.float32)
    assert saida[100, 20] < 100          # o traço fraco fica escuro
    assert saida[100, 35] > 235          # o papel fica branco
