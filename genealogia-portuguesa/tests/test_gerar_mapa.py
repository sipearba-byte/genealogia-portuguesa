import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "gerar_mapa.py"

ARVORE = [
    {"id": "eu", "nome": "Rita Viva", "nascimento": {"data": "2001-01-01", "local": "Terra Dos Vivos"}, "pai": "p"},
    {"id": "p", "nome": "Manuel Exemplo", "pai": "a", "nascimento": {"data": "1850-01-02", "local": "Vila <Um>"},
     "obito": {"data": "1910-01-01", "local": "Vila Dois"}},
    {"id": "a", "nome": "José Exemplo", "nascimento": {"data": "1820-03-04", "local": "Vila <Um>"}},
    {"id": "primo", "nome": "Fora Da Linha", "nascimento": {"data": "1800-01-01", "local": "Outra Terra"}},
]


def correr(tmp_path, coords=None):
    (tmp_path / "arvore.json").write_text(json.dumps(ARVORE), encoding="utf-8")
    if coords is not None:
        (tmp_path / "lugares.json").write_text(json.dumps(coords), encoding="utf-8")
    r = subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path / "arvore.json"), str(tmp_path / "mapa.html"),
         "--raiz", "eu", "--lugares", str(tmp_path / "lugares.json")],
        check=True, capture_output=True, text=True)
    return r.stdout, (tmp_path / "mapa.html").read_text(encoding="utf-8")


def test_sem_coordenadas_cria_a_lista_de_lugares_por_preencher(tmp_path):
    saida, html = correr(tmp_path)
    lugares = json.loads((tmp_path / "lugares.json").read_text(encoding="utf-8"))
    assert lugares == {"Vila <Um>": None, "Vila Dois": None}
    assert "2" in saida and "Vila Dois" in html


def test_nao_mostra_vivos_nem_quem_esta_fora_da_linha(tmp_path):
    _, html = correr(tmp_path)
    assert "Rita" not in html and "Terra Dos Vivos" not in html and "Outra Terra" not in html


def test_lugar_com_coordenadas_entra_no_mapa_e_o_texto_vai_escapado(tmp_path):
    _, html = correr(tmp_path, {"Vila <Um>": [32.66, -16.98], "Vila Dois": None})
    assert "32.66" in html and "<Um>" not in html


def test_guarda_as_coordenadas_ja_preenchidas(tmp_path):
    correr(tmp_path, {"Vila <Um>": [32.66, -16.98], "Antiga": [1, 2]})
    lugares = json.loads((tmp_path / "lugares.json").read_text(encoding="utf-8"))
    assert lugares == {"Vila <Um>": [32.66, -16.98], "Antiga": [1, 2], "Vila Dois": None}


def test_sitio_sem_coordenada_usa_a_da_freguesia(tmp_path):
    ARVORE_SITIO = [{"id": "eu", "nome": "X", "pai": "p"},
                    {"id": "p", "nome": "Ana Exemplo", "obito": {"data": "1900"},
                     "nascimento": {"data": "1840", "local": "Sítio da Serra, Estreito"}}]
    (tmp_path / "a.json").write_text(json.dumps(ARVORE_SITIO), encoding="utf-8")
    (tmp_path / "l.json").write_text(json.dumps({"Estreito": [32.67, -16.97]}), encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "a.json"), str(tmp_path / "m.html"),
                        "--raiz", "eu", "--lugares", str(tmp_path / "l.json")],
                       check=True, capture_output=True, text=True)
    assert "1 de 1" in r.stdout and "32.67" in (tmp_path / "m.html").read_text(encoding="utf-8")


def test_data_aproximada_mostra_o_ano_inteiro(tmp_path):
    a = [{"id": "eu", "nome": "X", "pai": "p"},
         {"id": "p", "nome": "Rui Exemplo", "obito": {"data": "1700"},
          "nascimento": {"data": "c. 1650", "local": "Vila"}}]
    (tmp_path / "a.json").write_text(json.dumps(a), encoding="utf-8")
    (tmp_path / "l.json").write_text(json.dumps({"Vila": [32.6, -16.9]}), encoding="utf-8")
    subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "a.json"), str(tmp_path / "m.html"), "--raiz", "eu",
                    "--lugares", str(tmp_path / "l.json")], check=True)
    assert "nasceu 1650" in (tmp_path / "m.html").read_text(encoding="utf-8")


def test_o_mapa_nao_pede_nada_a_internet(tmp_path):
    _, html = correr(tmp_path, {"Vila <Um>": [32.66, -16.98]})
    assert "src=" not in html and "href=" not in html and "https://" not in html
    assert "Continente" in html and "Madeira" in html


def test_mapa_no_tempo_leva_os_anos_de_cada_ponto(tmp_path):
    _, html = correr(tmp_path, {"Vila <Um>": [32.7, -17.0], "Vila Dois": [32.8, -16.9]})
    assert 'type="range"' in html
    pontos = json.loads(html.split("const P=")[1].split(", C=")[0])
    assert sorted(a for p in pontos for a in p["anos"]) == [1820, 1850, 1910]
