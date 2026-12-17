import math
import sys; sys.path.insert(0, ".")
from mec import PM
def Mmax(cu, D, G, H):
    # profundidade f onde a reação acumulada iguala H (cortante nula); Mmax = H(G+f) - ∫0^f pu·(f... ) = H(G+f) - (f·P(f) - M(f))
    a, b = 0.0, 1.0
    while PM(b, cu, D)[0] < H: b *= 2
    for _ in range(200):
        m = (a+b)/2
        if PM(m, cu, D)[0] < H: a = m
        else: b = m
    f = (a+b)/2; P, M = PM(f, cu, D)
    return H*(G+f) - (f*P - M), f
def Hu_longa(cu, D, G, Mu):
    a, b = 0.0, Mu/G
    for _ in range(200):
        m = (a+b)/2
        if Mmax(cu, D, G, m)[0] < Mu: a = m
        else: b = m
    return (a+b)/2
if __name__ == "__main__":
    D, G, Mu, HR = 0.8, 1.5, 25214.10274681178, 1.1*3448.2
    for ck in (20, 15, 10, 5, 2):
        cu = round(ck*1000/9.80665, 2)
        M, f = Mmax(cu, D, G, HR)
        print(ck, cu, "Mmax(HR)=%.1f f=%.4f" % (M, f), "Hu_longa_mod=%.1f FS=%.4f" % (Hu_longa(cu, D, G, Mu), Hu_longa(cu, D, G, Mu)/HR))
