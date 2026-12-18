"""Viga L (ancoragem de estai): motor do tipo e autores, contra os 15 casos da planilha VIGA L.xlsm e os livros.

Decisões da usuária em 18/12/2026 que mudam número em relação à planilha:
  V4 — categoria 2: menor entre a ruptura generalizada (com D) e a localizada; a planilha escolhe por D × Dc.
  V7 — placa: W por cm de largura; a planilha usa W da placa inteira (FS 21,6 -> 1,08).
Todo o resto confere com os valores gravados da planilha (celulas_planilha.json, lidos do xlsm), a 1e-9.
"""
import json
import math
from pathlib import Path

import pytest

from conftest import MOTOR, rodar_motor

PASTA = MOTOR / "autores" / "viga_l"
EXEMPLOS = {"M2EL (0Aa)": "exemplo_0Aa.json", "M2EL": "exemplo_M2EL.json", "M2EL (0Ab)": "exemplo_0Ab.json"}
perto = lambda a, b, rel=1e-6: math.isclose(a, b, rel_tol=rel, abs_tol=1e-6)

_SAIDAS = {}


def saida(aba):
    if aba not in _SAIDAS:
        _SAIDAS[aba] = rodar_motor("viga_l", PASTA / EXEMPLOS[aba])
    return _SAIDAS[aba]


CELULAS = json.loads((PASTA / "celulas_planilha.json").read_text(encoding="utf-8"))["abas"]
CASOS_CEL = [(aba, solo) for aba in CELULAS for solo in CELULAS[aba]["solos"]]


@pytest.mark.parametrize("aba,solo", CASOS_CEL, ids=[f"{a}-{s}" for a, s in CASOS_CEL])
def test_caso_contra_as_celulas_da_planilha(aba, solo):
    # compara direto com os valores gravados do xlsm (precisão total), tolerância 1e-9
    r = saida(aba)
    assert r["erros"] == {}
    x, cel = r["resultados"][solo], CELULAS[aba]["solos"][solo]
    for k in ("Vconc_m3", "Vsc_m3", "Vsolo_m3", "Pf_kgf", "Psc_kgf", "PS_kgf", "D_m", "Dc_m"):
        assert perto(x[k], cel[k], 1e-9), k
    assert x["condicao"] == cel["condicao"]
    a = x["autores"]["arrancamento"]["vl.arrancamento.grenoble"]
    fs = {h["nome"]: h["fs"] for h in a["hipoteses"]}
    if a["detalhe"]["categoria"] == 1:
        assert perto(a["fs"], cel["FS_arrancamento_B30"], 1e-9)
    else:   # V4: os dois regimes conferem célula a célula e governa o menor
        ger = next(v for n, v in fs.items() if "generalizada" in n)
        loc = next(v for n, v in fs.items() if "localizada" in n)
        assert perto(ger, cel["FS_cat2_arenoso"], 1e-9) and perto(loc, cel["FS_cat2_localizada"], 1e-9)
        assert perto(a["fs"], min(ger, loc), 1e-12)
    assert x["arrancamento"] == ("ATENDE" if a["fs"] >= 1.35 else "NÃO ATENDE")
    assert perto(x["FS_lateral"], cel["FS_lateral_rankine"], 1e-9)
    assert x["lateral"] == ("ATENDE" if x["FS_lateral"] >= 1.2 else "NÃO ATENDE")
    assert perto(x["autores"]["lateral"]["vl.lateral.tensao_admissivel"]["fs"], cel["FS_lateral_tensao"], 1e-9)
    assert perto(x["M_long_aba_horizontal_kgfm"], cel["M_long_aba_horizontal_kgfm"], 1e-9)
    assert perto(x["As_long_aba_horizontal_cm2"], cel["As_long_aba_horizontal_cm2"], 1e-9)
    est, ce = r["estrutura"], CELULAS[aba]["estrutura"]
    assert perto(est["As_long_aba_vertical_cm2"], cel["As_long_aba_vertical_cm2"], 1e-9)
    for k in ce:
        assert perto(est[k], ce[k], 1e-9), k


