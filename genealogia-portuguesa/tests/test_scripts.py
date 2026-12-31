import json
import os
import subprocess
import sys
import tempfile
import unittest

AQUI = os.path.dirname(__file__)
S = os.path.join(AQUI, "..", "scripts")
EXEMPLO = os.path.join(AQUI, "..", "..", "exemplo", "arvore-exemplo.json")
sys.path.insert(0, S)
import gerar_arvore_html as H
import json_para_gedcom as G


def correr(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True)


class TestDatasCompletas(unittest.TestCase):
    """Com datas completas, o ano sozinho deixava passar filhos impossíveis."""

    def erros(self, filho, pai=None, mae=None):
        import auditoria_arvore as A
        pessoas = {"f": {"id": "f", "nascimento": filho, "pai": "p", "mae": "m"},
                   "p": {"id": "p", "obito": {"data": pai} if pai else None},
                   "m": {"id": "m", "obito": {"data": mae} if mae else None}}
        return [m for n, _, m in A.auditar(pessoas) if n == "ERRO"]

    def test_nasce_mais_de_um_ano_depois_do_pai(self):
        self.assertTrue(self.erros({"data": "1800-10-01"}, pai="1799-01-01"))

    def test_filho_postumo_passa(self):
        self.assertFalse(self.erros({"data": "1799-08-01"}, pai="1799-01-01"))

    def test_nasce_depois_da_mae_morrer(self):
        self.assertTrue(self.erros({"data": "1799-03-01", "tipo": "nascimento"}, mae="1799-01-01"))

    def test_batismo_dias_depois_da_mae_morrer_passa(self):
        self.assertFalse(self.erros({"data": "1799-01-09", "tipo": "batismo"}, mae="1799-01-01"))


class TestGedcomParaJson(unittest.TestCase):
    GED = ("0 HEAD\r\n0 @I1@ INDI\r\n1 NAME Maria /da Silva/\r\n1 SEX F\r\n1 BIRT\r\n2 DATE ABT 1850\r\n"
           "1 DEAT Y\r\n1 NOTE @N1@\r\n0 @I2@ INDI\r\n1 NAME José /Gonçalves/\r\n1 CHR\r\n2 DATE 3 MAR 1820\r\n"
           "1 BURI\r\n2 DATE BEF 1880\r\n0 @F1@ FAM\r\n1 HUSB @I2@\r\n1 CHIL @I1@\r\n"
           "0 @N1@ NOTE linha um\r\n1 CONT linha dois\r\n0 TRLR\r\n")

    def converter(self, codificacao):
        with tempfile.TemporaryDirectory() as d:
            ged, js = os.path.join(d, "a.ged"), os.path.join(d, "a.json")
            with open(ged, "wb") as f:
                f.write(self.GED.encode(codificacao))
            r = correr(os.path.join(S, "gedcom_para_json.py"), ged, js)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(js, encoding="utf-8") as f:
                return {p["id"]: p for p in json.load(f)["pessoas"]}

    def test_datas_nomes_notas_e_ligacoes(self):
        for codificacao in ("utf-8-sig", "cp1252", "utf-16"):
            p = self.converter(codificacao)
            self.assertEqual(p["I1"]["pai"], "I2")
            self.assertEqual(p["I1"]["nascimento"]["data"], "c. 1850")
            self.assertEqual(p["I1"]["notas"], "linha um\nlinha dois")
            self.assertIn("obito", p["I1"])
            self.assertEqual(p["I2"]["nome"], "José Gonçalves")
            self.assertEqual(p["I2"]["nascimento"], {"data": "1820-03-03", "tipo": "batismo"})
            self.assertEqual(p["I2"]["obito"]["data"], "antes de 1880")
            self.assertEqual(G.data_ged(p["I2"]["obito"]), "BEF 1880")

    def test_ficheiro_que_nao_e_gedcom(self):
        with tempfile.TemporaryDirectory() as d:
            mau = os.path.join(d, "a.ged")
            with open(mau, "w") as f:
                f.write("olá")
            r = correr(os.path.join(S, "gedcom_para_json.py"), mau, os.path.join(d, "a.json"))
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("Traceback", r.stderr)


