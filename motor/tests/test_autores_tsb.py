"""Pacote e maestro do motor do tubulão sem base (motor/tubulao_sem_base.py)."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path

import pytest

from conftest import MOTOR

EXEMPLO = MOTOR / "autores" / "tubulao_sem_base" / "arrancamento_biarez" / "exemplo.json"


def carregar_motor():
    spec = importlib.util.spec_from_file_location("motor_tsb_autores", MOTOR / "tubulao_sem_base.py")
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def pacotes(entrada):
    mod = carregar_motor()
    e = dict(entrada, modo="pacotes")
    with contextlib.redirect_stdout(io.StringIO()):
        return json.loads(mod.rodar(json.dumps(e)))


def entrada():
    return json.loads(EXEMPLO.read_text(encoding="utf-8"))


def test_pacote_tem_dados_derivados():
    mod = carregar_motor()
    e = entrada()
    pac = pacotes(e)
    nome = e["solos"][0]["nome"]
    p = pac[nome]
    assert p["tipo_fundacao"] == "tubulao_sem_base"
    g = mod.Geometria(**e["geometrias"][nome])
    assert p["geometria"]["area_m2"] == g.area_m2
    assert p["geometria"]["altura_max_m"] == g.altura_max_m
    m = mod.Materiais(**e["materiais"])
    assert p["materiais"]["fyd_mpa"] == m.fyd_mpa
    assert p["pesos"] == mod.pesos_tubulao(g, m)
    assert p["cargas_tracao"][0]["horizontal_kgf"] == mod.Carga(**e["cargas_tracao"][0]).horizontal_kgf
    assert p["opcoes"]["metodo_n1"] == "envoltoria"
    assert p["opcoes"]["lancamento_mxmy"] == "eixo"
    assert set(p["fatores"]) >= {"Nq", "Nc", "Kp"}
    assert isinstance(p["estrutural"], dict)


def test_pacote_preserva_ordem_original():
    e = entrada()
    segundo = e["solos"][1]["nome"]
    e["solos"] = e["solos"][1:]
    pac = pacotes(e)
    assert list(pac)[0] == segundo
    assert pac[segundo]["solo"]["ordem"] == 1


def test_pacote_e_json():
    pac = pacotes(entrada())
    json.dumps(pac)


def _registrar_dummy(mod, fn, padrao=True):
    meta = {"id": "dummy", "esforco": "teste", "tipos": ["tubulao_sem_base"], "nome": "d", "fonte": "f",
            "situacao": "informativo", "padrao": padrao, "relatorio": True, "ordem": 1, "precisa": []}
    mod.registrar(meta, fn)


def test_rodar_autores_erro_do_padrao_vira_runtimeerror():
    mod = carregar_motor()

    def ruim(p):
        raise ValueError("boom")
    _registrar_dummy(mod, ruim)
    with pytest.raises(RuntimeError, match="boom"):
        mod.rodar_autores("teste", {})


def test_rodar_autores_e_padrao():
    mod = carregar_motor()
    _registrar_dummy(mod, lambda p: {"fs": 2.0})
    res = mod.rodar_autores("teste", {})
    assert res["dummy"]["fs"] == 2.0
    assert mod.padrao(res)["fs"] == 2.0


def test_padrao_n1_segue_metodo_n1():
    mod = carregar_motor()
    for mid, pad in (("tsb.armadura_fuste.envoltoria", True), ("tsb.armadura_fuste.abaco", False)):
        meta = {"id": mid, "esforco": "armadura_fuste", "tipos": ["tubulao_sem_base"], "nome": mid, "fonte": "f",
                "situacao": "informativo", "padrao": pad, "relatorio": True, "ordem": 1 if pad else 2, "precisa": []}
        mod.registrar(meta, lambda p, mid=mid: {"fs": None, "qual": mid})
    res = mod.rodar_autores("armadura_fuste", {})
    assert mod.padrao(res)["qual"].endswith("envoltoria")
    assert mod.padrao(res, {"metodo_n1": "envoltoria"})["qual"].endswith("envoltoria")
    assert mod.padrao(res, {"metodo_n1": "abaco"})["qual"].endswith("abaco")
