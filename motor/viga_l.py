# =====================================================================
# VIGA L (ancoragem de estai) — motor de cálculo
# Referência: 2.0/referencia/VIGA L.xlsm, abas M2EL (0Aa) / M2EL / M2EL (0Ab) (decisão V1, 18/12/2026).
# A interface chama rodar(entrada_json). Geotecnia em autores (motor/autores/viga_l/): arrancamento (Grenoble) e
# empuxo lateral (Rankine; tensão admissível como alternativa). A estrutura (placa, chapa, abas, fretagem) fica aqui.
# Método novo, validar.
# =====================================================================
import json
import math

PARTES = ['autores/_base.py', 'autores/_maestro.py', 'autores/viga_l/arrancamento_grenoble/calculo.py',
          'autores/viga_l/lateral_rankine/calculo.py', 'autores/viga_l/lateral_tensao_admissivel/calculo.py']
if 'PARTES_CARREGADAS' not in globals():
    import os as _os
    for _p in PARTES:
        exec(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), _p), encoding='utf-8').read(), globals())

ESFORCOS_VIGA_L = ("arrancamento", "lateral")
FS_MIN_PADRAO = {"arrancamento": 1.35, "lateral": 1.2, "embutimento": 1.0, "contato": 1.0, "placa": 1.0}


def _st(ok):
    return "ATENDE" if ok else "NÃO ATENDE"


def _sim(v):
    """Submerso: True/False ou texto "Sim"/"Não" (como a planilha)."""
    if isinstance(v, str):
        return v.strip().lower().startswith("s")
    return bool(v)


def geometria_vl(viga, so, mat):
    """Volumes, pesos, D e Dc da viga L com o solo-cimento (planilha H17:M28)."""
    a, b, l, c, dm = (float(viga[k]) for k in ("a", "b", "l", "c", "d"))
    H, sc = float(so["H_m"]), float(so.get("solo_cimento_m") or 0.0)
    A, B, L = a + sc, b + sc, l + 2 * sc
    Vc = (c * a + (b - c) * c) * l + ((a - c) * (b - c) / 2) * dm
    Vsc = 0.0 if sc == 0 else A * B * L - Vc
    Vs = H * L * B - (Vsc + Vc)
    sub = _sim(so.get("submerso"))
    Pf = Vc * (float(mat["gamma_concreto"]) - (1000 if sub else 0))
    Psc = Vsc * float(mat["gamma_solo_cimento"])
    PS = Vs * float(so["gamma_kgf_m3"])
    D = H - c if sc == 0 else H - A / 2
    pb = 2 * (B + L)
    cat = int(so["categoria"])
    Dc = 5 * pb / (8 if cat == 1 else 2 * math.pi)
    cond = "D > Dc" if D > Dc else ("D = Dc" if D == Dc else "D < Dc")
    return {"a_m": a, "b_m": b, "l_m": l, "c_m": c, "d_m": dm, "H_m": H, "solo_cimento_m": sc, "A_m": A, "B_m": B, "L_m": L,
            "Vconc_m3": Vc, "Vsc_m3": Vsc, "Vsolo_m3": Vs, "Pf_kgf": Pf, "Psc_kgf": Psc, "PS_kgf": PS,
            "D_m": D, "Dc_m": Dc, "condicao": cond, "perimetro_m": pb, "area_m2": B * L}


X34 = 0.628   # limite do domínio 3 (x/d) usado pela planilha (CA-50); acima dele a planilha passa à armadura dupla


def _flexao(nome, M, bw, d, fcd, fyd):
    """Armadura simples como a planilha; marca domínio 4 (x > 0,628·d) e seção insuficiente sem interromper o cálculo."""
    k = M / (0.425 * bw * d ** 2 * fcd / 100)
    if k > 1:
        return {"nome": nome, "M_kgfm": M, "d_cm": d, "x_cm": None, "As_cm2": None, "atende": "NÃO ATENDE",
                "aviso": f"{nome}: seção insuficiente à flexão (M = {M:.1f} kgf·m)"}
    x = 1.25 * d * (1 - math.sqrt(1 - k))
    r = {"nome": nome, "M_kgfm": M, "d_cm": d, "x_cm": x, "x_d": x / d, "As_cm2": M / ((d - 0.4 * x) * (fyd / 100)), "atende": "ATENDE"}
    if x / d > X34:
        r.update(atende="NÃO ATENDE", aviso=f"{nome}: domínio 4 (x/d = {x / d:.3f} > {X34}), a planilha passa à armadura dupla")
    return r