class TestLivro(unittest.TestCase):
    def livro(self, pessoas, *extra):
        import gerar_livro as L
        return L.gerar({p["id"]: p for p in pessoas}, "eu", "Livro", *extra)[0]

    def familia(self, **certeza):
        return [{"id": "eu", "nome": "Eu Viva", "nascimento": {"data": "2000"}, "pai": "p"},
                {"id": "p", "nome": "Pai Vivo", "nascimento": {"data": "1970"}, "pai": "a", "mae": "b"},
                {"id": "a", "nome": "Abel <b>", "sexo": "M", "nascimento": {"data": "1900-10-16"},
                 "obito": {"data": "1980"}, **certeza},
                {"id": "b", "nome": "Berta", "sexo": "F", "nascimento": {"data": "1894-10-16"},
                 "casamento": [{"data": "1910-10-13", "conjuge": "a"}], "obito": {"data": "1971-03-31"}}]

    def test_vivos_ficam_de_fora_e_o_texto_e_escapado(self):
        h = self.livro(self.familia())
        self.assertNotIn("Pai Vivo", h)
        self.assertNotIn("Eu Viva", h)
        self.assertIn("Abel &lt;b&gt;", h)

    def test_idade_so_com_datas_completas(self):
        h = self.livro(self.familia())
        self.assertIn("Berta tinha 15 anos", h)  # faz 16 três dias depois do casamento
        self.assertNotIn("quando casou", h)  # o casamento está só na ficha dela e conta para os dois

    def test_arvore_sem_graus_avisa_uma_vez(self):
        h = self.livro(self.familia())
        self.assertIn("por confirmar", h)
        self.assertNotIn("Sem grau", h)

    def test_terras_sem_os_vivos(self):
        f = self.familia()
        f[2]["nascimento"]["local"] = "Lugar <Velho>"
        f[1]["nascimento"]["local"] = "Lugar Novo"
        h = self.livro(f)
        self.assertIn("Terras da família", h)
        self.assertIn("Lugar &lt;Velho&gt;", h)
        self.assertNotIn("Lugar Novo", h)

    def test_lado_com_tres_geracoes_vivas_aparece(self):
        def p(pid, ano, **mais):
            return {"id": pid, "nome": "N " + pid, "nascimento": {"data": str(ano)}, **mais}
        h = self.livro([p("eu", 2000, pai="p"), p("p", 1970, pai="a"), p("a", 1945, pai="b"),
                        p("b", 1910, obito={"data": "1980"})])
        self.assertIn("Pelo lado do pai", h)

    def test_exemplo_completo(self):
        with tempfile.TemporaryDirectory() as d:
            saida = os.path.join(d, "l.html")
            r = correr(os.path.join(S, "gerar_livro.py"), EXEMPLO, saida, "--raiz", "rita1990")
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(saida, encoding="utf-8") as f:
                h = f.read()
            self.assertIn("Índice de nomes", h)
            self.assertNotIn("Rita Exemplo", h)


class TestOQueFalta(unittest.TestCase):
    def test_a_arvore_tem_o_separador(self):
        with tempfile.TemporaryDirectory() as d:
            saida = os.path.join(d, "a.html")
            r = correr(os.path.join(S, "gerar_arvore_html.py"), EXEMPLO, saida, "--raiz", "rita1990")
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(saida, encoding="utf-8") as f:
                h = f.read()
            for texto in ('id="t-falta"', 'id="t-terras"', "Terras da família", "Ligações por confirmar", "Pais por descobrir"):
                self.assertIn(texto, h)


class TestDataImpossivel(unittest.TestCase):
    def test_avisa(self):
        import auditoria_arvore as A
        avisos = A.auditar({"a": {"id": "a", "nome": "A", "nascimento": {"data": "1900-02-31"}},
                            "b": {"id": "b", "nome": "B", "nascimento": {"data": "1900-02-28"}}})
        msgs = [str(x) for x in avisos]
        self.assertEqual(sum("não existe no calendário" in m for m in msgs), 1, msgs)


