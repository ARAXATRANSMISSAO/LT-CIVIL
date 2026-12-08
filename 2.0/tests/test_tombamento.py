"""Autores do tombamento do cap. 15 de Velloso e Lopes (Fundações): Broms (ruptura) e Winkler (molas, informativo)."""
import math

import pytest

from conftest import caso


def tb():
    from fundacoes import tombamento
    return tombamento


def solo(**k):
    from fundacoes.tubulao_comum import Solo
    base = dict(nome="I", gamma_kgf_m3=1700.0, phi_graus=30.0, coesao_kgf_m2=0.0, aderencia_kgf_cm2=0.3)
    base.update(k)
    return Solo(**base)


# ------------------------------------------------------------------ Broms (Velloso e Lopes, 15.4.2)
def test_areia_curta_eq_15_77():
    # Hu = 0,5·γ·B·L³·Kp / (e + L)
    hu = tb().hu_areia_curta(gamma=1700, B=1.0, L=4.5, Kp=3.0, e=1.8)
    assert hu == pytest.approx(0.5 * 1700 * 1.0 * 4.5 ** 3 * 3.0 / 6.3)


def test_areia_longa_eq_15_79_satisfaz_a_equacao():
    g, B, Kp, e, Mu = 1700, 1.0, 3.0, 1.8, 30000.0
    hu = tb().hu_areia_longa(gamma=g, B=B, Kp=Kp, e=e, Mu=Mu)
    assert hu * (e + 0.55 * math.sqrt(hu / (g * B * Kp))) == pytest.approx(Mu, rel=1e-6)


def test_argila_curta_eqs_15_83_a_15_85():
    Su, B, L, e = 3000.0, 1.0, 5.0, 1.8
    hu = tb().hu_argila_curta(Su=Su, B=B, L=L, e=e)
    z0 = hu / (9 * Su * B)
    assert hu * (e + 1.5 * B + 0.5 * z0) == pytest.approx(2.25 * B * Su * (L - 1.5 * B - z0) ** 2, rel=1e-6)
    assert tb().hu_argila_curta(Su=Su, B=B, L=1.2, e=e) == 0      # L ≤ 1,5B: sem resistência


def test_argila_longa_momento_igual_mu():
    Su, B, e, Mu = 3000.0, 1.0, 1.8, 40000.0
    hu = tb().hu_argila_longa(Su=Su, B=B, e=e, Mu=Mu)
    z0 = hu / (9 * Su * B)
    assert hu * (e + 1.5 * B + 0.5 * z0) == pytest.approx(Mu, rel=1e-9)


def test_broms_areia_seca_curta_igual_a_planilha():
    # sem Mu (etapa geotécnica) e sem submersão, o FS é o mesmo da planilha ARAXA (Mr/Md)
    from fundacoes.tubulao_sem_base import Geometria
    from fundacoes.tubulao_comum import Materiais, Carga, fatores_solo, verificar_tombamento
    e = caso("tubulao_sem_base_1")
    mat = Materiais(**e["materiais"])
    s = solo()
    g = Geometria(diametro_m=1.0, comprimento_enterrado_m=4.5, afloramento_min_m=0.3, afloramento_max_m=1.8)
    cargas = [Carga(**c) for c in e["cargas_compressao"] + e["cargas_tracao"]]
    r = tb().broms_livro(s, g, mat, fatores_solo(s), cargas, Mu=None)
    plan = verificar_tombamento(s, g, mat, fatores_solo(s), cargas)
    assert r["fs"] == pytest.approx(plan["momento_resistente_kgfm"] / plan["momento_solicitante_kgfm"], rel=1e-3)
    assert r["caso"] == "curta" and r["atende"] == (r["fs"] >= 1)


def test_broms_submerso_usa_gamma_efetivo_e_menor_hu():
    from fundacoes.tubulao_sem_base import Geometria
    from fundacoes.tubulao_comum import Materiais, Carga, fatores_solo
    e = caso("tubulao_sem_base_1")
    mat = Materiais(**e["materiais"]); cargas = [Carga(**c) for c in e["cargas_compressao"]]
    g = Geometria(diametro_m=1.0, comprimento_enterrado_m=4.5, afloramento_min_m=0.3, afloramento_max_m=1.8)
    seco = tb().broms_livro(solo(), g, mat, fatores_solo(solo()), cargas, Mu=None)
    sub = tb().broms_livro(solo(submerso=True), g, mat, fatores_solo(solo()), cargas, Mu=None)
    assert sub["Hu_kgf"] == pytest.approx(seco["Hu_kgf"] * 700 / 1700)


def test_broms_longa_governa_com_mu_pequeno_e_misto_usa_o_menor():
    from fundacoes.tubulao_sem_base import Geometria
    from fundacoes.tubulao_comum import Materiais, Carga, fatores_solo
    e = caso("tubulao_sem_base_1")
    mat = Materiais(**e["materiais"]); cargas = [Carga(**c) for c in e["cargas_compressao"]]
    g = Geometria(diametro_m=1.0, comprimento_enterrado_m=6.0, afloramento_min_m=0.3, afloramento_max_m=1.8)
    r = tb().broms_livro(solo(), g, mat, fatores_solo(solo()), cargas, Mu=500.0)
    assert r["caso"] == "longa" and r["Hu_kgf"] == pytest.approx(r["Hu_longa_kgf"])
    m = tb().broms_livro(solo(coesao_kgf_m2=2000.0), g, mat, fatores_solo(solo()), cargas, Mu=None)
    assert m["modelo_solo"] == "areia e argila (menor)"
    assert m["Hu_kgf"] == pytest.approx(min(m["Hu_areia_kgf"], m["Hu_argila_kgf"]))


