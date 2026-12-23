# =====================================================================
# BLOCO ANCORADO EM ROCHA — motor de cálculo
# Referência: 2.0/referencia/BLOCO ANCORADO.xlsx, aba M5AH-VIb (0A); livro Fundações de Torres de LT (2004), 7.3.7.
# A interface chama rodar(entrada_json). Geotecnia em autores (motor/autores/bloco_ancorado/): compressão na rocha,
# arrancamento pelos chumbadores (aderência, cone individual e do grupo) e deslizamento. Aqui: pesos, reação por furo,
# aço e ancoragem do chumbador, base do bloco e cisalhamento do fuste. A armadura longitudinal do fuste (N1, envoltória
# resistente, decisão R5) ainda não entrou. Método novo, validar.
#
# Decisões da usuária (17 e 18/12/2026), ver docs/analises/2026-12-17-autores-novos/09-pendencias.md §5:
#   R1 tensão combinada com o Nt do chumbador mais carregado e o H da própria hipótese de tração;
#   R3 cisalhamento do bloco com d = La − cob − φ; R4 sem as 11 barras fixas; R5 sem o ω × 1,15;
#   R6 peso de terra com o γ da rocha; R7 parâmetros da tabela de rochas; R8 cone do grupo pela geometria;
#   R9 reação por furo com o peso de terra e (quando informada a inclinação do fuste) a excentricidade, como o livro;
#   R10 sem a coluna 7,8; R11 deslizamento; R12 sem o fendilhamento do mastro; R13 aço do chumbador fyk/1,75 × 0,9;
#   17/12: FS mínimos da aba PARÂMETROS; erros corrigidos (1,1 duplo na base, W0 com La²).
# =====================================================================
import json
import math

PARTES = ['autores/_base.py', 'autores/_maestro.py', 'autores/bloco_ancorado/compressao_rocha/calculo.py',
          'autores/bloco_ancorado/arrancamento_chumbadores/calculo.py', 'autores/bloco_ancorado/deslizamento_atrito/calculo.py']
if 'PARTES_CARREGADAS' not in globals():
    import os as _os
    for _p in PARTES:
        exec(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), _p), encoding='utf-8').read(), globals())

ESFORCOS_BLOCO = ("compressao", "arrancamento", "deslizamento")
FS_MIN_PADRAO = {"compressao": 1.0, "arrancamento": 1.25, "deslizamento": 1.0, "aco_chumbador": 1.0,
                 "tensao_combinada": 1.25, "ancoragem": 1.0, "cisalhamento": 1.0}
N_FUROS_VALIDOS = (4, 8, 12, 16, 20)


def _st(ok):
    return "ATENDE" if ok else "NÃO ATENDE"


def posicoes_furos(n, L1_m):
    """Furos no perímetro de um quadrado de lado L1, igualmente espaçados (padrões da planilha C46:D65), em cm."""
    if n not in N_FUROS_VALIDOS:
        raise ValueError(f"número de furos {n}: use 4, 8, 12, 16 ou 20")
    x0 = L1_m / 2 * 100
    m = n // 4
    lado = [-x0 + 2 * x0 * k / m for k in range(m)]
    pts = [(t, x0) for t in lado] + [(x0, -t) for t in lado] + [(-t, -x0) for t in lado] + [(-x0, t) for t in lado]
    return pts


