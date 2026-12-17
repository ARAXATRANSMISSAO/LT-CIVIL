"""Mecanismo rígido-plástico exato (integrais fechadas) para a distribuição do 'Broms modificado':
pu(z) = 2cuD + (7cu/3)z para z < 3D; 9cuD abaixo. Topo livre, H a G acima do terreno, rotação em zr."""
def PM(z, cu, D):
    lam, k, z3 = cu*D, 7*cu/3, 3*D
    if z <= z3:
        return 2*lam*z + k*z*z/2, lam*z*z + k*z**3/3
    P3, M3 = 2*lam*z3 + k*z3*z3/2, lam*z3*z3 + k*z3**3/3
    d = z - z3
    return P3 + 9*lam*d, M3 + 9*lam*(z*z - z3*z3)/2

def PM_broms(z, cu, D):   # distribuição de Broms: 0 até 1,5D, 9cuD abaixo
    lam, z0 = cu*D, 1.5*D
    if z <= z0: return 0.0, 0.0
    return 9*lam*(z - z0), 9*lam*(z*z - z0*z0)/2

def Hu(cu, D, G, L, pm=PM):
    PL, ML = pm(L, cu, D)
    f = lambda zr: 2*pm(zr, cu, D)[1] + G*(2*pm(zr, cu, D)[0] - PL) - ML
    a, b = 0.0, L
    for _ in range(200):
        m = (a+b)/2
        if f(m) < 0: a = m
        else: b = m
    zr = (a+b)/2
    return 2*pm(zr, cu, D)[0] - PL, zr

def Lmin(cu, D, G, H, pm=PM):
    a, b = 1e-6, 1.0
    while Hu(cu, D, G, b, pm)[0] < H: b *= 2
    for _ in range(200):
        m = (a+b)/2
        if Hu(cu, D, G, m, pm)[0] < H: a = m
        else: b = m
    return (a+b)/2
