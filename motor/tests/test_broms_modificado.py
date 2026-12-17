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


# --- robustez (revisão independente de 17/12): o autor não pode cair onde a planilha não cai ---

def _pacote(coesao=2000, D=None, G=None, hs=None):
    pac = json.loads((MOTOR / "autores" / "tubulao_sem_base" / "tombamento_broms_planilha" / "pacote.json").read_text(encoding="utf-8"))
    pac["solo"]["coesao_kgf_m2"] = coesao
    if D is not None:
        pac["geometria"]["diametro_m"] = D
    if G is not None:
        pac["geometria"]["afloramento_max_m"] = G
    if hs is not None:
        pac["cargas_compressao"] = [dict(pac["cargas_compressao"][0], hipotese=str(i + 1), horizontal_kgf=h) for i, h in enumerate(hs)]
        pac["cargas_tracao"] = [dict(pac["cargas_tracao"][0], hipotese=str(i + 5), horizontal_kgf=h) for i, h in enumerate(hs)]
    return pac


@pytest.mark.parametrize("kw", [dict(D=1.2), dict(D=1.0, G=0.3), dict(hs=[400.0, 300.0])], ids=["D1.2", "D1.0-G0.3", "H-pequeno"])
def test_condicao_da_2a_falha_vai_para_a_4a_sem_erro(kw):
    # a condição da 2ª falha e a raiz de h ficaria negativa: a planilha vai para a 4ª (B183 não depende de h)
    r = NS["calc_tsb_tombamento_broms_mod"](_pacote(**kw))
    assert "erro" not in r
    assert r["detalhe"]["caso"].startswith("4ª")


def test_par_com_h_zero_nao_derruba_e_nao_governa():
    # 1ª hipótese (A ≤ HR) com um par sem carga horizontal: esse par não tomba (a planilha dá #DIV/0! só naquela coluna)
    r = NS["calc_tsb_tombamento_broms_mod"](_pacote(coesao=400, hs=[19875.1, 0.0]))
    assert "erro" not in r and r["detalhe"]["caso"].startswith("1ª")
    assert r["fs"] == min(h["fs"] for h in r["hipoteses"] if h["fs"] is not None)


def test_sem_cargas_nao_se_aplica():
    pac = _pacote()
    pac["cargas_compressao"], pac["cargas_tracao"] = [], []
    r = NS["calc_tsb_tombamento_broms_mod"](pac)
    assert r["atende"] == "NA" and r["nao_aplica"]
