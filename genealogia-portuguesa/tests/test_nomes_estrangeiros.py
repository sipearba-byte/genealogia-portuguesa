"""Nomes de fora: romanizações entre parênteses no GEDCOM e transliterações do cirílico."""
import json
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from grafias import grafias  # noqa: E402


def gedcom(tmp_path, nome):
    (tmp_path / "a.json").write_text(json.dumps({"pessoas": [{"id": "I1", "nome": nome, "obito": "1999"}]}), encoding="utf-8")
    subprocess.run([sys.executable, str(SCRIPTS / "json_para_gedcom.py"), str(tmp_path / "a.json"), str(tmp_path / "a.ged")],
                   check=True, capture_output=True)
    return [x for x in (tmp_path / "a.ged").read_text(encoding="utf-8").splitlines() if "@U1@" not in x]


def test_parenteses_nao_viram_apelido(tmp_path):
    linhas = gedcom(tmp_path, "Олена Шевченко (Olena Shevchenko)")
    assert "1 NAME Олена /Шевченко/" in linhas
    i = linhas.index("1 NAME Olena Shevchenko")
    assert linhas[i + 1] == "2 TYPE aka"


def test_nome_chines_tem_o_apelido_primeiro(tmp_path):
    linhas = gedcom(tmp_path, "王秀英 (Wang Xiuying)")
    assert "1 NAME 秀英 /王/" in linhas
    assert "1 NAME Wang Xiuying" in linhas


def test_cirilico_da_as_grafias_latinas_de_varios_paises():
    formas = grafias("Шевченко")
    for esperado in ("Shevchenko", "Chevtchenko", "Schewtschenko", "Szewczenko"):
        assert esperado in formas


def test_g_ucraniano_e_russo():
    assert {"Hryhorenko", "Grigorenko"} <= set(grafias("Григоренко"))
