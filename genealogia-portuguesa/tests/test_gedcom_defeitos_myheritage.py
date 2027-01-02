"""Dois defeitos dos GEDCOM do MyHeritage: linhas de nota sem nível e letras partidas entre linhas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gedcom_para_json as g


def ged(tmp_path, bruto):
    f = tmp_path / "t.ged"
    f.write_bytes(bruto)
    return g.converter(g.ler_texto(str(f)))[0]


def test_paragrafos_sem_nivel_ficam_na_nota(tmp_path):
    p = ged(tmp_path, ("0 HEAD\r\n0 @I1@ INDI\r\n1 NAME Ana /Inventada/\r\n1 NOTE Foi moleira.\r\n"
                       "Casou tarde.\r\n\r\n3 filhos emigraram.\r\n1 OCCU moleira\r\n0 TRLR\r\n").encode())
    assert p["notas"] == "Foi moleira.\nCasou tarde.\n3 filhos emigraram."
    assert p["oficio"] == "moleira"


def test_letra_partida_entre_linhas_nao_estraga_os_acentos(tmp_path):
    antes = "0 HEAD\r\n0 @I1@ INDI\r\n1 NAME João /Inventado/\r\n1 NOTE filho de Иван".encode()
    p = ged(tmp_path, antes[:-1] + b"\r\n2 CONC " + antes[-1:] + b".\r\n0 TRLR\r\n")
    assert p["nome"] == "João Inventado"
    assert p["notas"] == "filho de Иван."


def test_ficheiro_em_cp1252_continua_a_ler_se(tmp_path):
    p = ged(tmp_path, "0 @I1@ INDI\r\n1 NAME João /Inventado/\r\n1 NOTE n.\r\n2 CONC º 5\r\n0 TRLR\r\n".encode("cp1252"))
    assert p["nome"] == "João Inventado"
    assert p["notas"] == "n.º 5"