def geometria_ba(g, rocha, mat):
    A, a, La = float(g["A_m"]), float(g["a_m"]), float(g["La_m"])
    Gmin, Gmax, Lfmin, Lfmax = (float(g[k]) for k in ("Gmin_m", "Gmax_m", "Lfmin_m", "Lfmax_m"))
    gc, gr = float(mat["gamma_concreto"]), float(rocha["gamma_t_kgf_m3"])
    L1 = float(g["L1_m"]) if g.get("L1_m") is not None else A - 0.30
    if not 0 < L1 <= A:
        raise ValueError(f"L1 = {L1:g} m: o quadrado dos furos precisa caber na base (0 < L1 ≤ A)")
    n = int(g["n_furos"])
    pts = posicoes_furos(n, L1)
    hmin, hmax = Gmin + Lfmin, Gmax + Lfmax             # fuste
    out = {"A_m": A, "a_m": a, "La_m": La, "Lb_m": float(g["Lb_m"]), "D_furo_m": float(g["D_furo_m"]),
           "phi_chumbador_m": float(g["phi_chumbador_m"]), "n_furos": n, "L1_m": L1, "x0_cm": L1 / 2 * 100,
           "soma_x_lado_cm": sum(x for x, _ in pts if x > 1e-9), "posicoes_cm": pts,
           "Sx2_m2": sum(p[0] ** 2 for p in pts) * 1e-4, "Sy2_m2": sum(p[1] ** 2 for p in pts) * 1e-4,
           "h_fuste_min_m": hmin, "h_fuste_max_m": hmax, "Hmax_m": hmax + La, "Hmin_m": hmin + La,
           "PP_kgf": (a ** 2 * hmin + A ** 2 * La) * gc,                    # peso mínimo (tração), L28
           "PfM_kgf": (a ** 2 * hmax + A ** 2 * La) * gc,                   # peso máximo (compressão), L29
           "PS_max_kgf": (A ** 2 - a ** 2) * Lfmax * gr,                    # terra sobre o bloco, γ da rocha (R6), L30
           "PS_min_kgf": (A ** 2 - a ** 2) * Lfmin * gr,                    # idem com o fuste mínimo (tração, R9)
           "PF_min_kgf": a ** 2 * hmin * gc, "PF_max_kgf": a ** 2 * hmax * gc, "gamma_concreto": gc}
    tl, tt = g.get("tan_alfa_long"), g.get("tan_alfa_trans")
    out["excentricidade"] = bool(g.get("excentricidade_fuste", True)) and (tl is not None or tt is not None)
    out["tan_alfa_long"] = float(tl) if tl is not None else 0.0
    out["tan_alfa_trans"] = float(tt) if tt is not None else 0.0
    out["avisos"] = []
    if not out["excentricidade"]:
        out["avisos"].append("sem a inclinação do fuste (tan_alfa_long/tan_alfa_trans): momentos sem a excentricidade do livro")
    elif tl is None or tt is None:
        out["avisos"].append("só uma inclinação do fuste informada: a outra direção sem excentricidade")
    return out


def momentos_ba(geo, N_d, HT_d, HL_d, tracao):
    """Momentos na base (kgf·m), na direção transversal (multiplica x) e longitudinal (multiplica y).
    Sem inclinação informada: M = H·γf·Hmax (planilha). Com inclinação (livro 7.36/7.37, R9):
      compressão: M = H·γf·Hmax − N·e1 − PF·e2   (o fuste inclinado alivia)
      tração:     M = H·γf·Hmax − T·e1 + PF·e2   (o peso do fuste inclinado soma, como o Md do fuste na planilha)
    com e1 = h·tgα (topo do fuste em relação ao centro da base), PF = a²·h·γc e e2 = e1/2. Como o alívio pode passar do
    momento de H (o momento troca de sinal), calcula as duas pontas coerentes (fuste mínimo e máximo) e fica com o maior
    |M| (|M| é convexo em h, então o pior está numa das pontas)."""
    Hm = geo["Hmax_m"]
    MT, ML = HT_d * Hm, HL_d * Hm
    det = {}
    if geo["excentricidade"]:
        gc = geo["gamma_concreto"]
        for nome, tg, M0 in (("T", geo["tan_alfa_trans"], MT), ("L", geo["tan_alfa_long"], ML)):
            pontas = []
            for h in (geo["h_fuste_min_m"], geo["h_fuste_max_m"]):
                e1 = h * tg; PFe2 = geo["a_m"] ** 2 * h * gc * e1 / 2
                M = M0 - N_d * e1 + (PFe2 if tracao else -PFe2)
                pontas.append((abs(M), h, e1, PFe2))
            M, h, e1, PFe2 = max(pontas)
            det["h_fuste_" + nome + "_m"] = h; det["e1_" + nome + "_m"] = e1; det["PF_e2_" + nome + "_kgfm"] = PFe2
            if nome == "T":
                MT = M
            else:
                ML = M
    return MT, ML, det


def reacoes_ba(geo, P, MT, ML):
    R = [P / geo["n_furos"] + MT * x * 0.01 / geo["Sx2_m2"] + ML * y * 0.01 / geo["Sy2_m2"] for x, y in geo["posicoes_cm"]]
    return R


