import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import gedcom_para_json as I
import json_para_gedcom as E
import parentesco as P
import pessoas_repetidas as R
import tiras as T


def arvore():
    """Dois primos direitos (a, b) que casam; o filho c. Invenção."""
    def p(i, pai=None, mae=None, **k):
        return {"id": i, "nome": i.upper(), "obito": {"data": "1900"}, **({"pai": pai} if pai else {}),
                **({"mae": mae} if mae else {}), **k}
    return {x["id"]: x for x in [
        p("av"), p("avo"), p("i1", "av", "avo"), p("i2", "av", "avo"),
        p("a", "i1"), p("b", "i2"), p("c", "a", "b"), p("x")]}


class Parentesco(unittest.TestCase):
    def test_primos_direitos_sao_segundo_grau_canonico(self):
        r = P.parentescos(arvore(), "a", "b")
        self.assertEqual({(x["graus"], x["tronco"]) for x in r}, {((2, 2), ("av", "avo"))})
        self.assertEqual(P.nome_grau(2, 2), "2.º grau")
        self.assertEqual(P.nome_grau(3, 2), "2.º com 3.º grau")

    def test_sem_parentesco(self):
        self.assertEqual(P.parentescos(arvore(), "a", "x"), [])

    def test_hipotese_no_caminho_fica_por_provar(self):
        a = arvore()
        a["a"]["certeza_pai"] = "hip"
        self.assertTrue(P.parentescos(a, "a", "b")[0]["por_provar"])

    def test_ligacao_recusada_nao_conta(self):
        a = arvore()
        a["a"]["certeza_pai"] = "refut"
        self.assertEqual(P.parentescos(a, "a", "b"), [])


class Repetidos(unittest.TestCase):
    def test_padrinho_que_volta_a_aparecer(self):
        assentos = [
            {"tipo": "batismo", "data_evento": {"valor": "1850-01-01"}, "fonte": {"freguesia": "A"},
             "pessoas": [{"papel": "padrinho", "nome_como_escrito": "Joze de Souza"}]},
            {"tipo": "casamento", "data_evento": {"valor": "1860-02-02"}, "fonte": {"freguesia": "A"},
             "pessoas": [{"papel": "testemunha", "nome_expandido": "José de Sousa"}]},
            {"tipo": "obito", "pessoas": [{"papel": "defunto", "nome_expandido": "Outro Nome"}]},
        ]
        r = R.repetidos(assentos)
        self.assertEqual(len(r), 1)
        self.assertEqual([x["papel"] for x in r[0]["vezes"]], ["padrinho", "testemunha"])


class Tiras(unittest.TestCase):
    def test_junta_o_mesmo_recorte_de_varias_imagens(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            nomes = []
            for i in range(5):
                nomes.append(os.path.join(d, f"{i}.jpg"))
                Image.new("RGB", (1000, 800), "white").save(nomes[-1])
            saidas = T.folhas(nomes, os.path.join(d, "f.jpg"), (0, 0, 0.3, 1), por_folha=4)
            self.assertEqual(len(saidas), 2)
            largura, altura = Image.open(saidas[0]).size
            self.assertEqual(largura, 4 * 300)
            self.assertGreaterEqual(altura, 800)


def exportar(pessoas, **k):
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "a.json"), os.path.join(d, "b.ged")
        json.dump({"pessoas": pessoas}, open(a, "w", encoding="utf-8"))
        antigo, sys.argv = sys.argv, ["x", a, b] + k.get("extra", [])
        saida = io.StringIO()
        try:
            with redirect_stdout(saida):
                E.main()
        finally:
            sys.argv = antigo
        return open(b, encoding="utf-8").read(), saida.getvalue()


class GedcomHipoteses(unittest.TestCase):
    pessoas = [{"id": "f", "nome": "Filho Um", "obito": {"data": "1900"}, "pai": "p", "certeza_pai": "hip"},
               {"id": "p", "nome": "Pai Talvez", "sexo": "M", "obito": {"data": "1880"}}]

    def test_hipotese_nao_sai_como_pai(self):
        ged, saida = exportar(self.pessoas)
        self.assertNotIn("FAMC", ged)
        self.assertIn("Pai Talvez", ged)
        self.assertIn("hipótese", ged)
        self.assertIn("--incluir-hipoteses", saida)

    def test_pode_pedir_as_hipoteses(self):
        self.assertIn("FAMC", exportar(self.pessoas, extra=["--incluir-hipoteses"])[0])


class ImportacaoDizOQueFicou(unittest.TestCase):
    g = ("0 HEAD\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Ana /T/\n1 EMIG\n2 DATE 1900\n1 FAMC @F1@\n2 PEDI adopted\n"
         "0 @I2@ INDI\n1 NAME Rui /T/\n0 @F1@ FAM\n1 HUSB @I2@\n1 CHIL @I1@\n0 TRLR\n")

    def test_pais_adotivos_ficam_nas_notas(self):
        p = {x["id"]: x for x in I.converter(self.g)}
        self.assertNotIn("pai", p["I1"])
        self.assertIn("Rui T", p["I1"]["notas"])

    def test_conta_o_que_nao_passou(self):
        self.assertEqual(I.nao_importado(self.g), {"EMIG": 1})


if __name__ == "__main__":
    unittest.main()
