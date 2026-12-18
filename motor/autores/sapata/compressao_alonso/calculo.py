# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/sapata/compressao_alonso/validar.py
# Sapata · compressão · Alonso (tensão admissível pelo SPT)
#
# Livro: U. R. Alonso, Exercícios de Fundações, 2ª ed., cap. 4, "4º Método" (PDF p.112): σs ≅ SPT(médio)/50 (MPa).
# Verificação com momento (liv. p.12): σmáx ≤ 1,3·σs e σméd ≤ σs — 1,3 SEMPRE (decisão da usuária em 18/12/2026, A7).
# Tensão admissível (decisão 18/12/2026, A2): a "Tensão adm (kgf/cm²)" do solo na tipificação (NSPT inferior / 5, como a
# fórmula da planilha de tipificação; o engenheiro pode alterar). Em branco: NSPT inferior / 5. N sem limite (A4).
import math

ALONSO_SAP_MPA_KGF_CM2 = 10.197162129779283


def _alonso_sap_n(solo):
    n = solo.get("nspt_inf")
    if n is None or isinstance(n, bool):
        return None
    try:
        n = float(n)
    except (TypeError, ValueError):
        return None
    return n if math.isfinite(n) and n > 0 else None


def _alonso_sap_sigma(solo):
    sd = solo.get("sigma_adm_kgf_cm2"); n = _alonso_sap_n(solo)
    try:
        sd = None if sd is None or isinstance(sd, bool) else float(sd)
    except (TypeError, ValueError):
        sd = None
    if sd is not None and math.isfinite(sd) and sd > 0:
        return sd, "digitada na tipificação", n
    return (n / 5, "NSPT inferior / 5", n) if n is not None else None


def calc_sap_compressao_alonso(pacote):
    x = _alonso_sap_sigma(pacote["solo"])
    if x is None:
        return {"fs": None, "atende": "NA", "hipotese": "", "hipoteses": [], "detalhe": {}, "passos": [], "campos": {},
                "nao_aplica": "sem tensão admissível nem NSPT inferior no solo típico (aba Tipificação; use só o número)"}
    adm, origem, n = x
    hips = []
    for h in pacote["compressao"]:
        fm, fb = adm / h["sigma_media"], 1.3 * adm / h["sigma_borda"]
        fs = min(fm, fb)
        hips.append({"nome": h["hipotese"], "fs": fs, "FS_media": fm, "FS_borda": fb, "sigma_media_kgf_cm2": h["sigma_media"],
                     "sigma_borda_kgf_cm2": h["sigma_borda"], "atende": "ATENDE" if fs >= 1 else "NÃO ATENDE"})
    m = min(hips, key=lambda h: h["fs"]) if hips else None
    return {"fs": m["fs"] if m else None, "atende": "ATENDE" if (m is None or m["fs"] >= 1) else "NÃO ATENDE", "hipotese": m["nome"] if m else "",
            "hipoteses": [{"nome": h["nome"], "fs": h["fs"], "atende": h["atende"]} for h in hips],
            "detalhe": {"NSPT_inf": n, "N_usado": n, "sigma_adm_kgf_cm2": adm, "origem_sigma_adm": origem,
                        "sigma_adm_livro_kgf_cm2": n / 50 * ALONSO_SAP_MPA_KGF_CM2 if n is not None else None,
                        "hipoteses": hips},
            "passos": ["σadm = tensão admissível do solo na tipificação (em branco: NSPT inferior / 5, em kgf/cm²; livro: N/50 MPa)",
                       "σméd ≤ σadm e σborda ≤ 1,3·σadm (sempre, como o livro)", "FS = mín(σadm/σméd ; 1,3·σadm/σborda)"],
            "informacao": "σadm " + f"{adm:.2f}".replace(".", ",") + " kgf/cm² (" + origem + ")",
            "campos": {}}


if "registrar" in globals():
    registrar({"id": "sap.compressao.alonso", "esforco": "compressao", "tipos": ["sapata"], "nome": "Alonso",
               "fonte": "Alonso, Exercícios de Fundações, cap. 4 (4º método, SPT/50) e liv. p.12 (σmáx ≤ 1,3σs)",
               "situacao": "método novo, validar", "padrao": False, "relatorio": True, "ordem": 40, "precisa": []}, calc_sap_compressao_alonso)
