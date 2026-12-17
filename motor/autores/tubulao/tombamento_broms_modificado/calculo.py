# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao/tombamento_broms_modificado/validar.py
# Tubulões · tombamento · Broms modificado (solos coesivos) — reproduz a seção 3a da planilha ARAXA
# '09-CCCC-TUBULÃO - RXXg.xlsm' (abas TEMPLATE-T-*, linhas 156–215). A planilha não cita referência bibliográfica.
#
# Notação da planilha: λ = cu·D (kgf/m); A = 33·λ·D/2 (resistência da faixa 0–3D, rampa de 2λ a 9λ); HR = γf·H;
# G = afloramento máximo; Lent = comprimento enterrado; FS = Lent / Lmín (razão de comprimentos, como na planilha).
import math


def broms_mod_lmin(cu, D, G, HR, gf, hipotese, gf_duplo=True):
    """Lmín (m) e valores intermediários de uma hipótese de carga, para o caso ('1a', '2a' ou '4a') já escolhido.
    gf_duplo=True reproduz a célula B173 da planilha, que aplica γf de novo sobre HR no 'n' da 1ª hipótese."""
    lam = cu * D
    A = 33 * lam * D / 2
    if hipotese == "1a":
        n = ((2 * ((gf if gf_duplo else 1.0) * HR)) - 33 * lam * D) / (18 * lam)
        f = 3 * D + n
        yp = (13 * D ** 2 + 11 * D * n + 3 * n ** 2) / (11 * D + 6 * n)
        lmin = f + 2 * math.sqrt(HR * (G + f - yp) / (9 * lam))
        return lmin, {"n": n, "f": f, "yp": yp}
    if hipotese == "2a":
        f = (6 / (7 * cu)) * (math.sqrt(lam ** 2 + 7 * HR * cu / 6) - lam)
        l2 = 7 * cu * f / 3 + 2 * lam
        yp = f * (4 * lam + l2) / (3 * (2 * lam + l2))
        m = 3 * D - f
        yq = m * (2 * l2 + 9 * lam) / (3 * (l2 + 9 * lam))
        Q = A - HR
        h = math.sqrt(Q ** 2 / (162 * lam ** 2) + (HR * (G + f - yp) - Q * yq) / (9 * lam))
        lmin = 3 * D - Q / (9 * lam) + 2 * h
        return lmin, {"f": f, "l_linha": l2, "yp": yp, "yq": yq, "h": h, "Q_kgf": Q,
                      "cond_esq": Q * yq + Q ** 2 / (18 * lam), "cond_dir": HR * (G + f - yp)}
    return 3 * D, {}                                        # 4ª hipótese: Lmín = 3D (atalho da planilha)


def broms_modificado(cu, D, G, Lent, gf, pares_H, gf_duplo=True):
    """pares_H: [(nome, H_kgf)] com H = máx(H compressão, H tração) de cada par de hipóteses, como na planilha.
    Escolha do caso (F19 da planilha): 1ª se A ≤ γf·Hmáx; senão 2ª se a condição dela vale em todas as hipóteses; senão 4ª."""
    lam, A = cu * D, 33 * cu * D * D / 2
    HRmax = gf * max(h for _, h in pares_H)
    if A <= HRmax:
        caso = "1a"
    else:
        ok2 = True
        for _, h in pares_H:
            _, d = broms_mod_lmin(cu, D, G, gf * h, gf, "2a")
            ok2 = ok2 and d["cond_esq"] <= d["cond_dir"]
        caso = "2a" if ok2 else "4a"
    linhas = []
    for nome, h in pares_H:
        lmin, d = broms_mod_lmin(cu, D, G, gf * h, gf, caso, gf_duplo)
        linhas.append({"hipotese": nome, "H_kgf": h, "HR_kgf": gf * h, "Lmin_m": lmin, "fs": Lent / lmin, **d})
    gov = min(linhas, key=lambda x: x["fs"])
    return {"caso": caso, "lambda_kgf_m": lam, "A_kgf": A, "HR_max_kgf": HRmax, "Lent_m": Lent, "linhas": linhas, "governa": gov}


def _pares(pacote):
    comp, trac = pacote["cargas_compressao"], pacote["cargas_tracao"]
    n = max(len(comp), len(trac))
    pares = []
    for i in range(n):
        c = comp[i] if i < len(comp) else None
        t = trac[i] if i < len(trac) else None
        hc = c["horizontal_kgf"] if c else 0.0
        ht = t["horizontal_kgf"] if t else 0.0
        nome = (c if hc > ht or not t else t)["hipotese"]      # como a planilha: IF(HRC > HRT; hip. de compressão; de tração)
        pares.append((str(nome), max(hc, ht)))
    return pares


