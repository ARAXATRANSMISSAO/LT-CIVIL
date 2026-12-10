# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao_sem_base/compressao_terzaghi/validar.py
# Tubulão sem base · compressão · Terzaghi
import math


def verificar_compressao(solo, geometria, materiais, fatores, cargas_compressao):
    pesos = pesos_tubulao(geometria, materiais)
    vertical_max = max(c.vertical_kgf for c in cargas_compressao)
    atrito_lateral = solo.aderencia_kgf_cm2 * 100 ** 2 * math.pi * geometria.diametro_m * geometria.comprimento_enterrado_m
    sigma_sol = arred_excel(
        ((materiais.coef_geotecnico * vertical_max + pesos["peso_proprio_max_kgf"]) - atrito_lateral)
        / geometria.area_m2 / 100 ** 2,
        2,
    )
    sigma_adm = arred_excel(
        (
            solo.coesao_kgf_m2 * fatores["Nc"] * fatores["Sc"]
            + solo.gamma_kgf_m3 * geometria.comprimento_enterrado_m * fatores["Nq"] * fatores["Sq"]
            + 0.5 * solo.gamma_kgf_m3 * geometria.diametro_m * fatores["Ngamma"] * fatores["Sgamma"]
        ) / 3 / 100 ** 2,
        2,
    )
    detalhe = {"C_max_kgf": vertical_max, "gamma_f": materiais.coef_geotecnico, "PfM_kgf": pesos["peso_proprio_max_kgf"], "Ql_kgf": atrito_lateral,
               "aderencia_kgf_cm2": solo.aderencia_kgf_cm2, "area_m2": geometria.area_m2, "D_m": geometria.diametro_m, "L_m": geometria.comprimento_enterrado_m,
               "c_kgf_m2": solo.coesao_kgf_m2, "gamma_kgf_m3": solo.gamma_kgf_m3, "Nc": fatores["Nc"], "Nq": fatores["Nq"], "Ngamma": fatores["Ngamma"],
               "Sc": fatores["Sc"], "Sq": fatores["Sq"], "Sgamma": fatores["Sgamma"], "sigma_sol_kgf_cm2": sigma_sol, "sigma_adm_kgf_cm2": sigma_adm}
    return {"sigma_solicitante_kgf_cm2": sigma_sol, "sigma_admissivel_kgf_cm2": sigma_adm, "compressao": "ATENDE" if sigma_adm >= sigma_sol else "REVER",
            "detalhe_compressao": detalhe}