class TestIrmaosDemasiadoProximos(unittest.TestCase):
    def avisos(self, d1, d2):
        import auditoria_arvore as A
        pessoas = {"m": {"id": "m"},
                   "a": {"id": "a", "nome": "Ana", "mae": "m", "nascimento": {"data": d1}},
                   "b": {"id": "b", "nome": "Bia", "mae": "m", "nascimento": {"data": d2}}}
        return [m for _, _, m in A.auditar(pessoas) if "mesma mãe" in m]

    def test_cinco_meses_de_diferenca_avisa(self):
        self.assertTrue(self.avisos("1800-01-10", "1800-06-10"))

    def test_gemeos_nao_avisam(self):
        self.assertFalse(self.avisos("1800-01-10", "1800-01-11"))

    def test_um_ano_de_diferenca_nao_avisa(self):
        self.assertFalse(self.avisos("1800-01-10", "1801-01-10"))

    def test_so_o_ano_nao_chega_para_avisar(self):
        self.assertFalse(self.avisos("1800", "1800-06-10"))


class TestSaidaDeArvoreGrande(unittest.TestCase):
    def test_irmao_com_o_nome_de_outro_que_morreu_nao_avisa(self):
        import auditoria_arvore as A
        def arvore(**extra):
            p = [{"id": "m", "nome": "Ana"},
                 {"id": "a", "nome": "Jose", "mae": "m", "nascimento": "1780", "obito": "1781"},
                 {"id": "b", "nome": "Jose", "mae": "m", "nascimento": "1782"}]
            p[1].update(extra)
            return [x for x in A.auditar({q["id"]: q for q in p}) if "mesmo nome" in x[2]]
        self.assertEqual(arvore(), [])
        self.assertEqual(len(arvore(obito=None)), 1)
        self.assertEqual(arvore(obito=None, notas="Morreu em criança."), [])

    def test_datas_aproximadas_tem_folga_e_bat_conta_o_dia(self):
        import auditoria_arvore as A
        p = {"a": {"id": "a", "nome": "Rui", "nascimento": "c. 1830", "casamento": [{"data": "1828"}]}}
        self.assertEqual([x[0] for x in A.auditar(p)], ["AVISO"])
        self.assertEqual(str(A.dia("bat. 1716-09-16")), "1716-09-16")
        self.assertIsNone(A.dia("c. 1716-09-16"))
        self.assertTrue(A.de_batismo("bat. 1716-09-16"))

    def test_casamento_tardio_do_filho_nao_e_geracao_em_falta(self):
        import auditoria_arvore as A
        p = {"p": {"id": "p", "nome": "Pai", "sexo": "M", "nascimento": "1700", "casamento": [{"data": "1720"}]},
             "f": {"id": "f", "nome": "Filho", "pai": "p", "nascimento": "1745", "casamento": [{"data": "1810"}]}}
        self.assertFalse([x for x in A.auditar(p) if "falta uma gera" in x[2]])

    def test_obitos_diferentes_sao_duas_pessoas(self):
        import auditoria_arvore as A
        p = {"m": {"id": "m", "nome": "Ana"},
             "a": {"id": "a", "nome": "Jose", "mae": "m", "nascimento": "1780", "obito": "1840"},
             "b": {"id": "b", "nome": "Jose", "mae": "m", "nascimento": "1780", "obito": "1781"}}
        self.assertFalse([x for x in A.auditar(p) if "mesmo nome" in x[2]])

    def test_apelido_que_nao_esta_no_assento(self):
        import verificar_transcricao as V
        texto = "filho de Manoel Roiz e de Maria Fer.a, da Fon=\nseca"
        for apelido in ("Rodrigues", "Ferreira", "Fonseca"):
            self.assertTrue(V.aparece(apelido, texto), apelido)
        self.assertFalse(V.aparece("Carvalho", texto))
        p = {"p": {"id": "p", "nome": "Manoel Carvalho"},
             "f": {"id": "f", "nome": "Jose", "pai": "p",
                   "factos": [{"tipo": "batismo", "fonte": "x", "texto": texto}]}}
        self.assertEqual([a[4] for a in V.verificar(p)], ["Carvalho"])

    def test_firme_sem_assento_proprio(self):
        import elos_fracos as E
        p = {"r": {"id": "r", "pai": "a", "certeza_pai": "orig", "factos": [{"tipo": "batismo"}]},
             "a": {"id": "a", "pai": "b", "certeza_pai": "orig"},
             "b": {"id": "b"}}
        self.assertEqual([x["pessoa"] for x in E.sem_assento_proprio(p, "r")], ["a"])

    def test_aviso_igual_nao_se_repete(self):
        import auditoria_arvore as A
        pessoas = {"p": {"id": "p", "casamento": [{"data": "1700"}]}, "m": {"id": "m", "casamento": [{"data": "1700"}]},
                   "f": {"id": "f", "pai": "p", "mae": "m", "casamento": [{"data": "1780"}]}}
        avisos = [a for a in A.auditar(pessoas) if "falta uma geração" in a[2]]
        self.assertEqual(len(avisos), 1)

    def test_colapso_longo_e_resumido(self):
        # cada geração casa irmãos entre si: muitos antepassados repetidos
        pessoas = [{"id": "r", "pai": "h0", "mae": "w0"}]
        for g in range(30):
            pais = {"pai": f"h{g+1}", "mae": f"w{g+1}"} if g < 8 else {}
            pessoas += [{"id": f"h{g}", **pais}, {"id": f"w{g}", **pais}]
            if g == 8:
                break
        r = TestFicheirosImperfeitos().correr_com(pessoas, "auditoria_arvore.py")
        self.assertIn("e mais", r.stdout)
        self.assertLess(r.stdout.count(" vezes"), 16)


