"""Bloco ancorado em rocha: motor do tipo e autores, contra as células da planilha BLOCO ANCORADO.xlsx (aba M5AH-VIb (0A)),
transformadas pelas decisões da usuária de 17 e 18/12/2026 (09-pendencias.md §5), e contas feitas à mão.

O que muda em relação à planilha e como o teste deduz o esperado das células:
  R9  peso de terra na reação: Nt = Nt_planilha − PS_mín/n (PS_mín = (A² − a²)·Lfmin·γrocha, uniforme em todos os furos);
  17/12 FS em força: cone individual = (FS em comprimento)² × (π·tg30°/cos30°)/2,1;
  R8  cone do grupo pela geometria: SL = 4·(Lb/cos30°)·L1 + π·tg30°/cos30°·Lb²;
  R1  tensão combinada com o Nt do furo e o H da hipótese de tração;
  17/12 sem o 1,1 duplo na base; W0 = A·La²/6; R4 sem as 11 barras fixas; R3 d = La − cob − φ.
A compressão não muda (N = C·1,1 + PfM + PS, igual à planilha).
"""
import json
import math

import pytest

from conftest import MOTOR, rodar_motor

PASTA = MOTOR / "autores" / "bloco_ancorado"
EX = PASTA / "exemplo_M5AH.json"
CEL = json.loads((PASTA / "celulas_planilha.json").read_text(encoding="utf-8"))["celulas"]
perto = lambda a, b, rel=1e-9: math.isclose(a, b, rel_tol=rel, abs_tol=1e-9)
K30 = math.pi * math.tan(math.radians(30)) / math.cos(math.radians(30))
PS_MIN = (2.4 ** 2 - 0.8 ** 2) * 1.2 * 2000            # 12 288 kgf
_S = {}


def saida(alt=None):
    chave = json.dumps(alt, sort_keys=True)
    if chave not in _S:
        _S[chave] = rodar_motor("bloco_ancorado", EX, alt)
    return _S[chave]


def linha():
    r = saida()
    assert r["erros"] == {}
    return r["resultados"]["VIb"]


def nt_novo(i):
    return CEL["90"][i] - PS_MIN / 8


def test_pesos_iguais_a_planilha():
    g = linha()["geometria"]
    assert perto(g["PP_kgf"], CEL["L28"]) and perto(g["PfM_kgf"], CEL["L29"]) and perto(g["PS_max_kgf"], CEL["L30"])
    assert perto(g["Sx2_m2"], CEL["C66"]) and perto(g["Sy2_m2"], CEL["D66"])


@pytest.mark.parametrize("i", range(4))
def test_reacao_com_peso_de_terra(i):
    assert perto(linha()["tracao_hipoteses"][i]["Nt_kgf"], nt_novo(i))


@pytest.mark.parametrize("i", range(4))
def test_compressao_igual_a_planilha(i):
    h = linha()["autores"]["compressao"]["ba.compressao.rocha"]["detalhe"]["hipoteses"][i]
    assert perto(h["sigma_max_kgf_cm2"], CEL["108"][i]) and perto(h["fs"], CEL["109"][i])


@pytest.mark.parametrize("i", range(4))
def test_arrancamento_das_celulas(i):
    h = linha()["autores"]["arrancamento"]["ba.arrancamento.chumbadores"]["detalhe"]["hipoteses"][i]
    nt0, nt = CEL["90"][i], nt_novo(i)
    assert perto(h["FS_aderencia"], CEL["119"][i] * nt0 / nt)                    # mesma Ru, Nt menor
    assert perto(h["FS_cone_individual"], CEL["125"][i] ** 2 * K30 / 2.1 * nt0 / nt)   # FS em força, π·tg30/cos30
    SL_geo = 4 * (4.55 / math.cos(math.radians(30))) * 2.1 + K30 * 4.55 ** 2
    assert perto(h["FS_cone_grupo"], CEL["133"][i] * nt0 / nt * SL_geo / (CEL["130"][i] / 1e4))
    assert perto(h["fs"], min(h["FS_aderencia"], h["FS_cone_individual"], h["FS_cone_grupo"]), 1e-12)


