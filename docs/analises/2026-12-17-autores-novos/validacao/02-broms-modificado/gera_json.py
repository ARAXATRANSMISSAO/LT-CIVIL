import sys, json, math
sys.path.insert(0, ".")
from broms_mod_check import planilha_mod
from mec import Hu, Lmin, PM_broms
from longa import Hu_longa, Mmax
out = []
for nome, gam, phi, L, cel in [("I",1700,34,4.5,"I221:I224"),("II",1500,31,5,"I221:I224"),("III",1300,28,5.5,"I221:I224"),("IV",1100,25,6.5,"I221:I224"),("V",1000,22,8,"I221:I224")]:
    HR = 6704.06; Kp = math.tan(math.radians(45+phi/2))**2
    Md = HR*(L+1.8); Mr = 0.5*gam*0.8*L**3*Kp
    out.append({"id": f"BM-AREIA-{nome}", "fonte": "2.0/referencia/tubulao (2).xlsm, aba M2SP-T-"+nome+", seção 3b 'Solos não-coesivos (Tubulão s/ base)'", "pagina": "células "+cel+" (valores em cache)",
        "entrada": {"gamma_kgf_m3": gam, "phi_graus": phi, "D_m": 0.8, "Lent_m": L, "Gmax_m": 1.8, "HR_kgf (=1,1·5.4E3... = γf·max(HRC,HRT))": HR},
        "esperado": {"Kp": round(Kp,6), "Md_kgfm": round(Md,3), "Mr_kgfm": round(Mr,3), "FS": round(Mr/Md,6)}, "tolerancia": "1e-6 relativo"})
casos = [("tsb", 0.8, 5.0, 1.5, 25214.10274681178), ("tcb", 1.0, 4.0, 1.8, 48973.45164052114)]
for t, D, L, G, Mu in casos:
    HR = round(1.1*3448.2, 2)
    for ck in (20, 10, 2):
        cu = round(ck*1000/9.80665, 2)
        r = planilha_mod(cu, D, G, HR, Lent=L, bug_gf=True); r2 = planilha_mod(cu, D, G, HR, Lent=L, bug_gf=False)
        hu, zr = Hu(cu, D, G, L); Lm = Lmin(cu, D, G, HR); hub, _ = Hu(cu, D, G, L, PM_broms)
        e = {"hipotese_planilha": r["hip"], "Lmin_planilha_m": round(r["Lmin"],4), "FS_L_planilha": round(L/r["Lmin"],4)}
        if r["hip"] == 1: e.update({"Lmin_planilha_sem_gf_duplo_m": round(r2["Lmin"],4), "FS_L_sem_gf_duplo": round(L/r2["Lmin"],4)})
        e.update({"Lmin_mecanismo_exato_m": round(Lm,4), "FS_L_exato": round(L/Lm,4), "Hu_curta_kgf": round(hu,1), "z_rotacao_m": round(zr,3), "FS_H_curta": round(hu/HR,4)})
        if Mu:
            hl = Hu_longa(cu, D, G, Mu); e.update({"Mmax_sob_HR_kgfm": round(Mmax(cu,D,G,HR)[0],1), "Hu_longa_kgf": round(hl,1), "Hu_kgf": round(min(hu,hl),1), "FS_H": round(min(hu,hl)/HR,4), "caso": "curta" if hu<=hl else "longa"})
        e["comparacao_Broms_livro_Hu_curta_kgf"] = round(hub,1)
        out.append({"id": f"BM-ARG-{t}-{ck}kPa", "fonte": "montado (sem resposta publicada): geometria/cargas de motor/autores/"+("tubulao_sem_base" if t=="tsb" else "tubulao_com_base")+"/tombamento_broms_planilha/exemplo.json, solo I; cu da Tab. 3.2 de 'Fundações para LT - Dimensionamento e Execução' (Tipo I 20 kPa, Tipo III 10 kPa) e um caso mole 2 kPa", "pagina": "p. 61 (só a coesão)",
            "entrada": {"cu_kgf_m2": cu, "D_m": D, "L_m": L, "G_m (=Gmáx)": G, "Hmax_kgf": 3448.2, "gamma_f": 1.1, "HR_kgf": HR, "Mu_kgfm": Mu},
            "esperado": e, "tolerancia": "1e-3 m em L; 0,5 kgf em Hu; 1e-3 em FS"})
print(json.dumps(out, ensure_ascii=False, indent=1))
