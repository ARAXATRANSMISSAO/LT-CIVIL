"""Conferência do 'Broms modificado (argila)' da planilha tubulao (2).xlsm, aba M2SP-T-*, linhas 156-234."""
import math, json

def planilha_mod(cu, D, G, HR, gf=1.1, Lent=None, bug_gf=True):
    """Reproduz as células da planilha. HR = γf·Hmáx (célula B172/B187). bug_gf: n usa 2·γf·HR (B173), como na planilha."""
    lam = cu * D                       # B161  'l' = cu·D  (kgf/m)
    A = 33 * lam * D / 2               # B162  resistência total da faixa 0..3D (trapézio 2λ→9λ)
    out = {"lambda": lam, "A": A}
    if A <= HR:                        # 1ª hipótese (B168 usa γf·Hmáx = HR)
        n = ((2 * (gf if bug_gf else 1) * HR) - 33 * lam * D) / (18 * lam)   # B173
        f = 3 * D + n                                                       # B174
        yp = (13 * D**2 + 11 * D * n + 3 * n**2) / (11 * D + 6 * n)         # B175
        Lmin = f + 2 * math.sqrt(HR * (G + f - yp) / (9 * lam))             # B176
        out.update(hip=1, n=n, f=f, yp=yp, M=HR * (G + f - yp), Lmin=Lmin)
    else:
        f = (6 / (7 * cu)) * (math.sqrt(lam**2 + 7 * HR * cu / 6) - lam)    # B190
        l = 7 * cu * f / 3 + 2 * lam                                        # B191
        yp = f * (4 * lam + l) / (3 * (2 * lam + l))                        # B192
        m = 3 * D - f                                                       # B194
        yq = m * (2 * l + 9 * lam) / (3 * (l + 9 * lam))                    # B193
        Q = A - HR                                                          # B196
        M = HR * (G + f - yp)                                               # B189
        lhs = Q * yq + Q**2 / (18 * lam)                                    # B188
        out.update(f=f, l=l, yp=yp, m=m, yq=yq, Q=Q, M=M, cond2=lhs)
        if lhs <= M:                                                        # 2ª hipótese
            h = math.sqrt(Q**2 / (162 * lam**2) + (M - Q * yq) / (9 * lam)) # B195
            out.update(hip=2, h=h, Lmin=3 * D - Q / (9 * lam) + 2 * h)      # B197
        else:                                                               # 3ª/4ª: Lmín > 3D, FS = Lent/3D
            out.update(hip=4, Lmin=3 * D)
    if Lent is not None:
        out["FS_L"] = Lent / out["Lmin"]
    return out

def broms_original_Lmin(cu, D, G, H):
    """Seção 4 da planilha (Broms original, Eqs. 15.83-15.85 resolvidas em L) — a planilha usa H SEM γf."""
    lam = cu * D
    f = H / (9 * lam)
    g = math.sqrt(4 * H * (G + 1.5 * D + 0.5 * f) / (9 * lam))
    return 1.5 * D + f + g

# ---- solução independente do mecanismo rígido-plástico (para conferir as fórmulas fechadas) ----
def pu(z, cu, D):
    return min(2 * cu * D + 7 * cu * z / 3, 9 * cu * D)

def integ(fn, a, b, n=4000):
    if b <= a: return 0.0
    h = (b - a) / n
    s = fn(a) + fn(b) + sum((4 if i % 2 else 2) * fn(a + i * h) for i in range(1, n))
    return s * h / 3

def mecanismo_Lmin(cu, D, G, H):
    """Estaca rígida, topo livre: reação pu(z) à frente até zr, 9cuD (ou pu) atrás de zr até L. Acha L mínimo (ΣF=0, ΣM=0)."""
    # dado zr, ΣF=0 dá L; depois ΣM em torno do topo do solo. Bisseção em zr.
    def L_de(zr):
        Ff = integ(lambda z: pu(z, cu, D), 0, zr)
        # atrás: integral de pu de zr a L = Ff - H
        need = Ff - H
        if need <= 0: return None
        lo, hi = zr, zr + 100
        for _ in range(200):
            mid = (lo + hi) / 2
            if integ(lambda z: pu(z, cu, D), zr, mid, 400) < need: lo = mid
            else: hi = mid
        return (lo + hi) / 2
    def resid(zr):
        L = L_de(zr)
        if L is None: return -1e18
        Mf = integ(lambda z: pu(z, cu, D) * z, 0, zr)
        Mb = integ(lambda z: pu(z, cu, D) * z, zr, L)
        return Mf - Mb + H * G      # >0: falta resistência atrás (zr grande demais)... usamos troca de sinal
    a, b = 1e-3, 50
    # acha zr mínimo com Ff>H
    lo = 1e-4; hi = 50
    while integ(lambda z: pu(z, cu, D), 0, lo) <= H: lo *= 1.5
    a = lo
    ra, rb = resid(a), resid(b)
    for _ in range(100):
        m = (a + b) / 2
        rm = resid(m)
        if (rm > 0) == (ra > 0): a, ra = m, rm
        else: b, rb = m, rm
    zr = (a + b) / 2
    return zr, L_de(zr)

def mecanismo_broms_orig(cu, D, G, H):
    """Mesmo mecanismo com a distribuição de Broms: 0 até 1,5D, 9cuD abaixo."""
    lam = cu * D
    def p(z): return 0.0 if z < 1.5 * D else 9 * lam
    # fechado: f = H/9λ, g = 2√(M/9λ)
    return broms_original_Lmin(cu, D, G, H)

def Hu_de_L(cu, D, G, L, func):
    lo, hi = 1.0, 1e7
    for _ in range(200):
        mid = (lo + hi) / 2
        if func(mid) < L: lo = mid
        else: hi = mid
    return (lo + hi) / 2

if __name__ == "__main__":
    casos = []
    # Caso A: geometria/cargas do exemplo tubulao_sem_base solo I, com cu típicos (Fund. p/ LT, Tab. 3.2, p. 61): 20, 15, 10 kPa
    D, L, G, Hmax, gf = 0.8, 5.0, 1.5, 3448.2, 1.1
    HR = gf * Hmax
    for c_kpa in (20, 15, 10, 5, 2):
        cu = c_kpa * 1000 / 9.80665
        for bug in (True, False):
            r = planilha_mod(cu, D, G, HR, gf, Lent=L, bug_gf=bug)
            print(f"cu={c_kpa}kPa ({cu:.1f} kgf/m2) bug_gf={bug}: ", {k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()})
        zr, Lm = mecanismo_Lmin(cu, D, G, HR)
        print(f"   mecanismo numérico: zr={zr:.4f} Lmin={Lm:.4f};  Broms orig (com γf) Lmin={broms_original_Lmin(cu,D,G,HR):.4f}; planilha seção 4 (sem γf) Lmin={broms_original_Lmin(cu,D,G,Hmax):.4f}")
        Hu_mod = Hu_de_L(cu, D, G, L, lambda h: planilha_mod(cu, D, G, h, gf, bug_gf=False)["Lmin"])
        Hu_orig = Hu_de_L(cu, D, G, L, lambda h: broms_original_Lmin(cu, D, G, h))
        print(f"   Hu (L=5): modificado={Hu_mod:.1f} kgf  FS_H={Hu_mod/HR:.3f};  Broms livro curta={Hu_orig:.1f} kgf FS_H={Hu_orig/HR:.3f}")