def cargas_ba(geo, e, cg):
    comp, trac = [], []
    for h in e.get("cargas_compressao") or []:
        C, HT, HL = float(h["C"]), float(h["HT"]), float(h["HL"])
        MT, ML, det = momentos_ba(geo, C * cg, HT * cg, HL * cg, tracao=False)
        N = C * cg + geo["PfM_kgf"] + geo["PS_max_kgf"]
        comp.append(dict({"hipotese": str(h["hipotese"]), "C_kgf": C, "HT_kgf": HT, "HL_kgf": HL, "HR_kgf": math.hypot(HT, HL),
                          "N_kgf": N, "M_T_kgfm": MT, "M_L_kgfm": ML}, **det))
    for h in e.get("cargas_tracao") or []:
        T, HT, HL = float(h["T"]), float(h["HT"]), float(h["HL"])
        MT, ML, det = momentos_ba(geo, T * cg, HT * cg, HL * cg, tracao=True)
        P = T * cg - geo["PP_kgf"] - geo["PS_min_kgf"]          # peso de terra resiste (R9)
        R = reacoes_ba(geo, P, MT, ML)
        trac.append(dict({"hipotese": str(h["hipotese"]), "T_kgf": T, "HT_kgf": HT, "HL_kgf": HL, "HR_kgf": math.hypot(HT, HL),
                          "P_kgf": P, "M_T_kgfm": MT, "M_L_kgfm": ML, "reacoes_kgf": R, "Nt_kgf": max(0.0, max(R))}, **det))
    return comp, trac


def _fbd(fck, gc):
    return 2.25 * 1 * 1 * (0.3 * (fck / 10) ** (2 / 3) * 10 * 0.7 / gc)


def chumbador_ba(geo, mat, trac, cg, fs_min):
    """Aço do chumbador (R13: fyd = fyk/1,75 × 0,9, carga × 1,1), tensão combinada (R1) e ancoragem no bloco e na nata."""
    fyk, gs, gc = float(mat["fyk_kgf_cm2"]), float(mat["gamma_s"]), float(mat["gamma_c"])
    fyd_ch = fyk / float(mat.get("fs_chumbador", 1.75)) * float(mat.get("fator_chumbador", 0.9))
    phi_cm = geo["phi_chumbador_m"] * 100
    a1 = math.pi * phi_cm ** 2 / 4
    Nmax = max([h["Nt_kgf"] for h in trac] + [0.0])
    def _hips(nb):
        As = nb * a1
        hips = []
        for h in trac:
            Nt = h["Nt_kgf"]
            s = Nt / As
            t = h["HR_kgf"] * cg / (geo["n_furos"] * As)
            s1 = (s + math.sqrt(s ** 2 + 4 * t ** 2)) / 2
            fs_aco = As / (Nt / fyd_ch) if Nt > 0 else math.inf
            fs_comb = fyd_ch / s1 if s1 > 0 else math.inf
            hips.append({"nome": h["hipotese"], "Nt_kgf": Nt, "As_calc_cm2": Nt / fyd_ch, "FS_aco": fs_aco,
                         "sigma_kgf_cm2": s, "tau_kgf_cm2": t, "sigma1_kgf_cm2": s1, "FS_tensao_combinada": fs_comb})
        return As, hips

    if geo.get("barras_por_furo"):
        nb = int(geo["barras_por_furo"])
    else:   # o menor número de barras que atende o aço e a tensão combinada (até 6 por furo)
        nb = max(1, math.ceil(Nmax / fyd_ch / a1 - 1e-12))
        while nb < 6 and any(x["FS_aco"] < fs_min["aco_chumbador"] or x["FS_tensao_combinada"] < fs_min["tensao_combinada"]
                             for x in _hips(nb)[1]):
            nb += 1
    As, hips = _hips(nb)
    fyd = fyk / gs
    anc = {}
    As_calc = Nmax / fyd_ch
    for nome, fck, alfa, disp in (("bloco", float(mat["fck_kgf_cm2"]), 0.7, (geo["La_m"] - float(mat["cobrimento_m"])) * 100),
                                  ("nata", float(mat["fck_nata_kgf_cm2"]), 1.0, geo["Lb_m"] * 100)):
        fbd = _fbd(fck, gc)
        lb = max(phi_cm / 4 * fyd / fbd, 25 * phi_cm)
        lnec = lb * alfa * As_calc / As
        anc[nome] = {"fbd_kgf_cm2": fbd, "lb_cm": lb, "lb_nec_cm": lnec, "lb_nec_adot_cm": math.ceil(lnec / 5 - 1e-12) * 5,
                     "disponivel_cm": disp, "FS": disp / lnec if lnec > 0 else math.inf}
    o = {"fyd_chumbador_kgf_cm2": fyd_ch, "barras_por_furo": nb, "As_furo_cm2": As, "hipoteses": hips, "ancoragens": anc}
    fa = min([x["FS_aco"] for x in hips] or [math.inf]); fc = min([x["FS_tensao_combinada"] for x in hips] or [math.inf])
    fan = min(v["FS"] for v in anc.values())
    o.update(FS_aco=fa, FS_tensao_combinada=fc, FS_ancoragem=fan,
             aco=_st(fa >= fs_min["aco_chumbador"]), tensao_combinada=_st(fc >= fs_min["tensao_combinada"]),
             ancoragem=_st(fan >= fs_min["ancoragem"]))
    return o


