import io
import os
import sys
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import destaques_familia as D
import gedcom_para_json as I
import gerar_arvore_html as H


def pessoas():
    return {
        "eu": {"id": "eu", "nome": "Ana Teste", "nascimento": {"data": "1995"}, "pai": "p"},
        "p": {"id": "p", "nome": "Carlos Teste", "nascimento": {"data": "1962"}, "pai": "av"},
        "av": {"id": "av", "nome": "Rui Teste", "nascimento": {"data": "1900"}, "obito": {"data": "1970"},
               "notas": "Foi tanoeiro.\nDeixou a casa a Carlos Teste.",
               "factos": [{"tipo": "fonte", "fonte": "Carta de Carlos Teste"},
                          {"tipo": "fonte", "fonte": "Livro 3"}]},
    }


class PartilhaSemVivos(unittest.TestCase):
    def test_nome_de_vivo_sai_do_texto_do_falecido(self):
        saida = str(H.preparar(pessoas(), True))
        self.assertNotIn("Carlos", saida)
        self.assertIn("Foi tanoeiro.", saida)
        self.assertIn("Livro 3", saida)

    def test_uso_proprio_guarda_tudo(self):
        self.assertIn("Carta de Carlos Teste", str(H.preparar(pessoas(), False)))

    def test_original_nao_e_alterado(self):
        p = pessoas()
        with redirect_stdout(io.StringIO()):
            H.sem_mencoes(p, {"eu", "p"})
        self.assertEqual(p["av"], pessoas()["av"])

    def test_ligacao_sem_grau_nao_fica_verde(self):
        self.assertNotIn('(s.g === 0 ? "#8a5a2b" : "#2e7d32")', H.PAGINA)

    def test_rodape_nao_promete_fontes(self):
        self.assertNotIn("Cada facto indica a fonte", H.PAGINA)


class OutraFiliacao(unittest.TestCase):
    def test_pai_em_disputa_fica_em_duvida(self):
        g = ("0 HEAD\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Ana /T/\n0 @I2@ INDI\n1 NAME Rui /T/\n"
             "0 @I3@ INDI\n1 NAME Gil /O/\n0 @F1@ FAM\n1 HUSB @I2@\n1 CHIL @I1@\n"
             "0 @F2@ FAM\n1 HUSB @I3@\n1 CHIL @I1@\n0 TRLR\n")
        p = {x["id"]: x for x in I.converter(g)}
        self.assertEqual(p["I1"]["certeza_pai"], "duv")
        self.assertNotIn("certeza_mae", p["I1"])


class IdadeComDataAberta(unittest.TestCase):
    def test_obito_depois_de_nao_da_idade(self):
        p = {"eu": {"id": "eu", "nome": "Ana", "nascimento": {"data": "1995"}, "pai": "j"},
             "j": {"id": "j", "nome": "José", "nascimento": {"data": "1928"}, "obito": {"data": "depois de 2001"}}}
        self.assertNotIn("Viveu mais tempo", " ".join(D.destaques(p, "eu")[0]))


if __name__ == "__main__":
    unittest.main()
