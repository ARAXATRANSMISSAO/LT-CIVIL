# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao_sem_base/compressao_terzaghi/validar.py
# Tubulão sem base · compressão · Terzaghi
import math


def calc_tsb_compressao_terzaghi(pacote):
    if not pacote["cargas_compressao"]:   # fundação de estai: só tração (E2, 23/12)
        return {"fs": None, "atende": "NA", "hipotese": "", "hipoteses": [], "detalhe": {}, "passos": [],
                "campos": {"compressao": "NA"}, "nao_aplica": "sem hipótese de compressão (fundação de estai: só tração)"}
    solo, geometria, materiais = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"])
    fatores, pesos, cargas_compressao = pacote["fatores"], pacote["pesos"], obj(pacote["cargas_compressao"])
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
    campos = {"sigma_solicitante_kgf_cm2": sigma_sol, "sigma_admissivel_kgf_cm2": sigma_adm, "compressao": "ATENDE" if sigma_adm >= sigma_sol else "REVER",
            "detalhe_compressao": detalhe}

    atende = "ATENDE" if campos["compressao"] == "ATENDE" else "NÃO ATENDE"
    fs = sigma_adm / sigma_sol if sigma_sol > 0 else None
    return {"fs": fs, "atende": atende, "hipotese": "Terzaghi", "hipoteses": [{"nome": "Terzaghi", "fs": fs, "atende": atende}],
            "detalhe": detalhe, "passos": ["σsol = (γf·C + PfM − Ql) / A ≤ σadm", "σadm = [c·Nc·Sc + γ·L·Nq·Sq + ½·γ·D·Nγ·Sγ] / 3", "FS = σadm / σsol"], "campos": campos}


registrar({"id": "tsb.compressao.terzaghi", "esforco": "compressao", "tipos": ["tubulao_sem_base"], "nome": "Terzaghi",
           "fonte": "Planilha de referência do tubulão", "situacao": "validado (planilha)", "padrao": True,
           "relatorio": True, "ordem": 10, "precisa": []}, calc_tsb_compressao_terzaghi)