def test_arrancamento_governa_e_minimo_125():
    a = linha()["autores"]["arrancamento"]["ba.arrancamento.chumbadores"]
    assert a["hipotese"].startswith("A5 11HR") and "aderência" in a["hipotese"]
    assert perto(a["fs"], CEL["119"][2] * CEL["90"][2] / nt_novo(2)) and a["atende"] == "ATENDE"   # 1,305 ≥ 1,25


@pytest.mark.parametrize("i", range(4))
def test_aco_do_chumbador_r13(i):
    c = linha()["chumbador"]
    assert perto(c["fyd_chumbador_kgf_cm2"], CEL["C10"]) and perto(c["As_furo_cm2"], CEL["C97"]) and c["barras_por_furo"] == 2
    assert perto(c["hipoteses"][i]["FS_aco"], CEL["98"][i] * CEL["90"][i] / nt_novo(i))


@pytest.mark.parametrize("i", range(4))
def test_tensao_combinada_r1(i):
    e = json.loads(EX.read_text(encoding="utf-8"))
    t = e["cargas_tracao"][i]
    As = CEL["C97"]
    s = nt_novo(i) / As
    tau = math.hypot(t["HT"], t["HL"]) * 1.1 / (8 * As)
    s1 = (s + math.sqrt(s * s + 4 * tau * tau)) / 2
    assert perto(linha()["chumbador"]["hipoteses"][i]["FS_tensao_combinada"], CEL["C10"] / s1)


def test_ancoragem_bloco_e_nata():
    anc = linha()["chumbador"]["ancoragens"]
    assert perto(anc["bloco"]["lb_cm"], CEL["N95"]) and perto(anc["nata"]["lb_cm"], CEL["R95"])
    ratio = (max(nt_novo(i) for i in range(4)) / CEL["C10"]) / CEL["C97"]
    assert perto(anc["bloco"]["lb_nec_cm"], CEL["N95"] * 0.7 * ratio) and anc["bloco"]["disponivel_cm"] == pytest.approx(75)
    assert perto(anc["nata"]["lb_nec_cm"], CEL["R95"] * ratio) and anc["nata"]["disponivel_cm"] == pytest.approx(455)   # S99 corrigido


def test_base_do_bloco():
    b = linha()["base"]
    assert perto(b["Md_min_kgfm"], CEL["C206"] / 0.8)            # W0 com La² (a planilha usava La³)
    assert perto(b["d_flexao_cm"], CEL["L22"])
    for i in range(4):
        assert perto(b["face_superior"][i]["Md_kgfm"], CEL["205"][i] / 1.1 * nt_novo(i) / CEL["90"][i])   # sem o 1,1 duplo
        # face inferior: Fr com σmáx sem arredondar e Md sem o 1,1 duplo
        assert perto(b["face_inferior"][i]["Md_kgfm"], CEL["108"][i] * 240 ** 2 / 2 * 2.4 / 4)
    # R4: sem barras fixas extras. Na versão atual da planilha a J206 (as 11 barras) está vazia e K206 = 15, igual ao motor
    assert b["n_barras_sup"] == CEL["K206"] == 15
    assert b["n_barras_inf"] == math.ceil(max(CEL["216"]) / 1.1 / (math.pi * 1.6 ** 2 / 4) - 1e-12)   # K214 = 26 com o 1,1 duplo
    assert b["d_cisalhamento_cm"] == pytest.approx(80 - 5 - 1.6)       # R3


def _M_envoltoria(H, N, tg, tracao):
    """Transcrição independente: maior |H·1,1·Hmax − N·1,1·e1 ± PF·e2| entre o fuste mínimo (1,5 m) e o máximo (4,1 m)."""
    out = []
    for h in (1.5, 4.1):
        e1 = h * tg; PFe2 = 0.8 ** 2 * h * 2500 * e1 / 2
        out.append(abs(H * 1.1 * 4.9 - N * 1.1 * e1 + (PFe2 if tracao else -PFe2)))
    return max(out)


