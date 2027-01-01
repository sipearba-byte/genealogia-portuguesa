import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import gerar_arvore_html as H
import json_para_gedcom as G


class TestDatasVagas(unittest.TestCase):
    def vivo(self, p):
        a, b = H.possivelmente_vivo(p, {"1": p}), G.possivelmente_vivo(p, {"1": p})
        self.assertEqual(a, b, p)
        return a

    def test_data_vaga_que_ainda_permite_estar_vivo(self):
        ano = H.datetime.date.today().year
        d = (ano - 100) // 10 * 10  # década em que há quem tenha menos de 100 anos
        for data in (f"década de {d}", f"depois de {ano - 110}", f"após {ano - 110}",
                     f"{ano - 110} ou {ano - 90}", f"entre {ano - 110} e {ano - 90}",
                     f"{ano - 107}-{(ano - 92) % 100:02d}"):
            self.assertTrue(self.vivo({"id": "1", "nascimento": {"data": data}}), data)

    def test_data_antiga_continua_a_contar_como_falecido(self):
        for data in ("1850", "1850-03-12", "década de 1860", "antes de 1880", "c. 1870", "1860 ou 1865"):
            self.assertFalse(self.vivo({"id": "1", "nascimento": {"data": data}}), data)

    def test_ainda_viva_no_campo_do_obito_nao_e_obito(self):
        for obito in ({"data": "ainda viva"}, {"data": "vivo em 2024"}):
            self.assertTrue(self.vivo({"id": "1", "nascimento": {"data": "1950"}, "obito": obito}))
        self.assertFalse(self.vivo({"id": "1", "nascimento": {"data": "1950"}, "obito": {"data": "2001"}}))

    def test_casamento_sem_limite_nao_prova_morte(self):
        self.assertTrue(self.vivo({"id": "1", "casamento": [{"data": "depois de 1930"}]}))


if __name__ == "__main__":
    unittest.main()
