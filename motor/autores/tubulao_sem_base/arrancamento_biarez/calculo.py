# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao_sem_base/arrancamento_biarez/validar.py
# Tubulão sem base · arrancamento · Biarez (Grenoble)
import math


def calc_tsb_arrancamento_biarez(pacote):
    solo, geometria, materiais = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"])
    cargas_tracao = obj(pacote["cargas_tracao"])
    q0_kgf_m2 = pacote.get("opcoes", {}).get("q0_kgf_m2", 0.0)
    phi = solo.phi_graus
    d_sobre_r = arred_excel(geometria.comprimento_enterrado_m / (geometria.diametro_m / 2), 3)
    alfa = -phi / 8
    m = arred_excel(-180 / 4 + phi / 2 + alfa, 4)
    seno_aux = math.sin(math.radians(phi)) * math.sin(math.radians(m))
    cos_arcsin = math.cos(math.asin(seno_aux))
    f_sobre_h = arred_excel(
        math.tan(math.radians(45 + phi / 2))
        * ((cos_arcsin - math.sin(math.radians(phi)) * math.cos(math.radians(m)))
           / (cos_arcsin + math.sin(math.radians(phi)) * math.cos(math.radians(m)))),
        4,
    )
    mc = arred_excel(
        (-math.tan(math.radians(alfa)) / math.tan(math.radians(phi))
         + f_sobre_h * math.cos(math.radians(phi)) * (1 + math.tan(math.radians(alfa)) / math.tan(math.radians(phi))))
        * (1 - math.tan(math.radians(alfa)) / 2 * d_sobre_r),
        4,
    )
    mq = arred_excel(mc * math.tan(math.radians(phi)) + (1 - math.tan(math.radians(alfa)) / 2 * d_sobre_r) * math.tan(math.radians(alfa)), 4)
    m_phi_gamma = arred_excel(
        math.sin(math.radians(phi)) * math.cos(math.radians(phi + 2 * alfa))
        / (2 * math.cos(math.radians(alfa)) ** 2)
        * (1 - math.tan(math.radians(alfa)) / 3 * d_sobre_r),
        4,
    )
    td = arred_excel(materiais.coef_geotecnico * max(c.vertical_kgf for c in cargas_tracao), 1)
    peso_especifico_efetivo = materiais.peso_especifico_concreto_kgf_m3 - (1000 if solo.submerso else 0)
    pp_min = peso_especifico_efetivo * geometria.area_m2 * geometria.altura_min_m
    qrt = arred_excel(
        math.pi * geometria.diametro_m * geometria.comprimento_enterrado_m
        * (solo.coesao_kgf_m2 * mc + solo.gamma_kgf_m3 * geometria.comprimento_enterrado_m * m_phi_gamma + q0_kgf_m2 * mq)
        + pp_min,
        2,
    )
    fs = arred_excel(qrt / td, 2)
    detalhe = {"phi_graus": phi, "D_m": geometria.diametro_m, "L_m": geometria.comprimento_enterrado_m, "c_kgf_m2": solo.coesao_kgf_m2, "gamma_kgf_m3": solo.gamma_kgf_m3,
               "q0_kgf_m2": q0_kgf_m2, "D_sobre_R": d_sobre_r, "alfa_graus": alfa, "m_graus": m, "f_sobre_h": f_sobre_h, "Mc": mc, "Mq": mq, "Mphi_gamma": m_phi_gamma,
               "T_max_kgf": max(c.vertical_kgf for c in cargas_tracao), "gamma_f": materiais.coef_geotecnico, "Td_kgf": td,
               "gamma_concreto_efetivo_kgf_m3": peso_especifico_efetivo, "area_m2": geometria.area_m2, "altura_min_m": geometria.altura_min_m, "Pp_min_kgf": pp_min, "Qrt_kgf": qrt}
    campos = {"tracao_solicitante_kgf": td, "resistencia_arrancamento_kgf": qrt, "fs_arrancamento": fs, "arrancamento": "ATENDE" if qrt >= td else "REVER",
            "detalhe_arrancamento": detalhe}
    atende = "ATENDE" if campos["arrancamento"] == "ATENDE" else "NÃO ATENDE"
    fs = campos["fs_arrancamento"]
    return {"fs": fs, "atende": atende, "hipotese": "Biarez (Grenoble)", "hipoteses": [{"nome": "Biarez (Grenoble)", "fs": fs, "atende": atende}],
            "detalhe": detalhe, "passos": ["Qrt = π·D·L·(c·Mc + γ·L·Mφγ + q0·Mq) + Pp,mín", "FS = Qrt / (γf·T)"], "campos": campos}

registrar({"id": "tsb.arrancamento.biarez", "esforco": "arrancamento", "tipos": ["tubulao_sem_base"], "nome": "Biarez (Grenoble)",
           "fonte": "Biarez e Barraud; planilha de referência do tubulão", "situacao": "validado (planilha)", "padrao": True,
           "relatorio": True, "ordem": 10, "precisa": []}, calc_tsb_arrancamento_biarez)