@pytest.mark.parametrize("tg", [0.05, 0.1, 0.25])
def test_excentricidade_do_fuste_r9(tg):
    e = json.loads(EX.read_text(encoding="utf-8"))
    g = dict(e["geometria"], tan_alfa_long=tg, tan_alfa_trans=tg / 2)
    x = saida({"geometria": g})["resultados"]["VIb"]
    assert not any("inclinação" in a for a in x["avisos"])
    for i, c in enumerate(e["cargas_tracao"]):
        h = x["tracao_hipoteses"][i]
        assert perto(h["M_T_kgfm"], _M_envoltoria(c["HT"], c["T"], tg / 2, True))
        assert perto(h["M_L_kgfm"], _M_envoltoria(c["HL"], c["T"], tg, True))
    for i, c in enumerate(e["cargas_compressao"]):
        h = x["compressao_hipoteses"][i]
        assert perto(h["M_L_kgfm"], _M_envoltoria(c["HL"], c["C"], tg, False))


def test_excentricidade_quando_o_momento_troca_de_sinal():
    # tg 0,25 na C3 1I: com o fuste mínimo o alívio quase zera o momento; com o máximo ele troca de sinal e cresce
    e = json.loads(EX.read_text(encoding="utf-8"))
    g = dict(e["geometria"], tan_alfa_long=0.25, tan_alfa_trans=0.25)
    x = saida({"geometria": g})["resultados"]["VIb"]
    c = x["compressao_hipoteses"][0]
    assert c["h_fuste_L_m"] == 4.1 and c["M_L_kgfm"] + c["M_T_kgfm"] > 140000
    a = x["autores"]["compressao"]["ba.compressao.rocha"]["detalhe"]["hipoteses"][0]
    assert a["fs"] < 1 and a["atende"] == "NÃO ATENDE"        # σmáx ≈ 8,5 > σr = 8


def test_uma_so_inclinacao_avisa():
    e = json.loads(EX.read_text(encoding="utf-8"))
    x = saida({"geometria": dict(e["geometria"], tan_alfa_long=0.1)})["resultados"]["VIb"]
    assert any("só uma inclinação" in a for a in x["avisos"])


def test_sem_inclinacao_avisa():
    av = linha()["avisos"]
    assert any("excentricidade" in a for a in av) and any("N1" in a for a in av)


def test_deslizamento_com_mu():
    e = json.loads(EX.read_text(encoding="utf-8"))
    roc = [dict(e["rochas"][0], mu_atrito=0.6)]
    x = saida({"rochas": roc})["resultados"]["VIb"]
    d = x["autores"]["deslizamento"]["ba.deslizamento.atrito"]
    fs = min(0.6 * (c["C"] + CEL["L28"] + PS_MIN) / (math.hypot(c["HT"], c["HL"]) * 1.1) for c in e["cargas_compressao"])
    assert perto(d["fs"], fs) and d["atende"] == "ATENDE" and x["deslizamento"] == "ATENDE"
    # sem μ: NA na linha e no aviso, nunca "ATENDE" disfarçado
    ln = linha()
    assert ln["autores"]["deslizamento"]["ba.deslizamento.atrito"]["atende"] == "NA" and ln["deslizamento"] == "NA"
    assert any("deslizamento" in a for a in ln["avisos"])


@pytest.mark.parametrize("n", [4, 8, 12, 16, 20])
def test_padroes_de_furos(n):
    ns = {}
    exec(compile((MOTOR / "bloco_ancorado.py").read_text(encoding="utf-8").replace("if 'PARTES_CARREGADAS' not in globals():", "if False:"),
                 "bloco_ancorado.py", "exec"), ns)
    pts = ns["posicoes_furos"](n, 2.1)
    assert len(pts) == n == len(set(pts))
    assert all(max(abs(x), abs(y)) == pytest.approx(105) for x, y in pts)   # todos no perímetro
    assert sum(x for x, _ in pts) == pytest.approx(0) and sum(y for _, y in pts) == pytest.approx(0)


def test_numero_de_furos_invalido_e_sem_tracao():
    e = json.loads(EX.read_text(encoding="utf-8"))
    r = saida({"geometria": dict(e["geometria"], n_furos=10)})
    assert "furos" in r["erros"]["VIb"]
    r = saida({"cargas_tracao": []})
    x = r["resultados"]["VIb"]
    assert x["autores"]["arrancamento"]["ba.arrancamento.chumbadores"]["atende"] == "NA" and x["arrancamento"] == "NA"