def estrutura_vl(viga, mat, placa, bitolas, cargas, ce, fs_min):
    """Verificações estruturais comuns aos solos (planilha linhas 113–293). W da placa por cm de largura (V7)."""
    V, HTT, HLT = cargas
    Tr = math.sqrt(V ** 2 + HTT ** 2 + HLT ** 2); HRT = math.hypot(HTT, HLT)
    fck, fyk, gc, gs = float(mat["fck_kgf_cm2"]), float(mat["fyk_kgf_cm2"]), float(mat["gamma_c"]), float(mat["gamma_s"])
    cob = float(mat["cobrimento_cm"])
    Lp, e, hadot = float(placa["L"]), float(placa["e"]), float(placa["h_adotada"])
    Trd = Tr * ce
    trd2 = (1 - (fck / 10) / 250) * (fck / gc) * 0.27
    hnec = Trd / (trd2 * 4 * Lp)
    sig = Trd / Lp ** 2; fcd = fck / gc
    Mp = sig * (Lp / 2) * (Lp / 4)                      # por cm de largura
    W = e ** 2 / 6                                     # por cm de largura (V7)
    sres = fyk / gs * 0.9
    a, b, l, cc, dm = (float(viga[k]) for k in ("a", "b", "l", "c", "d"))
    fcdr = arred_excel(fck / gc); fyd = fyk / gs; h = cc * 100
    N1, N1v, N3, N4 = (float(bitolas[k]) for k in ("N1", "N1v", "N3", "N4"))
    p3 = ce * V / (l * b); M3 = p3 * (b - cc) ** 2 / 2
    f3 = _flexao("flexão transversal da aba horizontal", M3, l * 100, h - cob - 0.5 * N3 / 10, fcdr, fyd)
    p4 = ce * HRT / (l * a); M4 = p4 * (a - cc) ** 2 / 2
    f4 = _flexao("flexão transversal da aba vertical", M4, l * 100, h - (cob + 0.5 * N1 / 10), fcdr, fyd)
    p2 = ce * HRT / (l * a); M2 = b * ((l / 2 - dm / 2) ** 2 / 2) * p2
    f2 = _flexao("flexão longitudinal da aba vertical", M2, a * 100, h - (cob + 0.5 * N1v / 10 + N4 / 10), fcdr, fyd)
    Fr = 0.3 * Trd * (1 - Lp / (dm * 100))
    o = {"Tr_kgf": Tr, "HRT_kgf": HRT, "Tr_d_kgf": Trd, "tau_rd2_kgf_cm2": trd2, "h_nec_cm": hnec, "h_adotada_cm": hadot,
         "FS_embutimento": hadot / hnec, "sigma_contato_kgf_cm2": sig, "fcd_kgf_cm2": fcd, "FS_contato": fcd / sig,
         "M_placa_kgfcm_por_cm": Mp, "W_placa_cm3_por_cm": W, "sigma_placa_kgf_cm2": Mp / W, "sigma_resist_kgf_cm2": sres,
         "FS_placa": sres / (Mp / W), "FS_placa_planilha_W_inteiro": sres / (Mp / (Lp * e ** 2 / 6)),
         "M_long_aba_vertical_kgfm": M2, "As_long_aba_vertical_cm2": f2["As_cm2"],
         "M_transv_aba_horizontal_kgfm": M3, "As_transv_aba_horizontal_cm2": f3["As_cm2"],
         "M_transv_aba_vertical_kgfm": M4, "As_transv_aba_vertical_cm2": f4["As_cm2"], "flexoes": [f2, f3, f4],
         "As_min_long_cm2": b * 100 * h * 0.0015, "As_t_min_planilha": 0.6 * ((fck / 10) ** (2 / 3)) * 10 / (fyk / 10),
         "Fr_kgf": Fr, "As_fretagem_cm2": Fr / fyd}
    o["embutimento"] = _st(o["FS_embutimento"] >= fs_min["embutimento"])
    o["contato"] = _st(o["FS_contato"] >= fs_min["contato"])
    o["placa"] = _st(o["FS_placa"] >= fs_min["placa"])
    o["flexao"] = _st(all(f["atende"] == "ATENDE" for f in (f2, f3, f4)))
    o["avisos"] = [f["aviso"] for f in (f2, f3, f4) if f.get("aviso")]
    return o


