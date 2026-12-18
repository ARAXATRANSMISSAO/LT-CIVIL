# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/viga_l/lateral_rankine/validar.py
# Viga L (ancoragem de estai) · empuxo lateral · Rankine (passivo na face vertical L × A)
#
# Planilha: 2.0/referencia/VIGA L.xlsm, linhas 88–101 (método a, o adotado). Kp = tg²(45° + φ/2), sem atrito solo-concreto.
# σp = média de σp(D) e σp(H); Fp = σp·L·A; FS = Fp / (HRT × coef. geotécnico), HRT = √(HTT² + HLT²).
# FS mínimo 1,2, já com o 1,1 na carga (decisão da usuária em 18/12/2026, V6).
import math

RANKINE_VL_FS_MIN = 1.2


def calc_vl_lateral_rankine(pacote):
    so, g, cg = pacote["solo"], pacote["geometria"], pacote["cargas"]
    fs_min = float((pacote.get("fs_min") or {}).get("lateral", RANKINE_VL_FS_MIN))
    phi, coh, gam = float(so["phi_graus"]), float(so["c_kgf_m2"]), float(so["gamma_kgf_m3"])
    D, H, A, L = g["D_m"], g["H_m"], g["A_m"], g["L_m"]
    Hd = cg["HRT_kgf"] * pacote["coef_geo"]
    Kp = math.tan(math.radians(45 + phi / 2)) ** 2
    sp1 = gam * D * Kp + 2 * coh * math.sqrt(Kp)
    sp2 = gam * H * Kp + 2 * coh * math.sqrt(Kp)
    Fp = (sp1 + sp2) / 2 * L * A
    fs = Fp / Hd if Hd > 0 else math.inf
    atende = "ATENDE" if fs >= fs_min else "NÃO ATENDE"
    return {"fs": fs, "atende": atende, "hipotese": "Rankine",
            "hipoteses": [{"nome": "Rankine", "fs": fs, "atende": atende}],
            "detalhe": {"Kp": Kp, "sigma_p_D_kgf_m2": sp1, "sigma_p_H_kgf_m2": sp2, "sigma_p_kgf_m2": (sp1 + sp2) / 2,
                        "Fp_kgf": Fp, "HRT_d_kgf": Hd, "face_m2": L * A, "FS_min": fs_min},
            "passos": ["Kp = tg²(45° + φ/2)", "σp(z) = γ·z·Kp + 2c·√Kp, em z = D e z = H",
                       "Fp = (σp(D) + σp(H))/2 × L × A", "FS = Fp / (HRT × " + f"{pacote['coef_geo']:g}".replace(".", ",") + ") ≥ "
                       + f"{fs_min:g}".replace(".", ",")],
            "campos": {"FS_lateral": fs}, **({"informacao": "HRT = 0: sem carga horizontal no estai"} if not Hd > 0 else {})}


if "registrar" in globals():
    registrar({"id": "vl.lateral.rankine", "tipos": ["viga_l"], "esforco": "lateral", "nome": "Rankine",
               "descricao": "Empuxo lateral da viga L · passivo de Rankine na face vertical",
               "fonte": "VIGA L.xlsm (linhas 88–101, método a)", "situacao": "método novo, validar",
               "padrao": True, "relatorio": True, "ordem": 10, "precisa": []}, calc_vl_lateral_rankine)