def _calc_broms_mod(pacote):
    solo, geo, mat = pacote["solo"], pacote["geometria"], pacote["materiais"]
    cu = solo.get("coesao_kgf_m2") or 0.0
    if cu <= 0:
        return {"fs": None, "atende": "NA", "hipotese": "", "hipoteses": [], "detalhe": {}, "campos": {}, "passos": [],
                "nao_aplica": "solo sem coesão (o Broms modificado da planilha é o ramo de solos coesivos)"}
    D, G, Lent, gf = geo["diametro_m"], geo["afloramento_max_m"], geo["comprimento_enterrado_m"], mat["coef_geotecnico"]
    r = broms_modificado(cu, D, G, Lent, gf, _pares(pacote))
    sem_duplo = broms_modificado(cu, D, G, Lent, gf, _pares(pacote), gf_duplo=False) if r["caso"] == "1a" else None
    fs = r["governa"]["fs"]
    atende = "ATENDE" if fs > 1.0 else "NÃO ATENDE"           # planilha: IF(MIN(FS) > 1; "OK"; "X")
    nome_caso = {"1a": "1ª hipótese (A ≤ HR)", "2a": "2ª hipótese (A > HR)", "4a": "4ª hipótese (Lmín = 3D)"}[r["caso"]]
    detalhe = {"caso": nome_caso, "cu_kgf_m2": cu, "D_m": D, "G_max_m": G, "Lent_m": Lent, "gamma_f": gf,
               "lambda_kgf_m": r["lambda_kgf_m"], "A_kgf": r["A_kgf"], "HR_max_kgf": r["HR_max_kgf"],
               "Lmin_m": r["governa"]["Lmin_m"],
               "hipoteses": [{k: x[k] for k in ("hipotese", "H_kgf", "HR_kgf", "Lmin_m", "fs")} for x in r["linhas"]]}
    if sem_duplo:
        detalhe["fs_sem_gamma_f_duplo"] = sem_duplo["governa"]["fs"]
    passos = ["λ = cu·D; A = 33·λ·D/2; HR = γf·H",
              "1ª hipótese (A ≤ HR): n = (2·γf·HR − 33·λ·D)/(18·λ); f = 3D + n; yp = (13D² + 11D·n + 3n²)/(11D + 6n); "
              "Lmín = f + 2·√(HR·(G + f − yp)/(9λ))",
              "2ª hipótese (A > HR): f = 6/(7cu)·(√(λ² + 7·HR·cu/6) − λ); l' = 7cu·f/3 + 2λ; yp = f(4λ + l')/(3(2λ + l')); "
              "yq = (3D − f)(2l' + 9λ)/(3(l' + 9λ)); Q = A − HR; h = √(Q²/(162λ²) + (HR(G + f − yp) − Q·yq)/(9λ)); "
              "Lmín = 3D − Q/(9λ) + 2h",
              "4ª hipótese: Lmín = 3D",
              "FS = Lent / Lmín (atende se FS > 1)"]
    return {"fs": fs, "atende": atende, "hipotese": r["governa"]["hipotese"],
            "hipoteses": [{"nome": x["hipotese"], "fs": x["fs"], "atende": "ATENDE" if x["fs"] > 1.0 else "NÃO ATENDE"} for x in r["linhas"]],
            "detalhe": detalhe, "campos": {}, "passos": passos,
            "informacao": nome_caso + " · FS em comprimento (Lent/Lmín), como a planilha"}


def calc_tsb_tombamento_broms_mod(pacote):
    return _calc_broms_mod(pacote)


def calc_tcb_tombamento_broms_mod(pacote):
    return _calc_broms_mod(pacote)


if "registrar" in globals():
    for _t, _fn in (("tsb", calc_tsb_tombamento_broms_mod), ("tcb", calc_tcb_tombamento_broms_mod)):
        registrar({"id": f"{_t}.tombamento.broms_mod", "esforco": "tombamento",
                   "tipos": ["tubulao_sem_base" if _t == "tsb" else "tubulao_com_base"], "nome": "Broms modificado (argila)",
                   "fonte": "Planilha ARAXA 09-CCCC-TUBULÃO - RXXg, seção 3a (sem referência bibliográfica)",
                   "situacao": "método novo, validar", "padrao": False,
                   "relatorio": True, "ordem": 25, "precisa": []}, _fn)
