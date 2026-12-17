import math, sys
sys.path.insert(0, ".")
from broms_mod_check import planilha_mod, mecanismo_Lmin, broms_original_Lmin, Hu_de_L
R = r"C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/motor/autores/tombamento_cap15/"
g = {}
exec(open(R + "comum/calculo.py", encoding="utf-8").read(), g)
exec(open(R + "broms_livro/calculo.py", encoding="utf-8").read(), g)
# V1: ramo arenoso da planilha
for nome, gam, phi, L, Hr in [("I",1700,34,4.5,6704.06),("II",1500,31,5,6704.06),("III",1300,28,5.5,6704.06),("IV",1100,25,6.5,6704.06),("V",1000,22,8,6704.06)]:
    Kp = math.tan(math.radians(45+phi/2))**2
    Md = Hr*(L+1.8); Mr = 0.5*gam*0.8*L**3*Kp
    print("areia", nome, round(Kp,6), round(Md,3), round(Mr,3), round(Mr/Md,6))
# casos argila: D, L, G, Hmax
def bis(fn, a, b):
    for _ in range(60):
        m = (a+b)/2
        if fn(m) < 0: a = m
        else: b = m
    return (a+b)/2
casos = [("tsb_I", 0.8, 5.0, 1.5, 3448.2), ("tcb_I", 1.0, 4.0, 1.8, 3448.2)]
for nome, D, L, G, Hmax in casos:
    HR = 1.1*Hmax
    for ck in (20, 10, 5, 2):
        cu = ck*1000/9.80665
        r = planilha_mod(cu, D, G, HR, Lent=L, bug_gf=True)
        r2 = planilha_mod(cu, D, G, HR, Lent=L, bug_gf=False)
        zr, Lm = mecanismo_Lmin(cu, D, G, HR)
        Hu_mec = bis(lambda h: mecanismo_Lmin(cu, D, G, h)[1] - L, 1.0, 9*cu*D*L*0.99)
        Hu_liv = g["hu_argila_curta"](cu, D, L, G)
        Mu = 25214.10274681178 if D == 0.8 else None
        Hu_liv_longa = g["hu_argila_longa"](cu, D, G, Mu) if Mu else None
        print(f"{nome} cu={ck}kPa={cu:.2f} hip={r['hip']} Lmin_pl={r['Lmin']:.4f} (sem bug {r2['Lmin']:.4f}) FS_L={L/r['Lmin']:.4f} (sem bug {L/r2['Lmin']:.4f}) | mec zr={zr:.4f} Lmin={Lm:.4f} FS_L={L/Lm:.4f} Hu={Hu_mec:.1f} FS_H={Hu_mec/HR:.4f} | livro curta Hu={Hu_liv:.1f} FS={Hu_liv/HR:.4f} longa={Hu_liv_longa}")
        print("    detalhes:", {k: round(v,4) if isinstance(v,float) else v for k,v in r.items()})