class TestFicheirosImperfeitos(unittest.TestCase):
    def correr_com(self, pessoas, script, *extra):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "a.json")
            with open(f, "w", encoding="utf-8") as h:
                json.dump(pessoas, h)
            saida = [os.path.join(d, "s")] if script in ("gerar_arvore_html.py", "json_para_gedcom.py") else []
            return subprocess.run([sys.executable, os.path.join(S, script), f, *saida, *extra],
                                  capture_output=True, text=True, timeout=30)

    def test_data_escrita_como_texto_nao_rebenta(self):
        p = [{"id": "a", "nome": "Ana", "pai": "b", "nascimento": "1900", "obito": "1980"},
             {"id": "b", "nome": "Bento", "nascimento": "1870-01-02", "obito": "1940"}]
        for script, extra in (("gerar_arvore_html.py", ["--raiz", "a"]), ("json_para_gedcom.py", []),
                              ("auditoria_arvore.py", ["--raiz", "a"]), ("destaques_familia.py", ["--raiz", "a"])):
            r = self.correr_com(p, script, *extra)
            self.assertNotIn("Traceback", r.stderr, script)

    def test_volta_na_arvore_e_recusada_sem_ficar_preso(self):
        p = [{"id": "a", "nome": "Ana", "pai": "b"}, {"id": "b", "nome": "Bento", "pai": "c"},
             {"id": "c", "nome": "Caio", "pai": "a"}]
        for script, extra in (("gerar_arvore_html.py", ["--raiz", "a"]), ("auditoria_arvore.py", []),
                              ("destaques_familia.py", ["--raiz", "a"])):
            r = self.correr_com(p, script, *extra)
            self.assertNotEqual(r.returncode, 0, script)
            self.assertIn("antepassado de si", r.stderr, script)

    def test_ligacao_refutada_nao_faz_volta(self):
        p = [{"id": "a", "pai": "b"}, {"id": "b", "pai": "a", "certeza_pai": "refut"}]
        r = self.correr_com(p, "auditoria_arvore.py")
        self.assertNotIn("antepassado de si", r.stderr)
        self.assertIn("Pessoas: 2", r.stdout)

    def test_ficheiro_que_nao_existe(self):
        for args in (["auditoria_arvore.py", "nao.json"], ["comparar_leituras.py", "nao.txt", "nao2.txt"]):
            r = correr(os.path.join(S, args[0]), *args[1:])
            self.assertIn("Não encontro", r.stderr, args[0])
            self.assertNotIn("Traceback", r.stderr, args[0])

    def test_erros_comuns_dao_uma_frase(self):
        for texto, frase in (('[{"nome": "Sem id"}]', 'não tem "id"'), ('[{"id": "a",}]', "não é JSON válido")):
            with tempfile.TemporaryDirectory() as d:
                f = os.path.join(d, "a.json")
                with open(f, "w", encoding="utf-8") as h:
                    h.write(texto)
                r = correr(os.path.join(S, "auditoria_arvore.py"), f)
                self.assertIn(frase, r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_casamento_e_factos_fora_de_lista_nao_rebentam(self):
        p = [{"id": "a", "pai": "b", "casamento": {"data": "1920"}, "factos": "nota solta", "nascimento": "1900"},
             {"id": "b", "casamento": "1895"}]
        for script, extra in (("gerar_arvore_html.py", ["--raiz", "a"]), ("json_para_gedcom.py", []),
                              ("auditoria_arvore.py", []), ("destaques_familia.py", ["--raiz", "a"])):
            r = self.correr_com(p, script, *extra)
            self.assertNotIn("Traceback", r.stderr, script)

    def test_nome_nulo_quebras_de_linha_e_barras(self):
        p = [{"id": "a", "nome": None, "pai": "b"},
             {"id": "b", "nome": "Bento /Barra/\nSilva", "nascimento": {"data": "1800", "local": "Aqui\nAli"}}]
        r = self.correr_com(p, "auditoria_arvore.py")
        self.assertNotIn("Traceback", r.stderr)
        with tempfile.TemporaryDirectory() as d:
            f, ged = os.path.join(d, "a.json"), os.path.join(d, "a.ged")
            with open(f, "w", encoding="utf-8") as h:
                json.dump(p, h)
            correr(os.path.join(S, "json_para_gedcom.py"), f, ged)
            with open(ged, encoding="utf-8") as h:
                linhas = h.read().splitlines()
        self.assertTrue(all(l.split(" ")[0].isdigit() for l in linhas), linhas)
        self.assertIn("1 NAME Bento -Barra- /Silva/", linhas)

    def test_id_repetido_e_recusado(self):
        p = [{"id": "a", "nome": "Ana"}, {"id": "a", "nome": "Outra Ana"}]
        for script, extra in (("gerar_arvore_html.py", ["--raiz", "a"]), ("json_para_gedcom.py", []),
                              ("auditoria_arvore.py", []), ("elos_fracos.py", ["--raiz", "a"]),
                              ("destaques_familia.py", ["--raiz", "a"])):
            r = self.correr_com(p, script, *extra)
            self.assertNotEqual(r.returncode, 0, script)
            self.assertIn("id repetido: a", r.stderr, script)


class TestVivos(unittest.TestCase):
    def test_sem_datas_conta_como_vivo(self):
        p = {"id": "x", "nome": "Sem datas"}
        self.assertTrue(H.possivelmente_vivo(p, {"x": p}))

    def test_com_obito_nao_e_vivo(self):
        p = {"id": "x", "obito": {"data": "1900"}}
        self.assertFalse(H.possivelmente_vivo(p, {"x": p}))

    def test_nascido_ha_menos_de_100_anos(self):
        p = {"id": "x", "nascimento": {"data": "1990"}}
        self.assertTrue(H.possivelmente_vivo(p, {"x": p}))

    def test_nascido_ha_mais_de_100_anos_sem_obito(self):
        p = {"id": "x", "nascimento": {"data": "1850"}}
        self.assertFalse(H.possivelmente_vivo(p, {"x": p}))

    def test_sem_datas_mas_com_filho_antigo_nao_e_vivo(self):
        p = {"id": "x", "nome": "Pai"}
        f = {"id": "y", "pai": "x", "nascimento": {"data": "1800"}}
        self.assertFalse(G.possivelmente_vivo(p, {"x": p, "y": f}))


class TestScripts(unittest.TestCase):
    def test_casamento_antigo_prova_que_ja_nao_e_vivo(self):
        p = {"id": "x", "nome": "X", "casamento": [{"data": "1925-10-29"}]}
        for m in (H, G):
            self.assertFalse(m.possivelmente_vivo(p, {"x": p}))

    def test_casamento_recente_continua_vivo(self):
        p = {"id": "x", "nome": "X", "casamento": [{"data": "1960"}]}
        for m in (H, G):
            self.assertTrue(m.possivelmente_vivo(p, {"x": p}))

    def test_pai_muito_antigo_prova_que_o_filho_ja_nao_e_vivo(self):
        pai = {"id": "y", "nome": "Y", "nascimento": {"data": "1830"}}
        p = {"id": "x", "nome": "X", "pai": "y"}
        for m in (H, G):
            self.assertFalse(m.possivelmente_vivo(p, {"x": p, "y": pai}))

    def test_gedcom_mantem_o_lugar_dos_vivos_sem_dados(self):
        dados = [{"id": "eu", "nome": "Nome Secreto", "sexo": "F", "pai": "p",
                  "nascimento": {"data": "1999", "local": "Lugar Secreto"}},
                 {"id": "p", "nome": "Pai Antigo", "sexo": "M", "obito": {"data": "1900"}}]
        with tempfile.TemporaryDirectory() as d:
            j, g = os.path.join(d, "a.json"), os.path.join(d, "a.ged")
            with open(j, "w", encoding="utf-8") as f:
                json.dump({"pessoas": dados}, f)
            correr(os.path.join(S, "json_para_gedcom.py"), j, g)
            with open(g, encoding="utf-8") as f:
                t = f.read()
        self.assertNotIn("Secreto", t)
        self.assertIn("1 NAME Pessoa /viva/", t)
        self.assertIn("1 CHIL @I1@", t)

    def test_html_nao_mostra_vivos_nem_ids(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "a.html")
            r = correr(os.path.join(S, "gerar_arvore_html.py"), EXEMPLO, out, "--raiz", "rita1990")
            self.assertEqual(r.returncode, 0, r.stderr)
            t = open(out, encoding="utf-8").read()
            self.assertIn("Pessoa viva", t)
            self.assertNotIn("Rita Exemplo", t)
            self.assertNotIn("rita1990", t)

    def test_html_incluir_vivos(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "a.html")
            r = correr(os.path.join(S, "gerar_arvore_html.py"), EXEMPLO, out, "--raiz", "rita1990", "--incluir-vivos")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Rita Exemplo", open(out, encoding="utf-8").read())

    def test_html_arvore_de_cima_para_baixo(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "a.html")
            r = correr(os.path.join(S, "gerar_arvore_html.py"), EXEMPLO, out, "--raiz", "rita1990", "--incluir-vivos")
            self.assertEqual(r.returncode, 0, r.stderr)
            t = open(out, encoding="utf-8").read()
            self.assertIn('id="arv"', t)            # a tela da árvore
            self.assertIn('id="painel"', t)         # painel de detalhes ao clicar
            self.assertIn("Ver tudo", t)
            self.assertIn("Ver só este ramo", t)    # ver um ramo de cada vez
            self.assertIn("Só o lado", t)           # lado do pai / da mãe, com contagem
            self.assertNotIn("setPointerCapture", t)  # apanhava os cliques nos cartões

    def test_gedcom_omite_vivos_por_defeito(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "a.ged")
            r = correr(os.path.join(S, "json_para_gedcom.py"), EXEMPLO, out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("omitidas por privacidade", r.stdout)
            dados = json.load(open(EXEMPLO, encoding="utf-8"))
            dados = dados.get("pessoas", dados) if isinstance(dados, dict) else dados
            vivos = [p["nome"] for p in dados if H.possivelmente_vivo(p, {q["id"]: q for q in dados})]
            ged = open(out, encoding="utf-8").read()
            for n in vivos:
                self.assertNotIn(n, ged)

    def test_auditoria_apanha_os_erros_do_exemplo(self):
        r = correr(os.path.join(S, "auditoria_arvore.py"), EXEMPLO)
        self.assertEqual(r.returncode, 1)
        self.assertIn("erro", r.stdout.lower())


class TestAuditoriaLegivel(unittest.TestCase):
    def test_pai_e_mae_juntos_e_diz_o_que_fazer(self):
        pessoas = [{"id": "f", "nome": "Filho", "pai": "p", "mae": "m",
                    "certeza_pai": "prob", "certeza_mae": "prob"},
                   {"id": "p", "nome": "Pai"}, {"id": "m", "nome": "Mae"}]
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "a.json")
            with open(j, "w", encoding="utf-8") as fh:
                json.dump(pessoas, fh)
            r = correr(os.path.join(S, "auditoria_arvore.py"), j)
        self.assertIn("2x  certeza do pai ou da mãe", r.stdout)

    def test_mesmo_ano_e_quase_certo_duplicado(self):
        irmao = {"nome": "Ana", "pai": "p", "nascimento": {"data": "1800"}}
        pessoas = [dict(irmao, id="a"), dict(irmao, id="b"), {"id": "p", "nome": "Pai"}]
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "a.json")
            with open(j, "w", encoding="utf-8") as fh:
                json.dump(pessoas, fh)
            r = correr(os.path.join(S, "auditoria_arvore.py"), j)
        self.assertIn("quase certo a mesma pessoa", r.stdout)
        self.assertIn("O que fazer:", r.stdout)


