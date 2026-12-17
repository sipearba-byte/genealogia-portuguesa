import json
import os
import subprocess
import sys
import tempfile
import unittest

AQUI = os.path.dirname(__file__)
S = os.path.join(AQUI, "..", "scripts")
sys.path.insert(0, S)
import elos_fracos as E


def p(pid, pai=None, mae=None, cp=None, cm=None):
    d = {"id": pid, "nome": pid}
    if pai:
        d["pai"] = pai
    if mae:
        d["mae"] = mae
    if cp:
        d["certeza_pai"] = cp
    if cm:
        d["certeza_mae"] = cm
    return d


def arvore(*pessoas):
    return {x["id"]: x for x in pessoas}


class TestElosFracos(unittest.TestCase):
    def test_conta_tudo_o_que_esta_acima_do_elo(self):
        # raiz -> pai (orig) -> avô (duv) -> bisavô e bisavó (orig)
        t = arvore(p("r", pai="pai", cp="orig"),
                   p("pai", pai="avo", cp="duv"),
                   p("avo", pai="bis1", mae="bis2", cp="orig", cm="orig"),
                   p("bis1"), p("bis2"))
        res = E.pesar(t, "r")
        self.assertEqual(len(res), 1)
        elo = res[0]
        self.assertEqual((elo["filho"], elo["campo"], elo["certeza"]), ("pai", "pai", "duv"))
        self.assertEqual(elo["dependem"], 3)  # avô + 2 bisavós
        self.assertEqual(E.total_antepassados(t, "r"), 4)

    def test_colapso_nao_conta_quem_tem_outro_caminho(self):
        # o mesmo casal (a1, a2) é avô dos dois lados; só o lado do pai é fraco
        t = arvore(p("r", pai="pai", mae="mae", cp="orig", cm="orig"),
                   p("pai", pai="a1", mae="a2", cp="hip", cm="orig"),
                   p("mae", pai="a1", mae="a2", cp="orig", cm="orig"),
                   p("a1", pai="b1", cp="orig"), p("a2"), p("b1"))
        res = E.pesar(t, "r")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["dependem"], 0)  # a1 e b1 continuam pelo lado da mãe

    def test_refutado_nao_entra_na_arvore(self):
        t = arvore(p("r", pai="x", cp="refut"), p("x", pai="y", cp="duv"), p("y"))
        self.assertEqual(E.total_antepassados(t, "r"), 0)
        self.assertEqual(E.pesar(t, "r"), [])

    def test_ordena_do_mais_pesado_para_o_mais_leve(self):
        t = arvore(p("r", pai="pai", mae="mae", cp="duv", cm="indice"),
                   p("pai", pai="a1", mae="a2", cp="orig", cm="orig"),
                   p("mae"), p("a1"), p("a2"))
        res = E.pesar(t, "r")
        self.assertEqual([x["dependem"] for x in res], [3, 1])

    def test_sem_grau_so_com_opcao(self):
        t = arvore(p("r", pai="pai"), p("pai"))
        self.assertEqual(E.pesar(t, "r"), [])
        self.assertEqual(E.pesar(t, "r", fracos=E.FRACOS | {None})[0]["certeza"], None)

    def test_linha_de_comando_no_exemplo_publico(self):
        pub = os.path.join(AQUI, "..", "..", "exemplo", "familia-inventada.json")
        r = subprocess.run([sys.executable, os.path.join(S, "elos_fracos.py"), pub, "--raiz", "ines1999"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Antepassados de", r.stdout)
        self.assertIn("dependem", r.stdout)

    def test_raiz_inexistente_da_erro_claro(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "a.json")
            json.dump([p("r")], open(f, "w", encoding="utf-8"))
            r = subprocess.run([sys.executable, os.path.join(S, "elos_fracos.py"), f, "--raiz", "zz"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertIn("não existe", r.stderr)


if __name__ == "__main__":
    unittest.main()