def test_placa_w_por_cm_v7():
    # V7: W = e²/6 por cm de largura; σ = M/W = Trd/L²·(L/2)(L/4)/(e²/6), FS = 0,9·fyk/γs/σ
    est = saida("M2EL (0Aa)")["estrutura"]
    Trd = 1.1 * math.sqrt(9175 ** 2 + 4700 ** 2 + 4024 ** 2)
    sigma = (Trd / 20 ** 2) * 10 * 5 / (1.587 ** 2 / 6)
    assert perto(est["FS_placa"], 0.9 * 5000 / 1.15 / sigma, 1e-12) and 1.07 < est["FS_placa"] < 1.09


def _transcricao_flexao(a, b, l, c, dm, N1, N1v, N3, N4, H, gs, V=9175.0, HRT=math.hypot(4700, 4024)):
    """Transcrição independente das células B141–B154, B176–B189, B212–B225, B251–B264 (planilha VIGA L)."""
    cob, fcd, fyd, ce, h = 4, 179, 5000 / 1.15, 1.1, c * 100
    def As(M, bw, dd):
        x = 1.25 * dd * (1 - (1 - M / (0.425 * bw * dd ** 2 * fcd / 100)) ** 0.5)
        return M / ((dd - 0.4 * x) * (fyd / 100))
    return {"As1": As(a * ((l / 2 - dm / 2) ** 2) / 2 * (ce * V / (l * a) - 0.9 * (2500 * c + gs * (H - c))), b * 100, h - (cob + 0.5 * N1 / 10 + N3 / 10)),
            "As2": As(b * ((l / 2 - dm / 2) ** 2) / 2 * (ce * HRT / (l * a)), a * 100, h - (cob + 0.5 * N1v / 10 + N4 / 10)),
            "As3": As(ce * V / (l * b) * (b - c) ** 2 / 2, l * 100, h - cob - 0.5 * N3 / 10),
            "As4": As(ce * HRT / (l * a) * (a - c) ** 2 / 2, l * 100, h - (cob + 0.5 * N1 / 10))}


def test_flexao_com_a_diferente_de_b_e_bitolas_diferentes():
    # os exemplos têm a = b e bitolas iguais duas a duas: aqui uma troca a/b ou N1/N1v/N3/N4 apareceria
    e = json.loads((PASTA / "exemplo_0Aa.json").read_text(encoding="utf-8"))
    viga = {"a": 0.6, "b": 0.45, "l": 1.3, "c": 0.17, "d": 0.35}
    bit = {"N1": 12.5, "N1v": 10, "N3": 8, "N4": 6.3}
    s = dict(e["solos"][1])   # solo II: γ 1500, H 3
    r = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"viga": viga, "bitolas_mm": bit, "solos": [s]})
    esp = _transcricao_flexao(0.6, 0.45, 1.3, 0.17, 0.35, 12.5, 10, 8, 6.3, s["H_m"], s["gamma_kgf_m3"])
    est, x = r["estrutura"], r["resultados"]["II"]
    assert perto(x["As_long_aba_horizontal_cm2"], esp["As1"], 1e-12)
    assert perto(est["As_long_aba_vertical_cm2"], esp["As2"], 1e-12)
    assert perto(est["As_transv_aba_horizontal_cm2"], esp["As3"], 1e-12)
    assert perto(est["As_transv_aba_vertical_cm2"], esp["As4"], 1e-12)


def test_categoria_1_com_D_maior_que_Dc():
    # transcrição de I43–I53: solo V (γ 1000, φ 22), H = 6, solo-cimento 0,5 -> FS 2,7425; usa D/R como a planilha
    e = json.loads((PASTA / "exemplo_0Aa.json").read_text(encoding="utf-8"))
    s = dict(e["solos"][4], H_m=6, solo_cimento_m=0.5)
    x = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"solos": [s]})["resultados"]["V"]
    assert x["condicao"] == "D > Dc" and abs(x["FS_arrancamento"] - 2.7425) < 5e-5
    assert x["regime_arrancamento"] == "Categoria 1, D > Dc"


