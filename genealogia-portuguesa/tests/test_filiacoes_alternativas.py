import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import gedcom_para_json as I

CABECA = "0 HEAD\n1 CHAR UTF-8\n"


def pessoa(ref, nome, *extra):
    return "".join([f"0 @{ref}@ INDI\n1 NAME {nome}\n", *[f"1 {x}\n" for x in extra]])


def familia(ref, *linhas):
    return "".join([f"0 @{ref}@ FAM\n", *[f"1 {x}\n" for x in linhas]])


def importar(texto):
    return {p["id"]: p for p in I.converter(CABECA + texto + "0 TRLR\n")}


class FiliacoesAlternativas(unittest.TestCase):
    def test_segundo_pai_nao_desaparece_em_silencio(self):
        p = importar(
            pessoa("I1", "Ana /Teste/")
            + pessoa("I2", "Rui /Teste/")
            + pessoa("I3", "Gil /Outro/")
            + familia("F1", "HUSB @I2@", "CHIL @I1@")
            + familia("F2", "HUSB @I3@", "CHIL @I1@")
        )
        self.assertEqual(p["I1"]["pai"], "I2")
        self.assertIn("Outra filiação", p["I1"]["notas"])
        self.assertIn("pai Gil Outro", p["I1"]["notas"])

    def test_pai_e_mae_em_familias_separadas_nao_e_conflito(self):
        p = importar(
            pessoa("I1", "Ana /Teste/")
            + pessoa("I2", "Rui /Teste/")
            + pessoa("I3", "Eva /Outra/")
            + familia("F1", "HUSB @I2@", "CHIL @I1@")
            + familia("F2", "WIFE @I3@", "CHIL @I1@")
        )
        self.assertEqual((p["I1"]["pai"], p["I1"]["mae"]), ("I2", "I3"))
        self.assertNotIn("Outra filiação", p["I1"].get("notas", ""))


if __name__ == "__main__":
    unittest.main()
