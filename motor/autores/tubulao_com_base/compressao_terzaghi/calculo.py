# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao_com_base/compressao_terzaghi/validar.py
# Tubulão com base · compressão · Terzaghi
import math


def calc_tcb_compressao_terzaghi(pacote):
    if not pacote["cargas_compressao"]:   # fundação de estai: só tração (E2, 23/12)
        return {"fs": None, "atende": "NA", "hipotese": "", "hipoteses": [], "detalhe": {}, "passos": [],
                "campos": {"compressao": "NA"}, "nao_aplica": "sem hipótese de compressão (fundação de estai: só tração)"}
    # Inputs!B106:F107. A área resistente é a área da BASE.
    solo, g, materiais = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"])
    fatores, cargas_compressao = pacote["fatores"], obj(pacote["cargas_compressao"])
    trecho_atrito = g.comprimento_enterrado_m-1.5*g.diametro_base_m
    if trecho_atrito < 0:
        raise ValueError("L < 1,5 Db: fórmula de atrito da referência fora do domínio adotado.")
    atrito = solo.aderencia_kgf_cm2*10000*math.pi*g.diametro_m*trecho_atrito
    pp = pacote["pesos"]["peso_proprio_max_kgf"]
    sig = arred_excel((materiais.coef_geotecnico*max(c.vertical_kgf for c in cargas_compressao)+pp-atrito)/g.area_base_m2/10000,2)
    criterio = pacote["opcoes"]["profundidade_tensao_admissivel"]
    if criterio not in {"total", "fuste"}: raise ValueError("Profundidade deve ser total ou fuste.")
    profundidade = g.comprimento_enterrado_m if criterio == "total" else g.comprimento_fuste_m
    adm = arred_excel((solo.coesao_kgf_m2*fatores['Nc']*fatores['Sc']
        +solo.gamma_kgf_m3*profundidade*fatores['Nq']*fatores['Sq']
        +.5*solo.gamma_kgf_m3*g.diametro_base_m*fatores['Ngamma']*fatores['Sgamma'])/3/10000,2)
    detalhe = dict(C_max_kgf=max(c.vertical_kgf for c in cargas_compressao), gamma_f=materiais.coef_geotecnico, PfM_kgf=pp, Ql_kgf=atrito,
                   aderencia_kgf_cm2=solo.aderencia_kgf_cm2, trecho_atrito_m=trecho_atrito, area_base_m2=g.area_base_m2, D_m=g.diametro_m, Db_m=g.diametro_base_m,
                   L_m=g.comprimento_enterrado_m, profundidade_m=profundidade, criterio=criterio, c_kgf_m2=solo.coesao_kgf_m2, gamma_kgf_m3=solo.gamma_kgf_m3,
                   Nc=fatores['Nc'], Nq=fatores['Nq'], Ngamma=fatores['Ngamma'], Sc=fatores['Sc'], Sq=fatores['Sq'], Sgamma=fatores['Sgamma'],
                   sigma_sol_kgf_cm2=sig, sigma_adm_kgf_cm2=adm)
    campos = dict(detalhe_compressao=detalhe, sigma_solicitante_kgf_cm2=sig, sigma_admissivel_kgf_cm2=adm,
                  profundidade_admissivel_m=profundidade, comprimento_atrito_m=trecho_atrito,
                  compressao="ATENDE" if adm >= sig else "REVER")
    atende = "ATENDE" if campos["compressao"] == "ATENDE" else "NÃO ATENDE"
    fs = adm / sig if sig > 0 else None
    return {"fs": fs, "atende": atende, "hipotese": "Terzaghi", "hipoteses": [{"nome": "Terzaghi", "fs": fs, "atende": atende}],
            "detalhe": detalhe, "passos": ["σsol = (γf·C + PfM − Ql) / A_base ≤ σadm", "Ql = aderência · π·D · (L − 1,5·Db)",
                                            "σadm = [c·Nc·Sc + γ·H·Nq·Sq + ½·γ·Db·Nγ·Sγ] / 3 (H = L total ou só o fuste)", "FS = σadm / σsol"],
            "campos": campos}


registrar({"id": "tcb.compressao.terzaghi", "esforco": "compressao", "tipos": ["tubulao_com_base"], "nome": "Terzaghi",
           "fonte": "Planilha de referência do tubulão", "situacao": "validado (planilha)", "padrao": True,
           "relatorio": True, "ordem": 10, "precisa": []}, calc_tcb_compressao_terzaghi)
