import math, sys
sys.path.insert(0, ".")
from broms_mod_check import planilha_mod, broms_original_Lmin
from mec import Hu, Lmin, PM_broms
R = r"C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/motor/autores/tombamento_cap15/"
g = {}
exec(open(R + "comum/calculo.py", encoding="utf-8").read(), g)
exec(open(R + "broms_livro/calculo.py", encoding="utf-8").read(), g)
casos = [("tsb_I", 0.8, 5.0, 1.5, 3448.2, 25214.10274681178), ("tcb_I", 1.0, 4.0, 1.8, 3448.2, None)]
for nome, D, L, G, Hmax, Mu in casos:
    HR = 1.1*Hmax
    for ck in (20, 15, 10, 5, 2):
        cu = round(ck*1000/9.80665, 2)
        r = planilha_mod(cu, D, G, HR, Lent=L, bug_gf=True)
        r2 = planilha_mod(cu, D, G, HR, Lent=L, bug_gf=False)
        Lm = Lmin(cu, D, G, HR); hu, zr = Hu(cu, D, G, L)
        hub, _ = Hu(cu, D, G, L, PM_broms)
        Hu_liv = g["hu_argila_curta"](cu, D, L, G)
        lon = g["hu_argila_longa"](cu, D, G, Mu) if Mu else None
        print(f"{nome} cu={cu} hip={r['hip']} Lmin_pl={r['Lmin']:.4f}/{r2['Lmin']:.4f} FS_L_pl={L/r['Lmin']:.4f}/{L/r2['Lmin']:.4f} | mec Lmin={Lm:.4f} FS_L={L/Lm:.4f} Hu={hu:.1f} zr={zr:.3f} FS_H={hu/HR:.4f} | brom-mec Hu={hub:.1f} livro curta={Hu_liv:.1f} FS={Hu_liv/HR:.4f} longa={lon} | LminBromsOrig={broms_original_Lmin(cu,D,G,HR):.4f}")
        print("   ", {k: round(v,4) if isinstance(v,float) else v for k,v in r2.items()})
