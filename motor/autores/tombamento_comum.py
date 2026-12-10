# Motor de autor da primeira versão (cada autor um código). No navegador este arquivo é juntado ao motor do
# tubulão antes dele; rodando em Python, o motor o carrega com exec. Fonte: cap. 15 de Velloso e Lopes, "Fundações".
# Comum aos autores do tombamento: constantes, classes de solo (molas) e auxiliares. Unidades: kgf, m.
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

def _h_projeto(materiais, todas_cargas):
    c = max(todas_cargas, key=lambda x: x.horizontal_kgf)
    return materiais.coef_geotecnico * c.horizontal_kgf, c.hipotese

def autores_tombamento(solo, geometria, materiais, fatores, todas_cargas, Mu):
    """Autores do cap. 15 para a tela de Autores: Broms (livro) com o Mu da armadura N1, e Winkler arenoso e argiloso."""
    out = {}
    # a hipótese só se aplica se o solo tiver o parâmetro que a define (argiloso: coesão; arenoso: atrito)
    if solo.coesao_kgf_m2 <= 0:
        out["winkler_argiloso"] = {"nao_aplica": "solo sem coesão (c = 0)"}
    if solo.phi_graus <= 0:
        out["winkler_arenoso"] = {"nao_aplica": "solo sem atrito (φ = 0)"}
    for nome, f in (("broms_livro", lambda: broms_livro(solo, geometria, materiais, fatores, todas_cargas, Mu=Mu)),
                    ("winkler_arenoso", lambda: winkler(solo, geometria, materiais, todas_cargas, "arenoso")),
                    ("winkler_argiloso", lambda: winkler(solo, geometria, materiais, todas_cargas, "argiloso"))):
        if nome in out:
            continue
        try:
            out[nome] = f()
        except Exception as ex:          # um autor com problema não derruba o cálculo do tubulão
            out[nome] = {"erro": f"{type(ex).__name__}: {ex}"}
    return out
