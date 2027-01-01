import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import auditoria_arvore as A
import gedcom_para_json as I
import gerar_arvore_html as H
import json_para_gedcom as G


def vivo(obito, nasc="1950"):
    p = {"id": "1", "nascimento": {"data": nasc}, "obito": obito}
    return H.possivelmente_vivo(p, {"1": p})


def exportar(pessoas):
    with tempfile.TemporaryDirectory() as d:
        ent, sai = os.path.join(d, "a.json"), os.path.join(d, "a.ged")
        with open(ent, "w", encoding="utf-8") as f:
            json.dump({"pessoas": pessoas}, f, ensure_ascii=False)
        antigo, sys.argv = sys.argv, ["x", ent, sai]
        saida = io.StringIO()
        try:
            with contextlib.redirect_stdout(saida):
                G.main()
        finally:
            sys.argv = antigo
        with open(sai, encoding="utf-8") as f:
            return f.read(), saida.getvalue()


class TestObitoQueNaoEObito(unittest.TestCase):
    def test_texto_que_nao_prova_morte_mantem_a_pessoa_oculta(self):
        for t in ("ainda vive", "vive em Lisboa", "Vivos", "sem óbito", "não encontrado", "desconhecido",
                  "não sei", "vivia em 2020", "ainda não morreu"):
            self.assertTrue(vivo(t), t)
            self.assertTrue(vivo({"data": t}), t)
        self.assertTrue(vivo({"data": "", "local": ""}))
        self.assertTrue(vivo({"nota": "viva"}))

    def test_provas_de_morte_continuam_a_contar(self):
        for o in ("1999", "?", "faleceu", "falecido", "morreu, data desconhecida", {"data": "?"},
                  {"data": "2001-03-02"}, {"local": "Funchal"}, {"data": "depois de 1990"}):
            self.assertFalse(vivo(o), o)


class TestImportacao(unittest.TestCase):
    def test_intervalos_do_gedcom_nao_encolhem_para_o_primeiro_ano(self):
        self.assertEqual(I.data("BET 1900 AND 1950"), "entre 1900 e 1950")
        self.assertEqual(I.data("FROM 1890 TO 1900"), "entre 1890 e 1900")
        self.assertEqual(I.data("FROM 1890"), "depois de 1890")
        self.assertEqual(I.data("TO 1900"), "antes de 1900")
        self.assertEqual(I.data("BET 12 MAR 1900 AND 1950"), "entre 1900-03-12 e 1950")
        self.assertEqual(I.data("ABT 1781"), "c. 1781")

    def test_arroba_dobrada_volta_a_ser_uma(self):
        p = I.converter("0 @I1@ INDI\n1 NAME Ana /Sá/\n1 NOTE ver a@@b\n0 TRLR\n")[0]
        self.assertEqual(p["notas"], "ver a@b")


class TestDatasNoGedcom(unittest.TestCase):
    def test_datas_em_texto(self):
        casos = {"após 1900": "AFT 1900", "depois de 1900": "AFT 1900", "antes de 1900": "BEF 1900",
                 "c. 1900": "ABT 1900", "1900?": "ABT 1900",
                 "entre 1900 e 1910": "BET 1900 AND 1910", "1883 ou 1892": "BET 1883 AND 1892",
                 "década de 1880": "BET 1880 AND 1889", "1900-1910": "BET 1900 AND 1910",
                 "1900-13": "BET 1900 AND 1913", "1900-00": "1900",
                 "12/05/1880": "12 MAY 1880", "5 de maio de 1880": "5 MAY 1880", "maio de 1880": "MAY 1880",
                 "1880-05-12": "12 MAY 1880", "1880-05": "MAY 1880", "bat. 1716-09-16": "16 SEP 1716",
                 "1900-02-31": "1900", "desconhecido": None}
        for entrada, esperado in casos.items():
            self.assertEqual(G.data_ged(entrada), esperado, entrada)


class TestNomes(unittest.TestCase):
    def test_particula_vai_com_o_apelido(self):
        casos = {"Maria da Conceição": ("Maria", "da Conceição"), "João de Sousa": ("João", "de Sousa"),
                 "Ana de Jesus": ("Ana", "de Jesus"), "João de Sousa e Melo": ("João", "de Sousa e Melo"),
                 "Manuel dos Santos": ("Manuel", "dos Santos"), "Maria José Freitas": ("Maria José", "Freitas"),
                 "José da Silva Júnior": ("José", "da Silva Júnior"), "Rui": ("Rui", "")}
        for nome, esperado in casos.items():
            self.assertEqual(G.separar_nome(nome), esperado, nome)


class TestFicheiroGedcom(unittest.TestCase):
    def setUp(self):
        self.pessoas = [
            {"id": "a", "nome": "Ana Sousa", "nascimento": {"data": "1850"}, "obito": {"data": "1920"},
             "notas": "escrever a x@y. " + "palavra " * 60 + "fim. Contar a Rita Exemplo Lopes."},
            {"id": "b", "nome": "Rita Exemplo Lopes", "nascimento": {"data": "1990"}},
        ]

    def test_cumpre_o_5_5_1(self):
        ged, _ = exportar(self.pessoas)
        self.assertIn("1 SUBM @U1@\n", ged)
        self.assertIn("0 @U1@ SUBM\n1 NAME ", ged)
        self.assertIn("x@@y", ged)
        linhas = ged.splitlines()
        for i, linha in enumerate(linhas):
            if " CONC " in linha:
                self.assertFalse(linha.split(" CONC ", 1)[1].startswith(" "), linha)
                self.assertFalse(linhas[i - 1].endswith(" "), linhas[i - 1])
        volta = {p["nome"]: p for p in I.converter(ged)}
        # a frase que nomeia a pessoa viva não sai no ficheiro partilhado
        self.assertEqual(volta["Ana Sousa"]["notas"], self.pessoas[0]["notas"].replace(" Contar a Rita Exemplo Lopes.", ""))

    def test_avisa_nota_de_falecido_que_nomeia_vivo(self):
        _, saida = exportar(self.pessoas)
        self.assertRegex(saida, "AVISO.*Ana Sousa.*Rita Exemplo Lopes")


class TestAuditoriaDatasAbertas(unittest.TestCase):
    def erros(self, obito_pai):
        p = {"f": {"id": "f", "nome": "Rui", "nascimento": {"data": "1962"}, "pai": "p"},
             "p": {"id": "p", "nome": "Zé", "sexo": "M", "nascimento": {"data": "1930"}, "obito": {"data": obito_pai}}}
        return [m for n, _, m in A.auditar(p) if n == "ERRO"]

    def test_obito_sem_limite_ou_em_intervalo_nao_da_erro_falso(self):
        for t in ("depois de 1950", "após 1950", "entre 1950 e 1990", "1950 ou 1985"):
            self.assertEqual(self.erros(t), [], t)

    def test_obito_certo_antes_do_nascimento_continua_a_dar_erro(self):
        self.assertTrue(self.erros("1950"))


if __name__ == "__main__":
    unittest.main()
