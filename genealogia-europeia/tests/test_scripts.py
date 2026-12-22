import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from verificar_ligacoes import verificar
from conv_calendario import (juliano_para_gregoriano, gregoriano_para_juliano,
                             rumi_para_gregoriano_ano, hijri_para_gregoriano_ano)

CAB = "| ligação | grau | assentos | fonte | nascimento | falecimento |\n|---|---|---|---|---|---|\n"


class TestLigacoes(unittest.TestCase):
    def test_tabela_boa(self):
        t = CAB + "| A × B | provável | 2 | batismo f.3 e casamento f.9 | 1800 | 1870 |\n| C | visto no original | 1 | óbito f.2 | 1850 | 1900 |"
        r = verificar(t)
        self.assertEqual(r["erros"], [])
        self.assertEqual(r["linhas"], 2)

    def test_provavel_com_um_assento(self):
        r = verificar(CAB + "| A | provável | 1 | batismo | | |")
        self.assertTrue(any("2 ou mais" in e for e in r["erros"]))

    def test_ligacao_por_nomes(self):
        r = verificar(CAB + "| A | hipótese | 0 | mesmo nome na freguesia | | |")
        self.assertTrue(any("nomes" in e for e in r["erros"]))

    def test_grau_invalido_ou_em_falta(self):
        r = verificar(CAB + "| A | certo | 1 | x | | |\n| B |  | 1 | x | | |")
        self.assertEqual(len(r["erros"]), 2)

    def test_visto_sem_fonte(self):
        r = verificar(CAB + "| A | visto | 1 | | | |")
        self.assertTrue(any("sem fonte" in e for e in r["erros"]))

    def test_possivel_vivo(self):
        r = verificar(CAB + "| A | duvida | 0 | | 1950 | |", ano_atual=2026)
        self.assertEqual(r["erros"], [])
        self.assertEqual(len(r["avisos"]), 1)
        r2 = verificar(CAB + "| A | duvida | 0 | | 1850 | |", ano_atual=2026)
        self.assertEqual(r2["avisos"], [])

    def test_sem_tabela(self):
        self.assertEqual(verificar("sem tabela")["linhas"], 0)


class TestCalendario(unittest.TestCase):
    def test_reforma_gregoriana(self):
        self.assertEqual(juliano_para_gregoriano(1582, 10, 5), (1582, 10, 15))

    def test_reino_unido_1752(self):
        self.assertEqual(juliano_para_gregoriano(1752, 9, 2), (1752, 9, 13))
        self.assertEqual(gregoriano_para_juliano(1752, 9, 13), (1752, 9, 2))

    def test_diferenca_seculo_xix(self):
        self.assertEqual(juliano_para_gregoriano(1850, 1, 1), (1850, 1, 13))
        self.assertEqual(juliano_para_gregoriano(1917, 12, 31), (1918, 1, 13))

    def test_rumi(self):
        self.assertEqual(rumi_para_gregoriano_ano(1341, 1), 1925)
        self.assertEqual(rumi_para_gregoriano_ano(1340, 11), 1925)

    def test_hijri(self):
        self.assertIn(hijri_para_gregoriano_ano(1300), (1882, 1883))


if __name__ == "__main__":
    unittest.main()