class TestFamiliaInventada(unittest.TestCase):
    def test_exemplo_publico_gera_e_audita_sem_avisos(self):
        ger = os.path.join(AQUI, "..", "..", "exemplo", "gerar_familia_inventada.py")
        pub = os.path.join(AQUI, "..", "..", "exemplo", "familia-inventada.json")
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "f.json"); h = os.path.join(d, "f.html")
            self.assertEqual(correr(ger, j).returncode, 0)
            # o ficheiro publicado tem de ser o que o gerador produz hoje
            self.assertEqual(open(j, encoding="utf-8").read(), open(pub, encoding="utf-8").read())
            r = correr(os.path.join(S, "auditoria_arvore.py"), j)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("Erros: 0   Avisos: 0", r.stdout)
            r = correr(os.path.join(S, "gerar_arvore_html.py"), j, h, "--raiz", "ines1999", "--incluir-vivos")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Só o lado", open(h, encoding="utf-8").read())


class TestLeque(unittest.TestCase):
    def test_vivos_de_fora_refutadas_de_fora_e_nomes_escapados(self):
        import gerar_leque as F
        def p(pid, ano, **mais):
            return {"id": pid, "nome": "N<" + pid + ">", "nascimento": {"data": str(ano)}, **mais}
        pessoas = H.indexar([p("eu", 2000, pai="v", mae="m"), p("v", 1980, pai="a", mae="r", certeza_mae="refut"),
                             p("m", 1800, certeza_pai="orig"), p("a", 1850), p("r", 1851)])
        h, contadas, gens = F.gerar(pessoas, "eu", "T <x>")
        self.assertEqual((contadas, gens), (3, 3))
        self.assertNotIn("N&lt;eu&gt;", h)
        self.assertNotIn("N&lt;r&gt;", h)
        self.assertIn("N&lt;a&gt;", h)
        self.assertIn("Pessoa viva", h)
        self.assertNotIn("<x>", h)

    def test_linha_de_comandos(self):
        with tempfile.TemporaryDirectory() as d:
            saida = os.path.join(d, "leque.html")
            r = correr(os.path.join(S, "gerar_leque.py"), EXEMPLO, saida, "--raiz", "rita1990", "--geracoes", "50")
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(saida, encoding="utf-8") as f:
                self.assertIn("<svg", f.read())