def flexao_aba_horizontal_vl(viga, mat, bitolas, V, ce, so, H):
    """Flexão longitudinal da aba horizontal: depende do solo (alívio do peso de concreto e solo sobre a aba)."""
    a, b, l, cc, dm = (float(viga[k]) for k in ("a", "b", "l", "c", "d"))
    fck, fyk, gc, gs = float(mat["fck_kgf_cm2"]), float(mat["fyk_kgf_cm2"]), float(mat["gamma_c"]), float(mat["gamma_s"])
    p1 = ce * V / (l * a) - 0.9 * (float(mat["gamma_concreto"]) * cc + float(so["gamma_kgf_m3"]) * (H - cc))
    M1 = a * ((l / 2 - dm / 2) ** 2 / 2) * p1
    d1 = cc * 100 - (float(mat["cobrimento_cm"]) + 0.5 * float(bitolas["N1"]) / 10 + float(bitolas["N3"]) / 10)
    return dict(_flexao("flexão longitudinal da aba horizontal", M1, b * 100, d1, arred_excel(fck / gc), fyk / gs), p_kgf_m2=p1)


def montar_pacote_vl(so, geo, cargas, coef_geo, fs_min):
    V, HTT, HLT = cargas
    return {"tipo_fundacao": "viga_l", "solo": dict(so), "geometria": dict(geo), "coef_geo": coef_geo, "fs_min": dict(fs_min),
            "cargas": {"V_kgf": V, "HTT_kgf": HTT, "HLT_kgf": HLT, "HRT_kgf": math.hypot(HTT, HLT),
                       "Tr_kgf": math.sqrt(V ** 2 + HTT ** 2 + HLT ** 2)}}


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
    cg_, ce = float(e["coef_geo"]), float(e["coef_estr"])
    ck = e["cargas_kgf"]; cargas = (float(ck["V"]), float(ck["HTT"]), float(ck["HLT"]))
    fs_min = dict(FS_MIN_PADRAO, **(e.get("fs_min") or {}))
    viga, mat, placa, bit = e["viga"], e["materiais"], e["placa_cm"], e["bitolas_mm"]
    resultados, erros = {}, {}
    try:
        est = estrutura_vl(viga, mat, placa, bit, cargas, ce, fs_min)
    except Exception as ex:
        est = None
        erro_est = f"{type(ex).__name__}: {ex}"
    for so in e["solos"]:
        nome = str(so["nome"])
        try:
            geo = geometria_vl(viga, so, mat)
            pac = montar_pacote_vl(so, geo, cargas, cg_, fs_min)
            aut = {esf: rodar_autores("viga_l", esf, pac) for esf in ESFORCOS_VIGA_L}
            res = dict(viga_l=True, solo=nome, **geo)
            for esf in ESFORCOS_VIGA_L:
                p = padrao(aut[esf])
                res.update(p.get("campos") or {})
                res[esf] = p["atende"]
                res["autor_" + esf] = p["autor"]["id"]
            # a estrutura nunca apaga a geotecnia: um erro nela vai para erro_estrutura e o solo NÃO ATENDE
            if est is None:
                res["estrutura"] = "NÃO ATENDE"; res["erro_estrutura"] = erro_est
            else:
                try:
                    fh = flexao_aba_horizontal_vl(viga, mat, bit, cargas[0], ce, so, geo["H_m"])
                    res["As_long_aba_horizontal_cm2"] = fh["As_cm2"]; res["M_long_aba_horizontal_kgfm"] = fh["M_kgfm"]
                    res["avisos_estrutura"] = est["avisos"] + ([fh["aviso"]] if fh.get("aviso") else [])
                    res["estrutura"] = _st(all(est[k] == "ATENDE" for k in ("embutimento", "contato", "placa", "flexao"))
                                           and fh["atende"] == "ATENDE")
                except Exception as ex:
                    res["estrutura"] = "NÃO ATENDE"; res["erro_estrutura"] = f"{type(ex).__name__}: {ex}"
            res["situacao"] = _st(all(res[k] == "ATENDE" for k in ESFORCOS_VIGA_L + ("estrutura",)))
            res["autores"] = _guardar_autores(aut)
            resultados[nome] = res
        except Exception as ex:
            erros[nome] = f"{type(ex).__name__}: {ex}"
    return json.dumps(_limpa({"solos": [str(s["nome"]) for s in e["solos"]], "estrutura": est, "fs_min": fs_min,
                              "resultados": resultados, "erros": erros}))


if __name__ == "__main__":
    import sys
    print(rodar(open(sys.argv[1], encoding="utf-8").read()))
