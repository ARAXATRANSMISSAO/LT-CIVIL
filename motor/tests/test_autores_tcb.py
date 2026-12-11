"""Pacote, maestro e autores geotécnicos do motor do tubulão com base (motor/tubulao_com_base.py)."""
import contextlib
import importlib.util
import io
import json

import pytest

from conftest import GOLDEN, MOTOR
from gerar_golden_tcb import exemplos_tcb, variantes_tcb

EXEMPLOS = exemplos_tcb()
PRIMEIRO = next(iter(EXEMPLOS.values()))
CASOS = {"padrao": ({}, "arrancamento_biarez"), "abaco": (variantes_tcb(PRIMEIRO)["abaco"], "abaco"),
         "total": (variantes_tcb(PRIMEIRO)["total"], "total"), "nivelamento": (variantes_tcb(PRIMEIRO)["nivelamento"], "nivelamento")}
CALCS = {"compressao": ("calc_tcb_compressao_terzaghi", "compressao"),
         "tombamento": ("calc_tcb_tombamento_broms_planilha", "tombamento"),
         "arrancamento": ("calc_tcb_arrancamento_biarez", "arrancamento")}


def carregar_motor():
    spec = importlib.util.spec_from_file_location("motor_tcb_autores", MOTOR / "tubulao_com_base.py")
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def pacotes(alteracoes=None):
    mod = carregar_motor()
    e = dict(json.loads(PRIMEIRO.read_text(encoding="utf-8")), modo="pacotes")
    e.update(alteracoes or {})
    with contextlib.redirect_stdout(io.StringIO()):
        return json.loads(mod.rodar(json.dumps(e)))


def test_pacote_tem_dados_derivados_e_opcoes():
    mod = carregar_motor()
    e = json.loads(PRIMEIRO.read_text(encoding="utf-8"))
    nome = e["solos"][0]["nome"]
    p = pacotes()[nome]
    assert p["tipo_fundacao"] == "tubulao_com_base"
    g = mod.Geometria(**{k: v for k, v in e["geometrias"][nome].items() if k != "profundidade_tensao_admissivel"})
    assert p["geometria"]["area_base_m2"] == g.area_base_m2 and p["geometria"]["comprimento_fuste_m"] == g.comprimento_fuste_m
    assert p["pesos"] == mod.pesos_tubulao(g, mod.Materiais(**e["materiais"]))
    assert p["opcoes"]["profundidade_tensao_admissivel"] == e["geometrias"][nome].get("profundidade_tensao_admissivel", "fuste")
    assert p["opcoes"]["acrescimo_nivelamento_n1_m"] == 0.0
    json.dumps(p)


def test_profundidade_total_vai_no_pacote():
    alt = variantes_tcb(PRIMEIRO)["total"]
    assert all(p["opcoes"]["profundidade_tensao_admissivel"] == "total" for p in pacotes(alt).values())


@pytest.mark.parametrize("esforco", list(CALCS))
@pytest.mark.parametrize("caso", list(CASOS))
def test_autor_igual_ao_antigo_tcb(esforco, caso):
    mod = carregar_motor()
    alt, nome_golden = CASOS[caso]
    if caso == "padrao":
        nome_golden = next(iter(EXEMPLOS))
    golden = json.loads((GOLDEN / f"tcb_{nome_golden}.json").read_text(encoding="utf-8"))["resultados"]
    nome_fn, chave = CALCS[esforco]
    for solo, p in pacotes(alt).items():
        r = getattr(mod, nome_fn)(p)
        antigo = golden[solo]
        assert r["campos"] == {k: antigo[k] for k in r["campos"]}
        assert chave in r["campos"]
        assert (r["atende"] == "ATENDE") == (antigo[chave] == "ATENDE")
        assert r["hipoteses"] and r["passos"] and isinstance(r["detalhe"], dict)
    assert {m["id"] for m in mod.autores_de("tubulao_com_base", esforco)} == {f"tcb.{esforco}." + {
        "compressao": "terzaghi", "tombamento": "broms_planilha", "arrancamento": "biarez"}[esforco]}


def test_rodar_expoe_autores():
    from conftest import rodar_motor
    r = rodar_motor("tubulao_com_base", PRIMEIRO)
    for linha in r["resultados"].values():
        assert set(linha["autores"]) == {"compressao", "tombamento", "arrancamento"}
        assert "tcb.compressao.terzaghi" in linha["autores"]["compressao"]
        assert all("campos" not in x for esf in linha["autores"].values() for x in esf.values())


def test_erro_do_padrao_mantem_texto_original():
    from conftest import rodar_motor
    e = json.loads(PRIMEIRO.read_text(encoding="utf-8"))
    geoms = {k: dict(g, profundidade_tensao_admissivel="x") for k, g in e["geometrias"].items()}
    r = rodar_motor("tubulao_com_base", PRIMEIRO, {"geometrias": geoms})
    assert r["erros"] and all(v == "ValueError: Profundidade deve ser total ou fuste." for v in r["erros"].values())
