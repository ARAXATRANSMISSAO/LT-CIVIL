# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/bloco_ancorado/arrancamento_chumbadores/validar.py
# Bloco ancorado em rocha · arrancamento · chumbadores (aderência nata × rocha, cone de rocha individual e do grupo)
#
# Planilha: BLOCO ANCORADO.xlsx, aba M5AH-VIb (0A), B112:F133. Livro: Fund. Torres LT (2004), eq. 7.63 e p.186–187.
# As três verificações valem ao mesmo tempo; o FS do autor é o menor. FS em FORÇA (decisão de 17/12/2026); mínimo 1,25.
#   Aderência nata × rocha: Ru = π·φfuro·Lb·τar  (eq. 7.63 com γf = 1)          FS = Ru / Nt
#   Cone individual (semiabertura Φ da tabela de rochas, R7; 30° na planilha):
#       Rc = τbr·π·tgΦ/cosΦ·Lb²  (a planilha usa 2,1 ≈ π·tg30°/cos30° = 2,094)    FS = Rc / Nt
#   Cone do grupo (decisão R8, 18/12: pela geometria): 4 faces planas de largura L1 e geratriz Lb/cosΦ, mais os 4 quartos de
#       cone dos cantos: SL = 4·(Lb/cosΦ)·L1 + π·tgΦ/cosΦ·Lb²  (a planilha tinha L1 + 0,25·Lb)
#       Fr = SL·τbr; FS = (Fr/n) / Nt, como a planilha.
# Nt = reação do chumbador mais carregado (motor do tipo; com peso de terra e excentricidade, R9).
import math

BA_ARR_FS_MIN = 1.25


def ba_area_cone(Lb, phi_graus):
    t = math.radians(phi_graus)
    return math.pi * math.tan(t) / math.cos(t) * Lb ** 2


def ba_area_grupo(Lb, L1, phi_graus):
    return 4 * (Lb / math.cos(math.radians(phi_graus))) * L1 + ba_area_cone(Lb, phi_graus)


def calc_ba_arrancamento_chumbadores(pacote):
    r, g = pacote["rocha"], pacote["geometria"]
    fs_min = float((pacote.get("fs_min") or {}).get("arrancamento", BA_ARR_FS_MIN))
    tau_ar, tau_br = float(r["tau_ar_kgf_m2"]), float(r["tau_br_kgf_m2"])
    phi = float(r["phi_graus"]) if r.get("phi_graus") is not None else 30.0
    if not 0 < phi < 60:
        raise ValueError(f"Φ = {phi:g}°: o ângulo do cone de rocha deve ficar entre 0° e 60° (o livro usa cerca de 30°)")
    Lb, D, L1, n = g["Lb_m"], g["D_furo_m"], g["L1_m"], g["n_furos"]
    Ru = math.pi * D * Lb * tau_ar
    Rc = tau_br * ba_area_cone(Lb, phi)
    SL = ba_area_grupo(Lb, L1, phi)
    Fru = SL * tau_br / n
    hips, todas = [], []
    for h in pacote["tracao"]:
        Nt = h["Nt_kgf"]
        fs = {"aderencia": Ru / Nt if Nt > 0 else math.inf, "cone_individual": Rc / Nt if Nt > 0 else math.inf,
              "cone_grupo": Fru / Nt if Nt > 0 else math.inf}
        k = min(fs, key=fs.get)
        hips.append({"nome": h["hipotese"], "fs": fs[k], "governa": k, "atende": "ATENDE" if fs[k] >= fs_min else "NÃO ATENDE",
                     "Nt_kgf": Nt, "FS_aderencia": fs["aderencia"], "FS_cone_individual": fs["cone_individual"],
                     "FS_cone_grupo": fs["cone_grupo"]})
    m = min(hips, key=lambda x: x["fs"]) if hips else None
    nomes = {"aderencia": "aderência nata × rocha", "cone_individual": "cone de rocha individual", "cone_grupo": "cone de rocha do grupo"}
    det = {"Ru_aderencia_kgf": Ru, "Rc_cone_kgf": Rc, "SL_grupo_m2": SL, "Fr_grupo_kgf": SL * tau_br, "Fru_grupo_kgf": Fru,
           "area_cone_m2": ba_area_cone(Lb, phi), "phi_cone_graus": phi, "tau_ar_kgf_m2": tau_ar, "tau_br_kgf_m2": tau_br,
           "FS_min": fs_min, "hipoteses": hips}
    out = {"fs": m["fs"] if m else None, "atende": m["atende"] if m else "NA",
           "hipotese": (m["nome"] + " · " + nomes[m["governa"]]) if m else "",
           "hipoteses": [{"nome": x["nome"], "fs": x["fs"], "atende": x["atende"]} for x in hips],
           "detalhe": det,
           "passos": ["Aderência nata × rocha: Ru = π·φfuro·Lb·τar; FS = Ru/Nt",
                      "Cone individual: Rc = τbr·π·tgΦ/cosΦ·Lb²; FS = Rc/Nt",
                      "Cone do grupo: SL = 4·(Lb/cosΦ)·L1 + π·tgΦ/cosΦ·Lb²; FS = SL·τbr/n / Nt",
                      "FS do autor = o menor dos três ≥ " + f"{fs_min:g}".replace(".", ",")],
           "campos": {"FS_arrancamento": m["fs"] if m else None}}
    if not pacote["tracao"]:
        out.update(atende="NA", nao_aplica="sem hipótese de tração")
    return out


if "registrar" in globals():
    registrar({"id": "ba.arrancamento.chumbadores", "tipos": ["bloco_ancorado"], "esforco": "arrancamento",
               "nome": "Chumbadores (aderência e cone)",
               "descricao": "Arrancamento do bloco ancorado · aderência nata × rocha, cone de rocha individual e do grupo",
               "fonte": "BLOCO ANCORADO.xlsx (B112:F133); Fund. Torres LT (2004), eq. 7.63 e p.186–187",
               "situacao": "método novo, validar", "padrao": True, "relatorio": True, "ordem": 10, "precisa": []},
              calc_ba_arrancamento_chumbadores)
