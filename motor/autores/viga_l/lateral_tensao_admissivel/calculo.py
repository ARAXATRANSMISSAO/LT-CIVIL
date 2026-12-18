# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/viga_l/lateral_tensao_admissivel/validar.py
# Viga L (ancoragem de estai) · empuxo lateral · tensão admissível do solo na face vertical
#
# Planilha: 2.0/referencia/VIGA L.xlsm, linhas 103–109 (método b, a alternativa da planilha).
# σ = HRT × coef. geotécnico / (A·L) em kgf/cm²; FS = σadm / σ. σadm = a da tabela de solos da viga L.
# FS mínimo 1,2, o mesmo do empuxo (V6) — proposta; a planilha não compara este método com mínimo.
TENSAO_VL_FS_MIN = 1.2


def calc_vl_lateral_tensao_admissivel(pacote):
    so, g, cg = pacote["solo"], pacote["geometria"], pacote["cargas"]
    sadm = so.get("sadm_kgf_cm2")
    if sadm is None or not float(sadm) > 0:
        return {"fs": None, "atende": "NA", "hipotese": "", "hipoteses": [], "detalhe": {}, "passos": [], "campos": {},
                "nao_aplica": "sem tensão admissível do solo"}
    sadm = float(sadm)
    fs_min = float((pacote.get("fs_min") or {}).get("lateral", TENSAO_VL_FS_MIN))
    Hd = cg["HRT_kgf"] * pacote["coef_geo"]
    sig = Hd / (g["A_m"] * 100 * g["L_m"] * 100)
    fs = sadm / sig if sig > 0 else float("inf")
    atende = "ATENDE" if fs >= fs_min else "NÃO ATENDE"
    return {"fs": fs, "atende": atende, "hipotese": "Tensão admissível",
            "hipoteses": [{"nome": "Tensão admissível", "fs": fs, "atende": atende}],
            "detalhe": {"sigma_kgf_cm2": sig, "sigma_adm_kgf_cm2": sadm, "HRT_d_kgf": Hd, "FS_min": fs_min},
            "passos": ["σ = HRT × " + f"{pacote['coef_geo']:g}".replace(".", ",") + " / (A × L)",
                       "FS = σadm / σ ≥ " + f"{fs_min:g}".replace(".", ",")],
            "campos": {}}


if "registrar" in globals():
    registrar({"id": "vl.lateral.tensao_admissivel", "tipos": ["viga_l"], "esforco": "lateral", "nome": "Tensão admissível",
               "descricao": "Empuxo lateral da viga L · tensão média na face vertical × σadm do solo",
               "fonte": "VIGA L.xlsm (linhas 103–109, método b)", "situacao": "método novo, validar",
               "padrao": False, "relatorio": True, "ordem": 20, "precisa": []}, calc_vl_lateral_tensao_admissivel)
