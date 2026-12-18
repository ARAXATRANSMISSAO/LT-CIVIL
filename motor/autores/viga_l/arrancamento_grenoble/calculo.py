# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/viga_l/arrancamento_grenoble/validar.py
# Viga L (ancoragem de estai) · arrancamento · Grenoble (Martin 1966; Biarez e Barraud 1968), como placa retangular
#
# Planilha: 2.0/referencia/VIGA L.xlsm, abas M2EL (0Aa) / M2EL / M2EL (0Ab), linhas 36–85 (referência, decisão V1).
# Livro: Fundações para LT – Dimensionamento e Execução, PDF p.67–98 e Anexo X (p.350–363).
# Decisões da usuária em 18/12/2026:
#   V2 categoria do solo = a digitada (não derivada de φ);
#   V3 ruptura localizada com Mφ de placa circular (Rf/R = 0), como a planilha;
#   V4 na categoria 2, calcular os dois regimes (generalizada com D e localizada) e ficar com o menor;
#   V5 carga = V digitado × coeficiente geotécnico;
#   V6 FS mínimo 1,35, já com o 1,1 na carga.
# O resto segue a planilha: categoria 1 escolhe o ramo por D × Dc e, com D > Dc, usa D/R nos coeficientes (dúvida 7);
# α = π/16 na categoria 1 (dúvida 6); a localizada soma só o peso do concreto (dúvida 11).
import math

GRENOBLE_FS_MIN = 1.35


def _gr_rad(g):
    return math.radians(g)


def grenoble_coefs(phi, alfa, DR):
    """Coeficientes da placa (graus; DR = D/R): μ, f/H, Mc, Mq e (Mφ+Mγ)."""
    t, s, c = (lambda g: math.tan(_gr_rad(g))), (lambda g: math.sin(_gr_rad(g))), (lambda g: math.cos(_gr_rad(g)))
    if not phi > 0:
        raise ValueError(f"φ = {phi:g}°: Grenoble precisa de φ > 0 (a planilha também dá #DIV/0!)")
    mu = -45 + phi / 2 + alfa
    sn = s(phi) * s(mu)
    cn = math.cos(math.asin(sn))
    fH = math.tan(math.pi / 4 + _gr_rad(phi) / 2) * (cn - s(phi) * c(mu)) / (cn + s(phi) * c(mu))
    Mc = (-t(alfa) / t(phi) + fH * c(phi) * (1 + t(alfa) / t(phi))) * (1 - t(alfa) * DR / 2)
    Mq = Mc * t(phi) + (1 - t(alfa) * DR / 2) * t(alfa)
    Mfg = s(phi) * c(phi + 2 * alfa) / (2 * c(alfa) ** 2) * (1 - t(alfa) * DR / 3)
    return {"mu": mu, "f_H": fH, "Mc": Mc, "Mq": Mq, "Mphi_gamma": Mfg}


def grenoble_mphi_circular(phi):
    """Mφ da ruptura localizada, placa circular com Rf/R = 0 (Tab. X.11), como a planilha (V3)."""
    return 12 * math.pi / (1 + 6 * math.tan(_gr_rad(phi)) * (math.pi / 4 - 2 / math.pi)) - 1.6


GRENOBLE_TIPOS = {"argiloso": "argiloso", "argila": "argiloso", "coesivo": "argiloso",
                  "arenoso": "arenoso", "areia": "arenoso", "não coesivo": "arenoso", "nao coesivo": "arenoso"}


def _gr_regime(nome, Q, Td, fs_min, extra):
    fs = Q / Td if Td > 0 else math.inf
    return dict({"nome": nome, "Qft_kgf": Q, "fs": fs, "atende": "ATENDE" if fs >= fs_min else "NÃO ATENDE"}, **extra)