def test_autores_registrados():
    ns = {}
    for p in ["autores/_base.py", "autores/_maestro.py", "autores/bloco_ancorado/compressao_rocha/calculo.py",
              "autores/bloco_ancorado/arrancamento_chumbadores/calculo.py", "autores/bloco_ancorado/deslizamento_atrito/calculo.py"]:
        exec(compile((MOTOR / p).read_text(encoding="utf-8"), p, "exec"), ns)
    assert {m["id"] for m in ns["REGISTRO"]} == {"ba.compressao.rocha", "ba.arrancamento.chumbadores", "ba.deslizamento.atrito"}


def test_face_superior_com_12_furos():
    # C205 com 12 furos: Nt × (4·105 + 2·35) — todos os furos de um lado (x > 0) com o braço de cada um
    e = json.loads(EX.read_text(encoding="utf-8"))
    x = saida({"geometria": dict(e["geometria"], n_furos=12)})["resultados"]["VIb"]
    for h, b in zip(x["tracao_hipoteses"], x["base"]["face_superior"]):
        assert perto(b["Md_kgfm"], h["Nt_kgf"] * (4 * 105 + 2 * 35) / 100)


def test_barras_por_furo_atendem_a_tensao_combinada():
    e = json.loads(EX.read_text(encoding="utf-8"))
    x = saida({"geometria": dict(e["geometria"], n_furos=16)})["resultados"]["VIb"]
    c = x["chumbador"]
    assert c["FS_tensao_combinada"] >= 1.25 and c["FS_aco"] >= 1 and c["tensao_combinada"] == "ATENDE"
    assert c["barras_por_furo"] == 2      # só com o aço sairia 1 barra (FS σ1 ≈ 1,18)


def test_arrancamento_entre_1_e_125_nao_atende():
    e = json.loads(EX.read_text(encoding="utf-8"))
    roc = [dict(e["rochas"][0], tau_ar_kgf_m2=16000)]           # aderência ≈ 1,16
    a = saida({"rochas": roc})["resultados"]["VIb"]["autores"]["arrancamento"]["ba.arrancamento.chumbadores"]
    assert 1 < a["fs"] < 1.25 and a["atende"] == "NÃO ATENDE"


def test_cisalhamento_com_valores():
    b = linha()["base"]["cisalhamento"]
    fcd = 250 / 1.4; bw, d = 240, 73.4
    assert perto(b["VRd2_kgf"], 0.27 * (1 - 0.1) * fcd * bw * d)
    assert perto(b["Vc_kgf"], 0.6 * 0.7 * 0.3 * 10 * 25 ** (2 / 3) / 1.4 * bw * d)
    assert perto(b["Vsw_kgf"], 2 * math.pi / 4 / 15 * 0.9 * d * 5000 / 1.15)
    e = json.loads(EX.read_text(encoding="utf-8"))
    vd = max(math.hypot(c["HT"], c["HL"]) for c in e["cargas_compressao"] + e["cargas_tracao"]) * 1.1
    assert perto(b["Vd_kgf"], vd)
    f = linha()["fuste"]["hipoteses"][3]                         # A4 11II, H da própria hipótese
    assert perto(f["Vd_kgf"], math.hypot(12193, 10093) * 1.1) and perto(f["VRd2_kgf"], 0.27 * 0.9 * fcd * 80 * 75)


@pytest.mark.parametrize("phi", [0, 75])
def test_phi_fora_da_faixa_da_erro(phi):
    e = json.loads(EX.read_text(encoding="utf-8"))
    r = saida({"rochas": [dict(e["rochas"][0], phi_graus=phi)]})
    assert "Φ" in r["erros"]["VIb"]


def test_geometria_por_rocha():
    # a tela manda "geometrias" por rocha: cada rocha usa a sua; sem entrada própria, vale a geometria comum
    e = json.loads(EX.read_text(encoding="utf-8"))
    r2 = dict(e["rochas"][0], nome="R2")
    g2 = dict(e["geometria"], Lb_m=3.0)
    x = saida({"rochas": [e["rochas"][0], r2], "geometrias": {"R2": g2}})
    base = linha()
    assert x["resultados"]["VIb"]["FS_arrancamento"] == base["FS_arrancamento"]
    assert x["resultados"]["R2"]["geometria"]["Lb_m"] == 3.0
    assert x["resultados"]["R2"]["FS_arrancamento"] < base["FS_arrancamento"]