def _cisalhamento(Vd, bw_cm, d_cm, fck, gc, fyk, gs, estribo):
    fcd = fck / gc
    VRd2 = 0.27 * (1 - fck / 2500) * fcd * bw_cm * d_cm
    Vc = 0.6 * 0.7 * 0.3 * 10 * (fck / 10) ** (2 / 3) / gc * bw_cm * d_cm
    Vsw = 0.0
    if estribo:
        Asw = 2 * (float(estribo["phi_mm"]) / 10) ** 2 * math.pi / 4
        Vsw = Asw / float(estribo["s_cm"]) * 0.9 * d_cm * fyk / gs
    return {"Vd_kgf": Vd, "VRd2_kgf": VRd2, "Vc_kgf": Vc, "Vsw_kgf": Vsw,
            "FS_VRd2": VRd2 / Vd if Vd > 0 else math.inf, "FS_VRd3": (Vc + Vsw) / Vd if Vd > 0 else math.inf}


def base_ba(geo, mat, est, comp, trac, sigmas, cg, fs_min):
    """Base do bloco: flexão da face superior (tração), inferior (compressão) e cisalhamento (R3: d = La − cob − φ)."""
    fck, fyk, gc, gs = (float(mat[k]) for k in ("fck_kgf_cm2", "fyk_kgf_cm2", "gamma_c", "gamma_s"))
    cob = float(mat["cobrimento_m"]); A, La = geo["A_m"], geo["La_m"]
    phi_b = float(est.get("phi_bloco_mm", 16)) / 10
    fyd = fyk / gs
    d_flex = La * 100 - (cob * 100 + phi_b + phi_b / 2)                     # L22
    W0 = A * La ** 2 / 6                                                    # NBR 6118 (corrige o La³)
    Mmin = 0.8 * W0 * (1.3 * 0.3 * (fck / 10) ** (2 / 3) * 101971.62129779)
    Asmin = 0.15 / 100 * (A * 100 * La * 100)
    sup, inf = [], []
    for h in trac:
        Md = h["Nt_kgf"] * geo["soma_x_lado_cm"] / 100                       # C205: Nt × Σ braços dos furos de um lado (x > 0); Nt já com 1,1
        sup.append({"nome": h["hipotese"], "Md_kgfm": Md, "As_cm2": max(Md, Mmin) / (0.8 * d_flex / 100 * fyd)})
    for h, smax in zip(comp, sigmas):
        Fr = smax * (A * 100) ** 2 / 2
        Md = Fr * A / 4                                                     # σmáx já com 1,1 (sem o 1,1 duplo)
        inf.append({"nome": h["hipotese"], "Fr_kgf": Fr, "Md_kgfm": Md, "As_cm2": max(Md, Mmin) / (0.8 * d_flex / 100 * fyd)})
    a1 = math.pi * phi_b ** 2 / 4
    As_sup = max([x["As_cm2"] for x in sup] + [Asmin]); As_inf = max([x["As_cm2"] for x in inf] + [Asmin])
    d_cis = (La - cob) * 100 - phi_b                                        # R3
    Vd = max([h["HR_kgf"] * cg for h in comp + trac] + [0.0])               # hipótese crítica, tração ou compressão
    cis = _cisalhamento(Vd, A * 100, d_cis, fck, gc, fyk, gs, est.get("estribo_bloco"))
    o = {"d_flexao_cm": d_flex, "Md_min_kgfm": Mmin, "As_min_cm2": Asmin, "face_superior": sup, "face_inferior": inf,
         "As_sup_cm2": As_sup, "As_inf_cm2": As_inf, "n_barras_sup": math.ceil(As_sup / a1 - 1e-12),
         "n_barras_inf": math.ceil(As_inf / a1 - 1e-12), "phi_mm": phi_b * 10, "d_cisalhamento_cm": d_cis, "cisalhamento": cis}
    o["base"] = _st(min(cis["FS_VRd2"], cis["FS_VRd3"]) >= fs_min["cisalhamento"])
    return o


