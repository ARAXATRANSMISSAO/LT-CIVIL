"""Exercicios DERIVADOS: formulas do livro 'Fundacoes de Torres de LT' (2004),
secao 7.3.7 (pp. 178-187 do PDF), aplicadas aos dados do caso M5AH-VIb (0A).
Nao ha exemplo numerico resolvido de bloco ancorado nos livros fornecidos."""
import math, json
MPa = 10.197162  # kgf/cm2
# dados (planilha, hipotese A5 11HR, ja majorados x1,1)
T, HTT, HTL, k = 51033, 7149, 11517, 1.1
A, a, La, Gmin, Lfmin, Gmax, Lfmax = 2.4, 0.8, 0.8, 0.3, 1.2, 1.8, 2.3
gc = 2500; n = 8; x0 = 1.05
P = T * k - (a**2 * (Gmin + Lfmin) + A**2 * La) * gc           # forca vertical liquida (tracao +)
Hmax = Gmax + Lfmax + La
My = HTT * k * Hmax; Mx = HTL * k * Hmax
pos = [(-x0, x0), (0, x0), (x0, x0), (x0, 0), (x0, -x0), (0, -x0), (-x0, -x0), (-x0, 0)]
Sx2 = sum(p[0]**2 for p in pos); Sy2 = sum(p[1]**2 for p in pos)
# eq. 7.45: Ni = P/n + My xi/Sx2 - Mx yi/Sy2 (sinal do Mx depende da convencao; aqui somado como na planilha)
Ni = [P / n + My * x / Sx2 + Mx * y / Sy2 for x, y in pos]
Nat = max(Ni)
phi = 2.5; As = 2 * math.pi * phi**2 / 4; fyd = 5000 / 1.15
Nu = As * fyd                                                      # eq. 7.59 (gamma_f = 1)
fbd_nata = 2.25 * 0.7 * 0.3 * (150 / 10)**(2/3) * 10 / 1.4         # NBR 6118 9.3.2.1, fck nata 15 MPa
lb1 = phi / 4 * fyd / fbd_nata                                     # eq. 7.61
lb = lb1 * Nat / Nu                                                # eq. 7.62
phiB = 10.0
def lbB(tau_kgf_cm2, gf=1.0):                                      # eq. 7.63 com Nk = As fyd / gf
    # 7.63 escrito por barra: phi^2 fyd/4 * 1/(phiB tau) * Nat/Nk ; aqui As = 2 barras -> usa As total
    return (As * fyd / math.pi) / (phiB * tau_kgf_cm2) * Nat / (As * fyd / gf)
def cone(L_cm, tau_kgf_cm2, ang=30):
    t = math.radians(ang); return tau_kgf_cm2 * math.pi * L_cm**2 * math.tan(t) / math.cos(t)
Lb = 455
ex = []
ex.append({"id": "livro2004-7.45-reacao-chumbadores-M5AH-A5_11HR", "fonte": "Fund. Torres LT (2004) eq. 7.45, p.181 PDF (159 do livro) - DERIVADO, dados da planilha",
  "entrada": {"T_kgf": T, "HTT_kgf": HTT, "HTL_kgf": HTL, "coef_carga": k, "A_m": A, "a_m": a, "La_m": La, "Gmin_m": Gmin, "Lfmin_m": Lfmin, "Gmax_m": Gmax, "Lfmax_m": Lfmax,
              "gamma_c_kgf_m3": gc, "n_chumbadores": n, "coord_m": pos},
  "esperado": {"P_kgf": P, "Mx_kgf_m": Mx, "My_kgf_m": My, "sum_x2_m2": Sx2, "Ni_kgf": Ni, "Nmax_kgf": Nat},
  "tolerancia": {"relativa": 1e-6}, "obs": "Nmax deve coincidir com a planilha R48/E90 = 21246.8375"})
ex.append({"id": "livro2004-7.59-aco-chumbador", "fonte": "eq. 7.59/7.60, p.184 PDF - DERIVADO",
  "entrada": {"phi_cm": phi, "barras_por_furo": 2, "fyd_kgf_cm2": fyd, "Nat_kgf": Nat},
  "esperado": {"As_cm2": As, "Nu_kgf": Nu, "gamma_f_disponivel": Nu / Nat},
  "tolerancia": {"relativa": 1e-6}, "obs": "planilha usa fyd,chumb = fyk/1,75*0,9 = 2571,4 -> FS 1,188; livro (fyd=fyk/1,15) -> 2,009"})
ex.append({"id": "livro2004-7.61-7.62-aderencia-aco-nata", "fonte": "eq. 7.61/7.62, p.184 PDF; tau_bu = fbd NBR 6118 com fck nata 15 MPa - DERIVADO",
  "entrada": {"phi_cm": phi, "fyd_kgf_cm2": fyd, "fck_nata_kgf_cm2": 150, "eta1": 2.25, "eta2": 1, "eta3": 1, "gamma_c": 1.4, "Nat_kgf": Nat, "Nk_kgf": Nu},
  "esperado": {"tau_bu_kgf_cm2": fbd_nata, "lb1_cm": lb1, "lb_cm": lb, "FS_comprimento_Lb455": Lb / lb},
  "tolerancia": {"relativa": 1e-6}, "obs": "planilha R95 = 132,38 (= lb1), R99 = 115 (usa As,calc/As,ef com fyd,chumb e arredonda a 5 cm)"})
for nome, tau in [("planilha_VIb_tau_ar_1.8", 1.8), ("livro_alterada_0.15MPa", 0.15 * MPa), ("livro_semi_alterada_0.38MPa", 0.38 * MPa), ("livro_sa_0.60MPa", 0.60 * MPa)]:
    L = lbB(tau)
    ex.append({"id": f"livro2004-7.63-nata-rocha-{nome}", "fonte": "eq. 7.63, p.186 PDF (164 do livro) - DERIVADO, gamma_f = 1",
      "entrada": {"phiB_cm": phiB, "tau_RA_kgf_cm2": tau, "Nat_kgf": Nat, "gamma_f": 1.0},
      "esperado": {"lbB_cm": L, "FS_comprimento_Lb455": Lb / L},
      "tolerancia": {"relativa": 1e-6}, "obs": "com tau=1,8 deve reproduzir planilha E117 = 375,727 e E119 = 1,2110"})
for nome, tau in [("planilha_VIb_tau_br_0.3", 0.3), ("livro_min_0.10MPa", 0.10 * MPa), ("livro_max_0.25MPa", 0.25 * MPa)]:
    R = cone(Lb, tau); lc = math.sqrt(Nat / (math.pi * math.tan(math.radians(30)) / math.cos(math.radians(30)) * tau))
    ex.append({"id": f"livro2004-cone30-{nome}", "fonte": "texto p.186 PDF: cone com geratriz a ~30 graus do eixo, tau 0,10-0,25 MPa (sem formula explicita) - DERIVADO",
      "entrada": {"Lb_cm": Lb, "tau_kgf_cm2": tau, "semiangulo_graus": 30, "Nat_kgf": Nat},
      "esperado": {"area_lateral_cm2": R / tau, "R_cone_kgf": R, "FS_forca": R / Nat, "lc_min_cm": lc, "FS_comprimento": Lb / lc},
      "tolerancia": {"relativa": 1e-6}, "obs": "planilha usa 2,1 no lugar de pi*tan30/cos30 = 2,0944: com tau=0,3 a planilha da lc=183,644 (E124)"})
json.dump(ex, open("exercicios_livro.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for e in ex: print(e["id"], {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in e["esperado"].items() if kk != "Ni_kgf"})
