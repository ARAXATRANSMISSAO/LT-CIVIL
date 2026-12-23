# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao/compressao_alonso/validar.py
# Tubulão sem base e com base · compressão · Alonso (tensão admissível pelo SPT)
#
# Livro: U. R. Alonso, Exercícios de Fundações, 2ª ed., cap. 4, "3º Método" dos tubulões (PDF p.112-113, liv. p.101-102):
#   σs ≅ SPT(médio)/30 (MPa), para SPT ≤ 20.
# Tensão admissível (decisão da usuária em 18/12/2026, A2): σadm = NSPT inferior / 5 kgf/cm², a fórmula da planilha de
# tipificação. A coluna σadm editável na tabela de solos foi retirada (pedido da usuária, 18/12). N sem limite (A4). σsol = a mesma do Terzaghi do tipo (A3 em aberto).
# O valor do livro para tubulões (N/30 MPa) fica no detalhe, para comparação.
import math

ALONSO_MPA_KGF_CM2 = 10.197162129779283


def alonso_n_spt(solo):
    """NSPT do solo típico (o inferior da faixa, como a planilha) ou None se não preenchido."""
    n = solo.get("nspt_inf") if isinstance(solo, dict) else getattr(solo, "nspt_inf", None)
    if n is None or isinstance(n, bool):
        return None
    try:
        n = float(n)
    except (TypeError, ValueError):
        return None
    return n if math.isfinite(n) and n > 0 else None


def alonso_sigma_adm(solo):
    """(σadm kgf/cm², origem, NSPT) — σadm = NSPT inferior / 5; None se o solo não tem NSPT."""
    n = alonso_n_spt(solo)
    return (n / 5, "NSPT inferior / 5", n) if n is not None else None


def _alonso_nao_aplica(motivo):
    return {"fs": None, "atende": "NA", "hipotese": "Alonso", "hipoteses": [], "nao_aplica": motivo,
            "detalhe": {}, "passos": [], "campos": {}}


def _alonso_resultado(pacote, sigma_sol, detalhe_sol, passos_sol):
    x = alonso_sigma_adm(pacote["solo"])
    if x is None:
        return _alonso_nao_aplica("sem NSPT inferior no solo típico (aba Tipificação; use só o número)")
    adm, origem, n = x
    fs = adm / sigma_sol if sigma_sol > 0 else None
    atende = "ATENDE" if (fs is None or fs >= 1) else "NÃO ATENDE"
    detalhe = dict(detalhe_sol, NSPT_inf=n, N_usado=n, sigma_adm_kgf_cm2=adm, origem_sigma_adm=origem,
                   sigma_adm_livro_kgf_cm2=(n / 30 * ALONSO_MPA_KGF_CM2 if n is not None else None), sigma_sol_kgf_cm2=sigma_sol)
    campos = {"sigma_solicitante_kgf_cm2": sigma_sol, "sigma_admissivel_kgf_cm2": adm, "detalhe_compressao": detalhe}
    r = {"fs": fs, "atende": atende, "hipotese": "Alonso", "hipoteses": [{"nome": "Alonso", "fs": fs, "atende": atende}],
         "detalhe": detalhe, "campos": campos,
         "passos": passos_sol + ["σadm = NSPT inferior / 5 (kgf/cm²)",
                                 "FS = σadm / σsol"],
         "informacao": "σadm " + f"{adm:.2f}".replace(".", ",") + " kgf/cm² (" + origem + ")"}
    if sigma_sol <= 0:
        r["informacao"] += " · σsol ≤ 0 (o atrito vence a carga): sem compressão na ponta"
    return r


def calc_tsb_compressao_alonso(pacote):
    if not pacote["cargas_compressao"]:   # fundação de estai: só tração (E2, 23/12)
        return {"fs": None, "atende": "NA", "hipotese": "", "hipoteses": [], "detalhe": {}, "passos": [],
                "campos": {}, "nao_aplica": "sem hipótese de compressão (fundação de estai: só tração)"}
    solo, g, m = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"])
    pp = pacote["pesos"]["peso_proprio_max_kgf"]
    cmax = max(c["vertical_kgf"] for c in pacote["cargas_compressao"])
    atrito = solo.aderencia_kgf_cm2 * 10000 * math.pi * g.diametro_m * g.comprimento_enterrado_m
    sig = arred_excel((m.coef_geotecnico * cmax + pp - atrito) / g.area_m2 / 10000, 2)
    det = {"C_max_kgf": cmax, "gamma_f": m.coef_geotecnico, "PfM_kgf": pp, "Ql_kgf": atrito, "area_m2": g.area_m2}
    return _alonso_resultado(pacote, sig, det, ["σsol = (γf·C + PfM − Ql) / A (a mesma do Terzaghi)", "Ql = aderência · π·D·L"])


def calc_tcb_compressao_alonso(pacote):
    if not pacote["cargas_compressao"]:   # fundação de estai: só tração (E2, 23/12)
        return {"fs": None, "atende": "NA", "hipotese": "", "hipoteses": [], "detalhe": {}, "passos": [],
                "campos": {}, "nao_aplica": "sem hipótese de compressão (fundação de estai: só tração)"}
    solo, g, m = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"])
    trecho = g.comprimento_enterrado_m - 1.5 * g.diametro_base_m
    if trecho < 0:
        raise ValueError("L < 1,5 Db: fórmula de atrito da referência fora do domínio adotado.")
    pp = pacote["pesos"]["peso_proprio_max_kgf"]
    cmax = max(c["vertical_kgf"] for c in pacote["cargas_compressao"])
    atrito = solo.aderencia_kgf_cm2 * 10000 * math.pi * g.diametro_m * trecho
    sig = arred_excel((m.coef_geotecnico * cmax + pp - atrito) / g.area_base_m2 / 10000, 2)
    det = {"C_max_kgf": cmax, "gamma_f": m.coef_geotecnico, "PfM_kgf": pp, "Ql_kgf": atrito, "trecho_atrito_m": trecho,
           "area_base_m2": g.area_base_m2}
    return _alonso_resultado(pacote, sig, det, ["σsol = (γf·C + PfM − Ql) / A_base (a mesma do Terzaghi)",
                                                "Ql = aderência · π·D · (L − 1,5·Db)"])


for _t, _f in (("tsb", calc_tsb_compressao_alonso), ("tcb", calc_tcb_compressao_alonso)):
    registrar({"id": f"{_t}.compressao.alonso", "esforco": "compressao",
               "tipos": ["tubulao_sem_base" if _t == "tsb" else "tubulao_com_base"], "nome": "Alonso",
               "fonte": "Alonso, Exercícios de Fundações, cap. 4; σadm = NSPT inferior / 5 (fórmula da planilha de tipificação)",
               "situacao": "método novo, validar", "padrao": False, "relatorio": True, "ordem": 40, "precisa": []}, _f)
