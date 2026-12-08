"""Autores do tombamento de tubulões pelo cap. 15 de Velloso e Lopes, "Fundações" (Estacas e tubulões sob esforços
transversais).

- Broms (item 15.4.2): carga de ruptura Hu (estaca curta: ruptura do solo; longa: rótula plástica no fuste); FS = Hu / H.
  Decisões da engenheira (08/12/2026): calcula curta e longa e fica com o menor Hu; γf da planilha ARAXA; argila pelas
  fórmulas do livro (Su = c); γ' quando submerso; topo livre; e = G máx; tubulão com base usa o D do fuste.
  Solo com c e φ: calcula areia e argila e fica com o menor (decisão do projetista, a favor da segurança).
- Winkler (item 15.2.1): fuste como viga elástica sobre molas a cada metro (rigidez pelas Tabs. 15.1, 15.2 e 6.1,
  corrigida por b/B, b = 0,30 m). Informativo: devolve deslocamento e momento, sem critério de "atende". Calculado com o
  solo como arenoso e como argiloso, porque o mesmo solo típico pode ser de um ou de outro ao longo da linha.

Unidades: kgf, m.
"""
import math

import numpy as np

G = 9.80665
MN_M3 = 1e6 / G          # 1 MN/m³ em kgf/m³
B_REF = 0.30             # dimensão das estacas das tabelas (m)

# classe do solo → (tipo, coeficiente acima do NA, abaixo do NA) em MN/m³
#   "nh": taxa de crescimento com a profundidade (K = nh·z·Δz, nh já incorpora B); "kh": constante (K = kh·B·Δz)
CLASSES = {
    "areia_fofa": ("nh", 2.3, 1.5),                       # Tab. 15.2 (Terzaghi, 1955)
    "areia_media": ("nh", 7.1, 4.4),
    "areia_compacta": ("nh", 17.8, 11.1),
    "argila_mole": ("nh", 0.055, 0.055),                  # Tab. 15.1: 30 a 80 kN/m³ (argila siltosa mole), valor médio
    "argila_rija": ("kh", 2.4 * G, 2.4 * G),              # Tab. 6.1: ks1 = 2,4 kgf/cm³
    "argila_muito_rija": ("kh", 4.8 * G, 4.8 * G),        # 4,8 kgf/cm³
    "argila_dura": ("kh", 9.6 * G, 9.6 * G),              # 9,6 kgf/cm³
}


NATUREZAS = ("arenoso", "argiloso")


def classe_por_natureza(solo, natureza) -> str:
    """O mesmo solo típico pode ser arenoso ou argiloso ao longo da linha: a classe sai dos parâmetros.
    Arenoso: compacidade por φ (< 30° fofa, < 35° média, senão compacta; correlação usual, decisão do projetista).
    Argiloso: consistência por qu = 2c, nas faixas da Tab. 6.1 (qu < 1 kgf/cm² mole; 1–2 rija; 2–4 muito rija; > 4 dura)."""
    if natureza == "arenoso":
        return "areia_fofa" if solo.phi_graus < 30 else "areia_media" if solo.phi_graus < 35 else "areia_compacta"
    qu = 2 * solo.coesao_kgf_m2 / 1e4
    return "argila_mole" if qu < 1 else "argila_rija" if qu < 2 else "argila_muito_rija" if qu < 4 else "argila_dura"


def gamma_efetivo(solo) -> float:
    return solo.gamma_kgf_m3 - (1000.0 if solo.submerso else 0.0)


def _raiz(f, a, b, it=200):
    """Bisseção de f crescente em [a, b] (f(a) ≤ 0)."""
    fb = f(b)
    while fb < 0:
        b *= 2
        fb = f(b)
    for _ in range(it):
        m = 0.5 * (a + b)
        if f(m) > 0:
            b = m
        else:
            a = m
        if b - a <= 1e-9 * max(1.0, b):
            break
    return 0.5 * (a + b)


# ------------------------------------------------------------------ Broms (15.4.2), topo livre
def hu_areia_curta(gamma, B, L, Kp, e):
    """Eq. 15.77: Hu = 0,5·γ'·B·L³·Kp / (e + L)."""
    return 0.5 * gamma * B * L ** 3 * Kp / (e + L)