def fuste_cis_ba(geo, mat, est, comp, trac, cg, fs_min):
    fck, fyk, gc, gs = (float(mat[k]) for k in ("fck_kgf_cm2", "fyk_kgf_cm2", "gamma_c", "gamma_s"))
    a = geo["a_m"]; d = (a - float(mat["cobrimento_m"])) * 100
    hips = []
    for h in comp + trac:                                                    # H da própria hipótese
        c = _cisalhamento(h["HR_kgf"] * cg, a * 100, d, fck, gc, fyk, gs, est.get("estribo_fuste"))
        hips.append(dict(c, nome=h["hipotese"]))
    fs = min([min(x["FS_VRd2"], x["FS_VRd3"]) for x in hips] or [math.inf])
    return {"hipoteses": hips, "FS_min": fs, "cisalhamento_fuste": _st(fs >= fs_min["cisalhamento"])}


def montar_pacote_ba(rocha, geo, comp, trac, cg, fs_min):
    return {"tipo_fundacao": "bloco_ancorado", "rocha": dict(rocha), "geometria": dict(geo), "coef_carga": cg,
            "fs_min": dict(fs_min), "compressao": comp, "tracao": trac}


def _limpa(o):
    if isinstance(o, dict):
        return {k: _limpa(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_limpa(v) for v in o]
    if isinstance(o, float) and not math.isfinite(o):
        return None
    return o


def rodar(entrada_json):
    e = json.loads(entrada_json)
    cg = float(e.get("coef_carga", 1.1))
    fs_min = dict(FS_MIN_PADRAO, **(e.get("fs_min") or {}))
    mat, est = e["materiais"], e.get("estrutura") or {}
    resultados, erros = {}, {}
    for rocha in e["rochas"]:
        nome = str(rocha["nome"])
        try:
            # geometria comum, com o que a rocha tiver de próprio em "geometrias" (a tela manda uma por rocha, como os solos da sapata)
            g_r = dict(e.get("geometria") or {}, **((e.get("geometrias") or {}).get(nome) or {}))
            geo = geometria_ba(g_r, rocha, mat)
            if g_r.get("barras_por_furo"):
                geo["barras_por_furo"] = int(g_r["barras_por_furo"])
            comp, trac = cargas_ba(geo, e, cg)
            pac = montar_pacote_ba(rocha, geo, comp, trac, cg, fs_min)
            aut = {esf: rodar_autores("bloco_ancorado", esf, pac) for esf in ESFORCOS_BLOCO}
            res = {"bloco_ancorado": True, "rocha": nome, "geometria": {k: v for k, v in geo.items() if k != "posicoes_cm"},
                   "compressao_hipoteses": comp, "tracao_hipoteses": trac}
            avisos = list(geo["avisos"])
            for esf in ESFORCOS_BLOCO:
                p = padrao(aut[esf])
                res.update(p.get("campos") or {})
                res[esf] = p["atende"]
                res["autor_" + esf] = p["autor"]["id"]
                if p["atende"] == "NA":
                    avisos.append(f"{esf}: não verificado ({p.get('nao_aplica', 'não se aplica')})")
            sig = [h["sigma_max_kgf_cm2"] for h in (padrao(aut["compressao"]).get("detalhe") or {}).get("hipoteses", [])
                   if "sigma_max_kgf_cm2" in h]
            if len(sig) != len(comp):   # o autor padrão da compressão não traz σmáx: usa a mesma fórmula
                sig = [(h["N_kgf"] / geo["A_m"] ** 2 + 6 * (h["M_T_kgfm"] + h["M_L_kgfm"]) / geo["A_m"] ** 3) / 1e4 for h in comp]
            ch = chumbador_ba(geo, mat, trac, cg, fs_min)
            bs = base_ba(geo, mat, est, comp, trac, sig, cg, fs_min)
            fu = fuste_cis_ba(geo, mat, est, comp, trac, cg, fs_min)
            res.update(chumbador=ch, base=bs, fuste=fu)
            res["estrutura"] = _st(all(x == "ATENDE" for x in (ch["aco"], ch["tensao_combinada"], ch["ancoragem"], bs["base"],
                                                              fu["cisalhamento_fuste"])))
            # NA (ex.: sem tração, sem μ) não reprova, mas fica no aviso
            res["situacao"] = _st(all(res[k] in ("ATENDE", "NA") for k in ESFORCOS_BLOCO) and res["estrutura"] == "ATENDE")
            avisos.append("armadura longitudinal do fuste (N1) ainda não verificada neste motor")
            res["avisos"] = avisos
            res["autores"] = _guardar_autores(aut)
            resultados[nome] = res
        except Exception as ex:
            erros[nome] = f"{type(ex).__name__}: {ex}"
    return json.dumps(_limpa({"rochas": [str(r["nome"]) for r in e["rochas"]], "fs_min": fs_min,
                              "resultados": resultados, "erros": erros}))


if __name__ == "__main__":
    import sys
    print(rodar(open(sys.argv[1], encoding="utf-8").read()))
