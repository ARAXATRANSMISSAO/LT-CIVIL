"""Broms modificado (motor/autores/tubulao/tombamento_broms_modificado) contra os 5 casos da planilha ARAXA
'09-CCCC-TUBULÃO - RXXg.xlsm' (casos_planilha.json, extraídos por extrair_planilha.py)."""
import json
import math

import pytest

from conftest import MOTOR

PASTA = MOTOR / "autores" / "tubulao" / "tombamento_broms_modificado"
CASOS = json.loads((PASTA / "casos_planilha.json").read_text(encoding="utf-8"))


def carregar():
    ns = {}
    for p in (MOTOR / "autores" / "_base.py", PASTA / "calculo.py"):
        exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), ns)
    return ns


NS = carregar()
perto = lambda a, b: math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)


def _pares(e):
    return [(str(i + 1), max(hc, ht)) for i, (hc, ht) in enumerate(zip(e["H_compressao_kgf"], e["H_tracao_kgf"]))]


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_cada_hipotese_da_planilha(caso):
    e, esp = caso["entrada"], caso["esperado"]
    cu, D, G, gf = e["coesao_kgf_m2"], e["diametro_m"], e["afloramento_max_m"], e["coef_geotecnico"]
    HR = gf * max(e["H_compressao_kgf"] + e["H_tracao_kgf"])
    assert perto(cu * D, esp["lambda"]) and perto(33 * cu * D * D / 2, esp["A_kgf"])
    for hip in ("hip1", "hip2", "hip4"):
        lmin, d = NS["broms_mod_lmin"](cu, D, G, HR, gf, {"hip1": "1a", "hip2": "2a", "hip4": "4a"}[hip])
        assert perto(lmin, esp[hip]["Lmin_m"]), (hip, lmin, esp[hip]["Lmin_m"])
        for k, v in esp[hip].items():
            if k in d:
                assert perto(d[k], v), (hip, k, d[k], v)
        for lent, chave in ((e["comprimento_enterrado_com_base_m"], "fs_com_base"), (e["comprimento_enterrado_sem_base_m"], "fs_sem_base")):
            for fs in esp[hip][chave]:
                assert perto(lent / lmin, fs)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_escolha_do_caso_igual_a_planilha(caso):
    e, esp = caso["entrada"], caso["esperado"]
    r = NS["broms_modificado"](e["coesao_kgf_m2"], e["diametro_m"], e["afloramento_max_m"],
                               e["comprimento_enterrado_com_base_m"], e["coef_geotecnico"], _pares(e))
    esperado = "1a" if esp["verif_1a"] == "OK" else "2a" if esp["verif_2a"] == "OK" else "4a"
    assert r["caso"] == esperado
    hip = {"1a": "hip1", "2a": "hip2", "4a": "hip4"}[esperado]
    assert perto(r["governa"]["fs"], min(esp[hip]["fs_com_base"]))


def test_solo_sem_coesao_nao_se_aplica():
    pac = json.loads((MOTOR / "autores" / "tubulao_sem_base" / "tombamento_broms_planilha" / "pacote.json").read_text(encoding="utf-8"))
    r = NS["calc_tsb_tombamento_broms_mod"](pac)
    assert r["atende"] == "NA" and r["nao_aplica"]


def test_pacote_com_coesao_usa_o_pior_par_de_hipoteses():
    pac = json.loads((MOTOR / "autores" / "tubulao_sem_base" / "tombamento_broms_planilha" / "pacote.json").read_text(encoding="utf-8"))
    pac["solo"]["coesao_kgf_m2"] = 1600
    r = NS["calc_tsb_tombamento_broms_mod"](pac)
    assert r["fs"] == min(h["fs"] for h in r["hipoteses"])
    assert r["atende"] in ("ATENDE", "NÃO ATENDE")