def hu_areia_longa(gamma, B, Kp, e, Mu):
    """Eqs. 15.78 e 15.79: Mu = Hu·(e + 0,67·z0), z0 = 0,82·√(Hu/(γ'·B·Kp))  →  Hu·(e + 0,55·√(Hu/(γ'·B·Kp))) = Mu."""
    if Mu <= 0 or gamma <= 0:
        return 0.0
    return _raiz(lambda h: h * (e + 0.55 * math.sqrt(h / (gamma * B * Kp))) - Mu, 0.0, Mu / max(e, 0.1))


def hu_argila_curta(Su, B, L, e):
    """Eqs. 15.83 a 15.85: Hu·(e + 1,5B + 0,5·z0) = 2,25·B·Su·(L − 1,5B − z0)², z0 = Hu/(9·Su·B)."""
    if Su <= 0 or L <= 1.5 * B:
        return 0.0
    k = 9 * Su * B
    def f(h):
        z0 = h / k
        return h * (e + 1.5 * B + 0.5 * z0) - 2.25 * B * Su * max(L - 1.5 * B - z0, 0.0) ** 2
    return _raiz(f, 0.0, k * (L - 1.5 * B))


def hu_argila_longa(Su, B, e, Mu):
    """Mu = Hu·(e + 1,5B + 0,5·z0), z0 = Hu/(9·Su·B): raiz positiva da equação do 2º grau."""
    if Su <= 0 or Mu <= 0:
        return 0.0
    a, b = 1.0 / (18 * Su * B), e + 1.5 * B
    return (-b + math.sqrt(b * b + 4 * a * Mu)) / (2 * a)


def _h_projeto(materiais, todas_cargas):
    c = max(todas_cargas, key=lambda x: x.horizontal_kgf)
    return materiais.coef_geotecnico * c.horizontal_kgf, c.hipotese


def broms_livro(solo, geometria, materiais, fatores, todas_cargas, Mu=None) -> dict:
    """FS de Broms (Velloso e Lopes). Mu (kgf·m) = momento resistente do fuste; sem Mu (etapa geotécnica), só a estaca curta."""
    B, L, e = geometria.diametro_m, geometria.comprimento_enterrado_m, geometria.afloramento_max_m
    g, Kp, Su = gamma_efetivo(solo), fatores["Kp"], solo.coesao_kgf_m2
    H, hip = _h_projeto(materiais, todas_cargas)
    areia = argila = None
    if Su <= 0 or solo.phi_graus > 0:
        curta = hu_areia_curta(g, B, L, Kp, e)
        longa = hu_areia_longa(g, B, Kp, e, Mu) if Mu is not None else None
        areia = (curta, longa)
    if Su > 0:
        curta = hu_argila_curta(Su, B, L, e)
        longa = hu_argila_longa(Su, B, e, Mu) if Mu is not None else None
        argila = (curta, longa)
    menor = lambda par: min(x for x in par if x is not None)
    cands = {k: v for k, v in (("areia", areia), ("argila", argila)) if v}
    modelo = min(cands, key=lambda k: menor(cands[k]))
    curta, longa = cands[modelo]
    hu = menor(cands[modelo])
    caso = "longa" if longa is not None and longa < curta else "curta"
    fs = hu / H if H > 0 else None
    return {"fs": fs, "hipotese": hip, "atende": fs is None or fs >= 1.0, "Hu_kgf": hu, "H_kgf": H, "caso": caso,
            "Hu_curta_kgf": curta, "Hu_longa_kgf": longa, "Mu_kgfm": Mu,
            "Hu_areia_kgf": menor(areia) if areia else None, "Hu_argila_kgf": menor(argila) if argila else None,
            "modelo_solo": "areia e argila (menor)" if len(cands) == 2 else modelo, "gamma_efetivo_kgf_m3": g, "e_m": e}


# ------------------------------------------------------------------ Winkler (15.2.1)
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
    return {"fs": None, "hipotese": hip, "atende": True, "informativo": True, "H_kgf": H, "EI_kgfm2": EI,
            "natureza": natureza, "classe_solo": classe, "y_topo_mm": float(1000 * y[0]), "rotacao_topo_rad": float(u[1]),
            "y_terreno_mm": float(1000 * np.interp(e, z, y)),
            "M_max_kgfm": float(abs(M[im])), "z_M_max_m": float(z[im] - e),
            "R_max_kgf": float(abs(reac.get(jr, 0.0))), "z_R_max_m": float(z[jr] - e), "erro_forca_kgf": float(erro),
            "perfil": perfil}