def test_solo_cimento_e_submerso():
    e = json.loads((PASTA / "exemplo_0Aa.json").read_text(encoding="utf-8"))
    s = dict(e["solos"][2], submerso="Sim")       # solo III com sc 0,2 (A = 0,7, B = 0,7, L = 1,6)
    x = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"solos": [s]})["resultados"]["III"]
    Vc = 0.1775
    assert perto(x["Vsc_m3"], 0.7 * 0.7 * 1.6 - Vc) and perto(x["Pf_kgf"], Vc * 1500)    # só o concreto perde 1000
    assert perto(x["D_m"], 3.0 - 0.7 / 2)
    s2 = dict(s, submerso="Não")
    x2 = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"solos": [s2]})["resultados"]["III"]
    assert perto(x2["Pf_kgf"], Vc * 2500)


def test_argiloso_usa_a_coesao_e_tipo_invalido_da_erro():
    e = json.loads((PASTA / "exemplo_0Aa.json").read_text(encoding="utf-8"))
    base = dict(e["solos"][0], tipo="Coesivo")
    f = lambda c: rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"solos": [dict(base, c_kgf_m2=c)]})["resultados"]["I"]
    x0, x1 = f(0), f(2000)
    assert "argiloso" in x0["autores"]["arrancamento"]["vl.arrancamento.grenoble"]["hipoteses"][0]["nome"]
    assert x1["FS_arrancamento"] > x0["FS_arrancamento"] and x1["FS_lateral"] > x0["FS_lateral"]
    r = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"solos": [dict(base, tipo="Rocha")]})
    assert "tipo de solo" in r["erros"]["I"]


def test_sem_carga_horizontal_ou_vertical_nao_quebra():
    r = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"cargas_kgf": {"V": 9175, "HTT": 0, "HLT": 0}})
    assert r["erros"] == {} and all(x["lateral"] == "ATENDE" and x["FS_lateral"] is None for x in r["resultados"].values())
    r = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"cargas_kgf": {"V": 0, "HTT": 4700, "HLT": 4024}})
    assert r["erros"] == {} and all(x["arrancamento"] == "ATENDE" for x in r["resultados"].values())


def test_tensao_admissivel_sem_sadm_nao_se_aplica():
    e = json.loads((PASTA / "exemplo_0Aa.json").read_text(encoding="utf-8"))
    s = dict(e["solos"][0], sadm_kgf_cm2=None)
    x = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"solos": [s]})["resultados"]["I"]
    ta = x["autores"]["lateral"]["vl.lateral.tensao_admissivel"]
    assert ta["atende"] == "NA" and ta["nao_aplica"] and x["lateral"] == "ATENDE"   # o padrão (Rankine) segue


def test_dominio_4_e_secao_insuficiente_nao_apagam_a_geotecnia():
    # V = 45000: aba horizontal com x/d ≈ 0,76 > 0,628 (planilha marca armadura dupla); V = 60000: seção insuficiente
    r = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"cargas_kgf": {"V": 45000, "HTT": 4700, "HLT": 4024}})
    x = r["resultados"]["I"]
    assert r["erros"] == {} and x["estrutura"] == "NÃO ATENDE" and any("domínio 4" in a for a in x["avisos_estrutura"])
    assert x["FS_arrancamento"] > 0 and x["FS_lateral"] > 0
    r = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"cargas_kgf": {"V": 60000, "HTT": 4700, "HLT": 4024}})
    assert r["erros"] == {} and len(r["resultados"]) == 5
    x = r["resultados"]["I"]
    assert x["estrutura"] == "NÃO ATENDE" and any("insuficiente" in a for a in x["avisos_estrutura"])
    assert x["FS_arrancamento"] > 0 and x["situacao"] == "NÃO ATENDE"