if __name__ == "__main__":
    unittest.main()


class ContagemPorGrau(unittest.TestCase):
    def test_elo_fraco_contagia_os_de_cima_e_a_soma_da_o_total(self):
        pessoas = {
            "eu": {"id": "eu", "pai": "p", "mae": "m"},  # pode estar vivo: ligações sem grau são de família
            "p": {"id": "p", "nascimento": {"data": "1880"}, "pai": "avo", "certeza_pai": "hip"},
            "avo": {"id": "avo", "pai": "bis", "certeza_pai": "orig"},
            "bis": {"id": "bis"},
            "m": {"id": "m", "nascimento": {"data": "1885"}, "pai": "am", "certeza_pai": "prob",
                  "mae": "av", "certeza_mae": "duv"},
            "am": {"id": "am"},
            "av": {"id": "av"},
        }
        contas = H.contar_por_grau(pessoas, "eu")
        self.assertEqual(contas, {"firmes": 3, "só em índice": 0, "em dúvida": 1, "hipóteses": 2, "sem grau": 0})

    def test_recusado_nao_conta(self):
        pessoas = {"eu": {"id": "eu", "pai": "p", "certeza_pai": "refut"}, "p": {"id": "p"}}
        self.assertEqual(sum(H.contar_por_grau(pessoas, "eu").values()), 0)


