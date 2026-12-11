# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tombamento_cap15/broms_livro/validar.py
# Tubulões · tombamento · Broms (Velloso e Lopes, item 15.4.2)
import math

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


def _calc_broms_livro(pacote):
    solo, geometria, materiais = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"])
    todas_cargas = obj(pacote["cargas_compressao"]) + obj(pacote["cargas_tracao"])
    Mu = (pacote.get("estrutural") or {}).get("Mu_n1_kgfm")
    d = broms_livro(solo, geometria, materiais, pacote["fatores"], todas_cargas, Mu=Mu)
    fs = d["fs"]
    atende = "ATENDE" if (fs is None or fs >= 1.0) else "NÃO ATENDE"
    return {"fs": fs, "atende": atende, "hipotese": d["hipotese"], "hipoteses": [{"nome": d["hipotese"], "fs": fs, "atende": atende}],
            "detalhe": d, "campos": {},
            "passos": ["Hu = menor entre estaca curta e longa (areia e/ou argila)", "FS = Hu / (γf·Hmáx)"]}

def calc_tsb_tombamento_broms_livro(pacote):
    return _calc_broms_livro(pacote)


def calc_tcb_tombamento_broms_livro(pacote):
    return _calc_broms_livro(pacote)

if "registrar" in globals():
    for _t, _fn in (("tsb", calc_tsb_tombamento_broms_livro), ("tcb", calc_tcb_tombamento_broms_livro)):
        registrar({"id": f"{_t}.tombamento.broms_livro", "esforco": "tombamento",
                   "tipos": ["tubulao_sem_base" if _t == "tsb" else "tubulao_com_base"], "nome": "Broms (Velloso e Lopes)",
                   "fonte": "Velloso e Lopes, cap. 15, item 15.4.2", "situacao": "método novo, validar", "padrao": False,
                   "relatorio": True, "ordem": 20, "precisa": ["Mu_n1_kgfm"]}, _fn)
