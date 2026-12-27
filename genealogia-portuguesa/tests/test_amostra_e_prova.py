import json
import os
import sys
import tempfile
import unittest

S = os.path.join(os.path.dirname(__file__), "..", "scripts")
sys.path.insert(0, S)
import amostra_cega as A
import gerar_arvore_html as H


def arvore():
    return {p["id"]: p for p in [
        {"id": "filho", "nome": "João Exemplo", "nascimento": {"data": "1801"}, "obito": {"data": "1870"},
         "pai": "pai", "mae": "mae", "certeza_pai": "orig", "certeza_mae": "duv",
         "porque_pai": "batismo de 1801 nomeia-o",
         "factos": [{"tipo": "batismo", "data": "1801", "fonte": "Freguesia X, img. 4", "nivel": "imagem",
                     "texto": "filho de Pedro Segredo", "imagem": "https://exemplo.pt/4.jpg"}]},
        {"id": "pai", "nome": "Pedro Segredo", "nascimento": {"data": "1770"}},
        {"id": "mae", "nome": "Ana Segredo", "nascimento": {"data": "1772"}},
    ]}


class TestAmostra(unittest.TestCase):
    def test_pedido_nao_revela_a_resposta(self):
        pedido, chave, sem = A.amostrar(arvore(), 10, semente=1)
        self.assertEqual(len(pedido), 1)  # só o elo firme; o «duv» não entra
        t = json.dumps(pedido, ensure_ascii=False)
        self.assertIn("Freguesia X, img. 4", t)
        self.assertNotIn("Segredo", t)
        self.assertEqual(chave[0]["esperado"], "Pedro Segredo")
        self.assertEqual(chave[0]["n"], pedido[0]["n"])

    def test_elo_sem_assento_visto_e_assinalado(self):
        p = arvore()
        p["filho"]["factos"][0]["nivel"] = "indice"
        pedido, chave, sem = A.amostrar(p, 10, semente=1)
        self.assertEqual(pedido, [])
        self.assertEqual(sem, [("filho", "pai")])

    def test_vivos_ficam_de_fora(self):
        p = arvore()
        del p["filho"]["obito"]
        p["filho"]["nascimento"] = {"data": "1990"}
        self.assertEqual(A.amostrar(p, 10, semente=1)[:2], ([], []))


class TestProvaNaArvore(unittest.TestCase):
    def test_porque_e_imagem_chegam_a_pagina(self):
        q = H.preparar(arvore(), True)
        filho = next(x for x in q.values() if x["nome"] == "João Exemplo")
        self.assertEqual(filho["porque_pai"], "batismo de 1801 nomeia-o")
        self.assertEqual(filho["factos"][0]["imagem"], "https://exemplo.pt/4.jpg")

    def test_porque_de_um_pai_privado_nao_passa(self):
        p = arvore()
        p["pai"]["nascimento"] = {"data": "1980"}
        q = H.preparar(p, True)
        filho = next(x for x in q.values() if x["nome"] == "João Exemplo")
        self.assertNotIn("porque_pai", filho)

    def test_imagem_com_esquema_estranho_e_retirada(self):
        p = arvore()
        p["filho"]["factos"][0]["imagem"] = "javascript:alert(1)"
        q = H.preparar(p, True)
        filho = next(x for x in q.values() if x["nome"] == "João Exemplo")
        self.assertNotIn("imagem", filho["factos"][0])


if __name__ == "__main__":
    unittest.main()
