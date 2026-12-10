# Motor de autor da primeira versão (cada autor um código). No navegador este arquivo é juntado ao motor do
# tubulão antes dele; rodando em Python, o motor o carrega com exec. Fonte: cap. 15 de Velloso e Lopes, "Fundações".
# Tombamento · Winkler (item 15.2.1): fuste sobre molas a cada metro (Tabs. 15.1, 15.2 e 6.1). Informativo.
import math

import numpy as np

Y_LIMITE_MM = 25.0      # deslocamento máximo admitido no fuste (mm)

def molas(classe, submerso, B, L):
    """Molas a cada metro abaixo do terreno (z = 0, 1, 2, …, L), com área de influência pela regra dos trapézios.
    Devolve [(z, K)] com K em kgf/m."""
    tipo, acima, abaixo = CLASSES[classe]
    coef = (abaixo if submerso else acima) * B_REF / B * MN_M3
    zs = [float(z) for z in range(0, int(math.floor(L + 1e-9)) + 1)]
    if L - zs[-1] > 1e-9:
        zs.append(float(L))
    out = []
    for i, z in enumerate(zs):
        dz = ((zs[i + 1] - z) if i + 1 < len(zs) else 0.0) / 2 + ((z - zs[i - 1]) if i > 0 else 0.0) / 2
        out.append((z, coef * z * dz if tipo == "nh" else coef * B * dz))
    return out


def _resolver_viga(comp, EI, nos_mola, H, n_el=60):
    """Viga de Euler-Bernoulli com molas concentradas (mesma formulação do winker.py da engenheira): topo e ponta livres."""
    zs = sorted(set([round(x, 10) for x in np.linspace(0.0, comp, n_el + 1)] + [round(z, 10) for z, _ in nos_mola]))
    z = np.array(zs)
    n = len(z)
    K = np.zeros((2 * n, 2 * n))
    for i in range(n - 1):
        le = z[i + 1] - z[i]
        ke = (EI / le ** 3) * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
                                         [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]])
        gl = [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3]
        K[np.ix_(gl, gl)] += ke
    idx = {}
    for zm, km in nos_mola:
        j = int(np.argmin(np.abs(z - zm)))
        K[2 * j, 2 * j] += km
        idx[j] = idx.get(j, 0.0) + km
    F = np.zeros(2 * n)
    F[0] = H
    u = np.linalg.solve(K, F)
    M = np.zeros(n)
    cont = np.zeros(n)
    for i in range(n - 1):
        le = z[i + 1] - z[i]
        ke = (EI / le ** 3) * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
                                         [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]])
        fe = ke @ u[[2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3]]
        M[i] += -fe[1]; cont[i] += 1
        M[i + 1] += fe[3]; cont[i + 1] += 1
    M = M / np.maximum(cont, 1)
    reac = {j: -k * u[2 * j] for j, k in idx.items()}
    return z, u, M, reac


def winkler(solo, geometria, materiais, todas_cargas, natureza) -> dict:
    """Deslocamento e momento do fuste (informativo), com o solo tratado como `natureza` (arenoso ou argiloso).
    O fuste começa no topo do concreto (G máx acima do terreno)."""
    B, L, e = geometria.diametro_m, geometria.comprimento_enterrado_m, geometria.afloramento_max_m
    H, hip = _h_projeto(materiais, todas_cargas)
    E = 5600.0 * math.sqrt(materiais.fck_mpa) * 1e6 / G          # Eci (NBR 6118), kgf/m²
    EI = E * math.pi * B ** 4 / 64
    classe = classe_por_natureza(solo, natureza)
    nos = [(e + z, k) for z, k in molas(classe, solo.submerso, B, L) if k > 0]
    z, u, M, reac = _resolver_viga(e + L, EI, nos, H)
    y = u[0::2]
    im = int(np.argmax(np.abs(M)))
    jr = max(reac, key=lambda j: abs(reac[j])) if reac else 0
    erro = H + sum(reac.values())
    perfil = [{"z_m": float(z[i] - e), "y_mm": float(1000 * y[i]), "M_kgfm": float(M[i])} for i in range(len(z))]
    # critério da engenharia (10/12/2026): deslocamento máximo do fuste ≤ 25 mm; acima disso, não atende
    y_max = float(1000 * np.max(np.abs(y)))
    return {"fs": None, "hipotese": hip, "atende": y_max <= Y_LIMITE_MM, "informativo": False, "y_max_mm": y_max, "y_limite_mm": Y_LIMITE_MM,
            "H_kgf": H, "EI_kgfm2": EI,
            "natureza": natureza, "classe_solo": classe, "y_topo_mm": float(1000 * y[0]), "rotacao_topo_rad": float(u[1]),
            "y_terreno_mm": float(1000 * np.interp(e, z, y)),
            "M_max_kgfm": float(abs(M[im])), "z_M_max_m": float(z[im] - e),
            "R_max_kgf": float(abs(reac.get(jr, 0.0))), "z_R_max_m": float(z[jr] - e), "erro_forca_kgf": float(erro),
            "perfil": perfil}