# ------------------------------------------------------------------ Winkler (molas do livro), arenoso e argiloso
def test_classe_pelos_parametros():
    # arenoso: compacidade por φ; argiloso: consistência por qu = 2c (faixas da Tab. 6.1)
    assert tb().classe_por_natureza(solo(phi_graus=28), "arenoso") == "areia_fofa"
    assert tb().classe_por_natureza(solo(phi_graus=32), "arenoso") == "areia_media"
    assert tb().classe_por_natureza(solo(phi_graus=36), "arenoso") == "areia_compacta"
    assert tb().classe_por_natureza(solo(coesao_kgf_m2=3000), "argiloso") == "argila_mole"         # qu = 0,6 kgf/cm²
    assert tb().classe_por_natureza(solo(coesao_kgf_m2=7500), "argiloso") == "argila_rija"         # qu = 1,5
    assert tb().classe_por_natureza(solo(coesao_kgf_m2=15000), "argiloso") == "argila_muito_rija"  # qu = 3,0
    assert tb().classe_por_natureza(solo(coesao_kgf_m2=25000), "argiloso") == "argila_dura"        # qu = 5,0


def test_molas_areia_tab_15_2_com_correcao_b_sobre_B():
    K = dict(tb().molas("areia_media", submerso=False, B=1.0, L=3.0))
    nh = 7.1e6 / 9.80665 * 0.30 / 1.0          # kgf/m³
    assert K[0.0] == 0 and K[1.0] == pytest.approx(nh * 1.0 * 1.0) and K[3.0] == pytest.approx(nh * 3.0 * 0.5)
    Ks = dict(tb().molas("areia_media", submerso=True, B=1.0, L=3.0))
    assert Ks[1.0] == pytest.approx(4.4e6 / 9.80665 * 0.30)


def test_molas_argila_rija_tab_6_1_constante():
    K = dict(tb().molas("argila_rija", submerso=False, B=1.2, L=2.0))
    kh = 2.4e6 * 0.30 / 1.2                    # kgf/m³ (2,4 kgf/cm³ corrigido por b/B)
    assert K[1.0] == pytest.approx(kh * 1.2 * 1.0) and K[0.0] == pytest.approx(kh * 1.2 * 0.5)


def test_winkler_equilibrio_e_resultados():
    from fundacoes.tubulao_sem_base import Geometria
    from fundacoes.tubulao_comum import Materiais, Carga
    e = caso("tubulao_sem_base_1")
    mat = Materiais(**e["materiais"]); cargas = [Carga(**c) for c in e["cargas_compressao"]]
    g = Geometria(diametro_m=1.0, comprimento_enterrado_m=5.0, afloramento_min_m=0.3, afloramento_max_m=1.8)
    for nat in ("arenoso", "argiloso"):
        r = tb().winkler(solo(coesao_kgf_m2=8000), g, mat, cargas, nat)
        assert r["informativo"] is True and r["fs"] is None and r["atende"] is True and r["natureza"] == nat
        assert r["y_topo_mm"] > 0 and r["M_max_kgfm"] > 0
        assert abs(r["erro_forca_kgf"]) < 1e-6 * r["H_kgf"]
        assert 0 <= r["z_M_max_m"] <= 5.0
        assert len(r["perfil"]) > 10 and {"z_m", "y_mm", "M_kgfm"} <= set(r["perfil"][0])


# ------------------------------------------------------------------ autores no motor
def test_tombamento_tem_os_tres_autores_e_winkler_nao_governa():
    from fundacoes import api
    r = api.dimensionar(caso("tubulao_sem_base_1"))
    v = next(d for d in r["solos"].values() if d["adotada"])["adotada"]["verificacao"]["verificacoes"]["tombamento"]
    assert set(v["autores"]) == {"broms", "broms_livro", "winkler_arenoso", "winkler_argiloso"}
    assert v["autor"] in ("broms", "broms_livro")
    assert v["autores"]["winkler_arenoso"]["informativo"] is True and v["autores"]["winkler_argiloso"]["informativo"] is True


def test_escolher_winkler_e_erro():
    from fundacoes import autores
    v = {"tombamento": {"fs": 1.3, "hipotese": "H", "atende": True}}
    with pytest.raises(ValueError, match="informativo"):
        autores.aplicar("tubulao_sem_base", v, {"tombamento": "winkler_arenoso"},
                        extras={"tombamento": {"winkler_arenoso": {"fs": None, "atende": True, "informativo": True}}})


def test_golden_inalterado_pelo_novo_solo():
    # os campos novos do solo são opcionais: a entrada antiga continua válida
    from fundacoes import api
    api.verificar(caso("tubulao_com_base_1"))


def test_api_verificar_autores_traz_cap15_por_solo():
    from fundacoes import api
    e = caso("tubulao_sem_base_1")
    r = api.verificar_autores(e)
    s0 = e["solos"][0]["nome"]
    t = r["solos"][s0]["tombamento"]
    assert set(t["autores"]) == {"broms", "broms_livro", "winkler_arenoso", "winkler_argiloso"}
    assert t["autores"]["broms_livro"]["caso"] in ("curta", "longa")
    assert "perfil" not in t["autores"]["winkler_arenoso"]          # o perfil completo não vai para a memória
    import json; json.dumps(r, allow_nan=False)
