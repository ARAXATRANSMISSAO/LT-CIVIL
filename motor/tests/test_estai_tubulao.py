"""Estai em tubulão (sem base e com base): mesmos motores, só hipóteses de tração (V, T e L — E2, 23/12).

Sem hipótese de compressão os autores de compressão (Terzaghi e Alonso) não se aplicam (NA); as demais
verificações (tombamento, arrancamento, armaduras) seguem como na autoportante. Os números com compressão
não mudam (os golden continuam valendo).
"""
import pytest

from conftest import rodar_motor
from gerar_golden_tcb import exemplos_tcb
from gerar_golden_tsb import exemplos_tsb

CASOS = [("tubulao_sem_base", exemplos_tsb), ("tubulao_com_base", exemplos_tcb)]


@pytest.fixture(scope="module", params=CASOS, ids=["tsb", "tcb"])
def par(request):
    tipo, exemplos = request.param
    ex = next(iter(exemplos().values()))
    return rodar_motor(tipo, ex), rodar_motor(tipo, ex, {"cargas_compressao": []})


def test_sem_erros(par):
    _, so_tracao = par
    assert not so_tracao.get("erros")
    assert so_tracao["resultados"]


def test_compressao_nao_se_aplica(par):
    _, so_tracao = par
    for r in so_tracao["resultados"].values():
        assert r["compressao"] == "NA"
        for a in r["autores"]["compressao"].values():
            assert a["atende"] == "NA" and a["fs"] is None
            assert "compressão" in a["nao_aplica"]


@pytest.mark.parametrize("campo", ["fs_arrancamento", "arrancamento"])
def test_arrancamento_igual_ao_com_compressao(par, campo):
    """Biarez só usa as hipóteses de tração: tirar a compressão não muda o arrancamento."""
    normal, so_tracao = par
    for s, r in so_tracao["resultados"].items():
        assert r[campo] == normal["resultados"][s][campo]


def test_tombamento_e_armadura_calculados(par):
    _, so_tracao = par
    for r in so_tracao["resultados"].values():
        assert r["tombamento"] in ("ATENDE", "NÃO ATENDE")
        assert r["fs_tombamento"] and r["fs_tombamento"] > 0
        assert r["quantidade_barras"] > 0


@pytest.mark.parametrize("tipo, exemplos", CASOS, ids=["tsb", "tcb"])
def test_busca_da_dimensao_otima_ignora_a_compressao(tipo, exemplos):
    """E13 (23/12): no estai a busca desconsidera a compressão (NA) e escolhe pelas demais verificações."""
    import contextlib, importlib.util, io, json
    from conftest import MOTOR
    e = json.loads(next(iter(exemplos().values())).read_text(encoding="utf-8"))
    e["cargas_compressao"] = []
    spec = importlib.util.spec_from_file_location("busca_" + tipo, MOTOR / (tipo + ".py"))
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
        r = m.buscar_dimensao_otima(e)
    assert not r["erros"]
    for v in r["busca"].values():
        a = v["adotada"]
        assert a, v.get("motivo")
        assert a["completa"]["reprovadas"] == [] and a["completa"]["fs"]["compressao"] is None
