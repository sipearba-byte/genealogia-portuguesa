import random
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("PIL")
from PIL import Image, ImageDraw  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import remover_verso  # noqa: E402


def pagina(semente):
    """Traços aleatórios pretos em papel claro."""
    r = random.Random(semente)
    im = Image.new("L", (1024, 1024), 230)
    d = ImageDraw.Draw(im)
    for _ in range(600):
        x, y = r.randrange(40, 940), r.randrange(40, 980)
        d.line([x, y, x + r.randrange(10, 60), y + r.randrange(-15, 15)], fill=20, width=4)
    return im


def test_apaga_o_verso_e_conserva_a_frente():
    frente, verso = pagina(1), pagina(2)
    limpa_de_origem = np.asarray(frente, np.float32)
    passou = np.asarray(verso.transpose(Image.Transpose.FLIP_LEFT_RIGHT), np.float32)
    passou = np.roll(passou, (7, -11), (0, 1))  # as duas fotografias nunca coincidem ao pixel
    suja = np.minimum(limpa_de_origem, 230 - (230 - passou) * 0.3)
    saida, alinhados = remover_verso.limpar(Image.fromarray(suja.astype(np.uint8)), verso)
    saida = np.asarray(saida, np.float32)

    so_verso = (passou < 100) & (limpa_de_origem > 200)
    tinta_frente = limpa_de_origem < 100
    assert alinhados > 0.5
    assert saida[so_verso].mean() > suja[so_verso].mean() + 40
    assert saida[tinta_frente].mean() < 60


def test_recorte_em_fracoes():
    assert remover_verso.recortar(Image.new("L", (100, 50)), "0.5,0,1,1").size == (50, 50)


def test_verso_fotografado_torto():
    frente, verso = pagina(1), pagina(2)
    limpa = np.asarray(frente, np.float32)
    passou = np.asarray(verso.transpose(Image.Transpose.FLIP_LEFT_RIGHT), np.float32)
    suja = np.minimum(limpa, 230 - (230 - passou) * 0.3)
    torto = verso.rotate(1.25, Image.BILINEAR, fillcolor=230, translate=(17, -23))
    saida, _ = remover_verso.limpar(Image.fromarray(suja.astype(np.uint8)), torto)
    saida = np.asarray(saida, np.float32)
    so_verso = (passou < 100) & (limpa > 200)
    assert saida[so_verso].mean() > suja[so_verso].mean() + 30
    assert saida[limpa < 100].mean() < 60


def test_pagina_que_nao_e_o_verso_nao_mexe():
    frente = pagina(1)
    saida, alinhados = remover_verso.limpar(frente, pagina(3))
    assert alinhados == 0
    assert np.array_equal(np.asarray(saida), np.asarray(frente))


def test_verso_mais_escuro_que_a_frente():
    frente, verso = pagina(1), pagina(2)
    limpa = np.asarray(frente.point(lambda v: 90 if v < 100 else v), np.float32)   # frente desbotada
    passou = np.asarray(verso.transpose(Image.Transpose.FLIP_LEFT_RIGHT), np.float32)
    passou = np.roll(passou, (9, -14), (0, 1))
    suja = np.minimum(limpa, 230 - (230 - passou) * 0.95)      # manchas quase negras
    saida, alinhados = remover_verso.limpar(Image.fromarray(suja.astype(np.uint8)), verso)
    saida = np.asarray(saida, np.float32)
    so_verso = (passou < 100) & (limpa > 200)
    assert alinhados > 0.5
    assert saida[so_verso].mean() > suja[so_verso].mean() + 60
    assert saida[limpa < 100].mean() < 130