def test_solo_II_0Aa_categoria_2_fica_com_o_menor():
    # planilha: D > Dc -> localizada 3,547; decisão V4: generalizada 2,819 governa
    x = saida("M2EL (0Aa)")["resultados"]["II"]
    a = x["autores"]["arrancamento"]["vl.arrancamento.grenoble"]
    assert len(a["hipoteses"]) == 2
    assert perto(a["fs"], 2.81901, 1e-5) and "generalizada" in a["hipotese"]
    assert perto(max(h["fs"] for h in a["hipoteses"]), 3.54675, 1e-5)


def test_categoria_2_com_D_igual_a_Dc_nao_quebra():
    # a planilha dá #N/D (sem ramo); calculando os dois regimes, sempre há resultado
    e = json.loads((PASTA / "exemplo_0Aa.json").read_text(encoding="utf-8"))
    s = e["solos"][0]
    Dc = 5 * 2 * ((0.5 + 0) + (1.2 + 0)) / (2 * math.pi)
    s["H_m"] = Dc + 0.15
    r = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"solos": [s]})
    x = r["resultados"][s["nome"]]
    assert r["erros"] == {} and x["condicao"] == "D = Dc" and x["FS_arrancamento"] > 0
    a = x["autores"]["arrancamento"]["vl.arrancamento.grenoble"]
    assert len(a["hipoteses"]) == 2 and perto(a["fs"], min(h["fs"] for h in a["hipoteses"]), 1e-12)


def test_categoria_invalida_da_erro_no_solo():
    e = json.loads((PASTA / "exemplo_0Aa.json").read_text(encoding="utf-8"))
    s = dict(e["solos"][0], categoria=3)
    r = rodar_motor("viga_l", PASTA / "exemplo_0Aa.json", {"solos": [s]})
    assert "categoria" in r["erros"][s["nome"]]


def test_fs_minimos_v6():
    r = saida("M2EL")
    assert r["fs_min"]["arrancamento"] == 1.35 and r["fs_min"]["lateral"] == 1.2
    x = r["resultados"]
    assert x["V"]["arrancamento"] == "NÃO ATENDE"          # 0,716
    assert x["I"]["lateral"] == "NÃO ATENDE"                # 1,020 < 1,2
    assert x["III"]["lateral"] == "ATENDE"                  # 1,259
    assert x["I"]["situacao"] == "NÃO ATENDE"


def _ns():
    ns = {}
    for p in (MOTOR / "autores" / "_base.py", PASTA / "arrancamento_grenoble" / "calculo.py"):
        exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), ns)
    return ns


def test_livro_grelha_categoria_2():
    # Fundações para LT – Dim. e Execução, PDF p.88–91: φ 25°, α = −φ/4, D/R = 1,45 -> f/H 0,77; Mc 0,83; Mφγ 0,22; Mq 0,27
    k = _ns()["grenoble_coefs"](25, -25 / 4, 2.30 / (10 / (2 * math.pi)))
    assert abs(k["f_H"] - 0.77) < 0.011 and abs(k["Mc"] - 0.83) < 0.011
    assert abs(k["Mphi_gamma"] - 0.22) < 0.011 and abs(k["Mq"] - 0.27) < 0.011


def test_livro_tabela_X11_mphi_circular():
    f = _ns()["grenoble_mphi_circular"]
    for phi, tab in ((20, 26.9), (25, 25.0), (30, 23.3)):
        assert abs(f(phi) - tab) < 0.06


def test_autores_registrados():
    ns = {}
    for p in ["autores/_base.py", "autores/_maestro.py", "autores/viga_l/arrancamento_grenoble/calculo.py",
              "autores/viga_l/lateral_rankine/calculo.py", "autores/viga_l/lateral_tensao_admissivel/calculo.py"]:
        exec(compile((MOTOR / p).read_text(encoding="utf-8"), p, "exec"), ns)
    ids = {m["id"]: m["padrao"] for m in ns["REGISTRO"]}
    assert ids == {"vl.arrancamento.grenoble": True, "vl.lateral.rankine": True, "vl.lateral.tensao_admissivel": False}