class Destaques(unittest.TestCase):
    def test_marca_o_que_nao_e_firme_e_nao_mostra_vivos(self):
        pessoas = {
            "eu": {"id": "eu", "nome": "Eu", "nascimento": {"data": "1990"}, "pai": "p"},
            "p": {"id": "p", "nome": "Pai Vivo", "nascimento": {"data": "1960"}, "pai": "a", "certeza_pai": "hip"},
            "a": {"id": "a", "nome": "Avo Antigo", "nascimento": {"data": "1800"}, "obito": {"data": "1890"},
                  "factos": [{"texto": "fez testamento"}]},
        }
        saida = correr(os.path.join(S, "destaques_familia.py"), _json(pessoas), "--raiz", "eu").stdout
        self.assertIn("Avo Antigo [hipóteses]", saida)
        self.assertIn("testamento", saida)
        self.assertNotIn("Pai Vivo", saida)

    def test_formato_errado_avisa_em_vez_de_dizer_zero_erros(self):
        with tempfile.TemporaryDirectory() as d:
            errado = os.path.join(d, "errado.json")
            with open(errado, "w", encoding="utf-8") as f:
                f.write('{"eu": {"id": "eu"}}')
            r = correr(os.path.join(S, "auditoria_arvore.py"), errado)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('lista de pessoas', r.stderr)

    def test_arvore_html_leva_destaques_so_de_falecidos(self):
        pessoas = [{"id": "eu", "nome": "Eu Viva", "vivo": True, "pai": "p"},
                   {"id": "p", "nome": "Pai Vivo", "vivo": True, "pai": "a"},
                   {"id": "a", "nome": "Avo <Antigo>", "nascimento": {"data": "1850"}, "obito": {"data": "1940"}}]
        with tempfile.TemporaryDirectory() as d:
            saida = os.path.join(d, "a.html")
            correr(os.path.join(S, "gerar_arvore_html.py"), _json({p["id"]: p for p in pessoas}), saida, "--raiz", "eu")
            with open(saida, encoding="utf-8") as f:
                pagina = f.read()
        caixa = pagina.split('<details class="contar">')[1].split("</details>")[0]
        self.assertIn("Avo &lt;Antigo&gt;", caixa)
        self.assertNotIn("Vivo", caixa)

    def test_data_mais_antiga_pode_ser_um_casamento(self):
        pessoas = {
            "eu": {"id": "eu", "pai": "a"},
            "a": {"id": "a", "nome": "Nascido", "nascimento": {"data": "1754"}, "pai": "b"},
            "b": {"id": "b", "nome": "Casado", "casamento": [{"data": "1702-05-01"}]},
        }
        saida = correr(os.path.join(S, "destaques_familia.py"), _json(pessoas), "--raiz", "eu").stdout
        self.assertIn("casamento de Casado [sem grau], em 1702", saida)


def _json(pessoas):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
    json.dump({"pessoas": list(pessoas.values())}, f)
    f.close()
    return f.name