def calc_vl_arrancamento_grenoble(pacote):
    so, g, cg = pacote["solo"], pacote["geometria"], pacote["cargas"]
    fs_min = float((pacote.get("fs_min") or {}).get("arrancamento", GRENOBLE_FS_MIN))
    cat = int(so["categoria"])
    if cat not in (1, 2):
        raise ValueError(f"categoria de Grenoble {so['categoria']!r}: use 1 ou 2")
    phi, coh, gam = float(so["phi_graus"]), float(so["c_kgf_m2"]), float(so["gamma_kgf_m3"])
    q0 = float(so.get("q0_kgf_m2") or 0.0)
    D, Dc, pb, Sb = g["D_m"], g["Dc_m"], g["perimetro_m"], g["area_m2"]
    pesos = g["Pf_kgf"] + g["Psc_kgf"] + g["PS_kgf"]
    Td = cg["V_kgf"] * pacote["coef_geo"]
    regimes = []
    if cat == 1:
        R = pb / 8
        k = grenoble_coefs(phi, 180 / 16, D / R)
        if D <= Dc:
            Q = pb * D * (coh * k["Mc"] + gam * D * k["Mphi_gamma"] + q0 * k["Mq"]) + pesos
            regimes.append(_gr_regime("Categoria 1, D ≤ Dc", Q, Td, fs_min, dict(k, alfa_graus=11.25, R_m=R, D_R=D / R)))
        else:
            Q = pb * Dc * (coh * k["Mc"] + gam * Dc * k["Mphi_gamma"] + (q0 + gam * (D - Dc)) * k["Mq"]) + pesos
            regimes.append(_gr_regime("Categoria 1, D > Dc", Q, Td, fs_min, dict(k, alfa_graus=11.25, R_m=R, D_R=D / R)))
    else:
        R = pb / (2 * math.pi)
        tipo_txt = str(so.get("tipo", "arenoso")).strip().lower()
        if tipo_txt not in GRENOBLE_TIPOS:
            raise ValueError(f"tipo de solo {so.get('tipo')!r}: use arenoso (não coesivo) ou argiloso (coesivo)")
        tipo = GRENOBLE_TIPOS[tipo_txt]
        if tipo == "argiloso":
            alfa = -phi / 4
            k = grenoble_coefs(phi, alfa, D / R)
            Q = pb * D * (coh * k["Mc"] + gam * D * k["Mphi_gamma"] + q0 * k["Mq"]) + pesos
            nome = "Categoria 2, ruptura generalizada (argiloso, α = −φ/4)"
        else:
            alfa = -phi
            k = grenoble_coefs(phi, alfa, D / R)
            Q = pb * D * (gam * D * k["Mphi_gamma"]) + pesos
            nome = "Categoria 2, ruptura generalizada (arenoso, α = −φ)"
        regimes.append(_gr_regime(nome, Q, Td, fs_min, dict(k, alfa_graus=alfa, R_m=R, D_R=D / R)))
        Mphi = grenoble_mphi_circular(phi)
        Q = Sb * Mphi * (gam * D * math.tan(_gr_rad(phi)) + coh) + g["Pf_kgf"]
        regimes.append(_gr_regime("Categoria 2, ruptura localizada (placa circular)", Q, Td, fs_min, {"Mphi_localizada": Mphi}))
    gov = min(regimes, key=lambda r: r["fs"])
    detalhe = {"categoria": cat, "D_m": D, "Dc_m": Dc, "condicao": g["condicao"], "perimetro_m": pb, "area_m2": Sb,
               "Pf_kgf": g["Pf_kgf"], "Psc_kgf": g["Psc_kgf"], "PS_kgf": g["PS_kgf"], "Td_kgf": Td, "FS_min": fs_min,
               "Qft_kgf": gov["Qft_kgf"], "regime": gov["nome"], "regimes": regimes}
    passos = ["Td = V × " + f"{pacote['coef_geo']:g}".replace(".", ",") + " (V digitado)",
              "Placa retangular: pb = 2(B + L), com B e L do bloco de solo-cimento",
              ("Categoria 1: R = pb/8, α = π/16; ramo por D × Dc" if cat == 1 else
               "Categoria 2: R = pb/(2π); calcula a ruptura generalizada (com D) e a localizada (Mφ circular) e fica com o menor"),
              "FS = Qft / Td ≥ " + f"{fs_min:g}".replace(".", ",")]
    return {"fs": gov["fs"], "atende": gov["atende"], "hipotese": gov["nome"],
            "hipoteses": [{"nome": r["nome"], "fs": r["fs"], "atende": r["atende"]} for r in regimes],
            "detalhe": detalhe, "passos": passos, "campos": {"FS_arrancamento": gov["fs"], "regime_arrancamento": gov["nome"]},
            **({"informacao": "V = 0: sem tração vertical no estai"} if not Td > 0 else {})}


if "registrar" in globals():
    registrar({"id": "vl.arrancamento.grenoble", "tipos": ["viga_l"], "esforco": "arrancamento", "nome": "Grenoble",
               "descricao": "Arrancamento da viga L como placa retangular · Grenoble (Martin; Biarez e Barraud)",
               "fonte": "VIGA L.xlsm (linhas 36–85); Fundações para LT – Dimensionamento e Execução, PDF p.67–98",
               "situacao": "método novo, validar", "padrao": True, "relatorio": True, "ordem": 10, "precisa": []}, calc_vl_arrancamento_grenoble)
