import json
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))


def correr(*args):
    return subprocess.run([sys.executable, *map(str, args)], check=True, capture_output=True, text=True).stdout


def test_grafias_das_trocas_portuguesas():
    from grafias import grafias
    assert "Souza" in grafias("Sousa") and "Sousa" in grafias("Souza")
    assert "Ornelas" in grafias("Dornelas") and "Dornelas" in grafias("Ornelas")
    assert "Gonçalves" in grafias("Glz") and "Glz" in grafias("Gonçalves")
    assert "Baptista" in grafias("Batista") and "Mello" in grafias("Melo")
    assert "Theresa" in grafias("Teresa") or "Thereza" in grafias("Teresa")


def test_a_mesma_chave_para_grafias_do_mesmo_nome():
    from grafias import chave
    assert chave("Anna de Souza") == chave("Ana de Sousa")
    assert chave("Manoel Glz") == chave("Manuel Gonçalves")
    assert chave("João Baptista de Mello") == chave("Joao Batista Melo")
    assert chave("Maria") != chave("Mario")


def arvore(tmp_path, nome, pessoas):
    p = tmp_path / nome
    p.write_text(json.dumps(pessoas), encoding="utf-8")
    return p


def test_comparar_diz_o_que_e_novo_e_o_que_difere(tmp_path):
    minha = arvore(tmp_path, "a.json", [
        {"id": "1", "nome": "Manoel de Souza", "nascimento": {"data": "1800-01-01"}, "obito": {"data": "1870"}}])
    primo = arvore(tmp_path, "b.json", [
        {"id": "x", "nome": "Manuel de Sousa", "nascimento": {"data": "1800-05-05"}, "obito": {"data": "1870"}},
        {"id": "y", "nome": "Rosa Nova", "nascimento": {"data": "1805"}, "obito": {"data": "1890"}},
        {"id": "z", "nome": "Carlos Vivo", "nascimento": {"data": "2000"}}])
    antes = minha.read_text()
    saida = correr(SCRIPTS / "comparar_arvores.py", minha, primo)
    assert "Rosa Nova" in saida and "1800-01-01" in saida and "1800-05-05" in saida
    assert "Carlos" not in saida and "1 pessoa em comum" in saida
    assert minha.read_text() == antes


def test_homonimos_com_anos_afastados_sao_pessoas_diferentes(tmp_path):
    a = arvore(tmp_path, "a.json", [{"id": "1", "nome": "João Freitas", "nascimento": {"data": "1700"}}])
    b = arvore(tmp_path, "b.json", [{"id": "1", "nome": "João Freitas", "nascimento": {"data": "1750"}}])
    assert "0 pessoas em comum" in correr(SCRIPTS / "comparar_arvores.py", a, b)


def auditar(pessoas):
    from auditoria_arvore import auditar as f
    return " | ".join(str(x) for x in f({p["id"]: p for p in pessoas}))


def pais(nasc):
    return [
        {"id": "pai", "nome": "Pai", "sexo": "M", "nascimento": {"data": "1770"},
         "casamento": [{"data": "1795", "conjuge": "m1"}, {"data": "1805", "conjuge": "m2"}]},
        {"id": "m1", "nome": "Primeira", "sexo": "F", "nascimento": {"data": "1775"}},
        {"id": "m2", "nome": "Segunda", "sexo": "F", "nascimento": {"data": "1780"}},
        {"id": "f", "nome": "Filho", "nascimento": {"data": nasc}, "pai": "pai", "mae": "m1"}]


def test_avisa_filho_da_primeira_nascido_no_segundo_casamento():
    assert "casado com Segunda" in auditar(pais("1810"))


def test_nao_avisa_filho_nascido_no_casamento_certo():
    assert "casado com" not in auditar(pais("1798"))
