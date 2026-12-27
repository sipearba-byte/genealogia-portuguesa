import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ler_com_duvidas as ler  # noqa: E402


def test_marca_so_as_palavras_que_mudam():
    saida = ler.marcar("Francisco Pires filho de Manoel", ["francisco Pereira filho de Manoel",
                                                        "Francisco Pires filho de Manoel"])
    assert saida == "Francisco Pires? filho de Manoel"


def test_grafias_antigas_contam_como_iguais():
    assert ler.marcar("Ioão da Vinha.", ["Joao da uinha"]) == "Ioão da Vinha."
