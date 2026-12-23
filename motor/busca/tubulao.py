"""Dimensão ótima dos tubulões (sem base e com base), na versão 1 — adaptada da busca da 2.0 (2.0/motor/fundacoes/busca.py).

Este arquivo é carregado junto com o motor (lista PARTES de motor/tubulao_sem_base.py e motor/tubulao_com_base.py) e usa
as classes e os autores dele (Geometria, Solo, Materiais, Carga, verificar_compressao, verificar_tombamento,
verificar_arrancamento_grenoble, rodar).

Critério ARAXA de geometria ótima: a área de aço calculada (As,calc) próxima da mínima (As,mín), com o menor diâmetro
possível. Por solo:
  1. para cada diâmetro D, do menor para o maior, acha a geometria de menor profundidade (L, e menor Db no tubulão com
     base) que atende tudo: geotecnia rápida pelos autores do relatório e, na primeira que passa, o cálculo completo
     (o mesmo `rodar`: armaduras N1/N2 e cisalhamento);
  2. adotada = o menor D em que As,calc ≤ As,mín (a armadura mínima governa: não sobra aço);
     se nenhum D chega lá, o D com As,calc / As,mín mais perto de 1;
  3. os outros diâmetros que atendem ficam como alternativas, também com o cálculo completo.
Se nenhum diâmetro atende, devolve o motivo na maior geometria da grade.
"""
import copy as _copy
import json as _json
import math as _math

GRADE_TUBULAO = {"D": [0.6, 0.8, 1.0, 1.2], "L_min": 2.0, "L_max": 12.0, "L_passo": 0.5,
                 "Db_folga_min": 0.5, "Db_max": 3.0, "Db_passo": 0.5}
VERIFICACOES_GEO = ("compressao", "tombamento", "arrancamento")
FALHAS_COMPLETAS_POR_D = 3   # falhas seguidas no cálculo completo (armadura) antes de desistir do diâmetro


def _passos_busca(ini, fim, passo):
    n = int(_math.floor(round((fim - ini) / passo, 9)))
    return [round(ini + i * passo, 4) for i in range(n + 1)] if n >= 0 else []


def _tem_base():
    return "diametro_base_m" in Geometria.__dataclass_fields__


def _geometrias_busca(base, grade):
    """Geometrias válidas em ordem de escolha (L, D, Db). `base`: o que não varia (afloramentos, rodapé, ângulo)."""
    fixos = {"afloramento_min_m": float(base.get("afloramento_min_m", 0.0)), "afloramento_max_m": float(base.get("afloramento_max_m", 0.0))}
    for L in _passos_busca(grade["L_min"], grade["L_max"], grade["L_passo"]):
        for D in grade["D"]:
            if not _tem_base():
                yield dict(fixos, diametro_m=D, comprimento_enterrado_m=L)
                continue
            for Db in _passos_busca(D + grade["Db_folga_min"], grade["Db_max"], grade["Db_passo"]):
                g = dict(fixos, diametro_m=D, diametro_base_m=Db, comprimento_enterrado_m=L,
                         altura_rodape_m=float(base.get("altura_rodape_m", 0.2)), angulo_base_graus=float(base.get("angulo_base_graus", 60.0)))
                try:
                    Geometria(**g)
                except Exception:
                    continue
                yield g


def _geotecnia(solo, g, fatores, mat, cc, ct):
    geo = Geometria(**g)
    r = {}
    r.update(verificar_compressao(solo, geo, mat, fatores, cc))
    r.update(verificar_tombamento(solo, geo, mat, fatores, cc + ct))
    r.update(verificar_arrancamento_grenoble(solo, geo, mat, ct))
    fs = {"compressao": (r["sigma_admissivel_kgf_cm2"] / r["sigma_solicitante_kgf_cm2"]) if (r.get("sigma_solicitante_kgf_cm2") or 0) > 0 else None,
          "tombamento": r.get("fs_tombamento"), "arrancamento": r.get("fs_arrancamento")}
    # estai (sem hipótese de compressão): a compressão é NA e não entra na escolha (E13, 23/12)
    reprovadas = [k for k in VERIFICACOES_GEO if r.get(k) != "ATENDE" and (cc or k != "compressao")]
    return {"atende": not reprovadas, "reprovadas": reprovadas, "fs": fs, "status": {k: r.get(k) for k in VERIFICACOES_GEO}}


def _completa(e, solo_nome, g, prof_tensao):
    """Cálculo completo (o mesmo do botão Calcular) só deste solo com a geometria `g`."""
    e2 = _copy.deepcopy(e)
    e2.pop("modo", None); e2.pop("solos_busca", None); e2.pop("grade", None)
    e2["solos"] = [s for s in e["solos"] if s["nome"] == solo_nome]
    gg = dict(g)
    if _tem_base():
        gg["profundidade_tensao_admissivel"] = prof_tensao
    e2["geometrias"] = {solo_nome: gg}
    res = _json.loads(rodar(_json.dumps(e2)))
    r = res["resultados"].get(solo_nome)
    if r is None:
        return {"atende": False, "erro": str(res["erros"].get(solo_nome, "erro no cálculo")).split(": ", 1)[-1]}
    reprov = [k for k in ("compressao", "tombamento", "arrancamento", "cisalhamento") if r.get(k) != "ATENDE" and (e["cargas_compressao"] or k != "compressao")]
    if r.get("faixa_espacamento_n1") == "REVER":
        reprov.append("espacamento_n1")
    asc, amin = r.get("As_calculada_cm2"), r.get("As_minima_cm2")
    return {"atende": not reprov, "reprovadas": reprov, "As_calculada_cm2": asc, "As_minima_cm2": amin,
            "razao_As": (asc / amin) if asc is not None and amin else None,
            "n1": "%s Ø %s" % (r.get("quantidade_barras"), r.get("bitola_longitudinal_mm")),
            "n2": "Ø %s c/%s" % (r.get("bitola_estribo_adotada_mm"), r.get("espacamento_estribo_adotado_cm")),
            "fs": {"compressao": (r["sigma_admissivel_kgf_cm2"] / r["sigma_solicitante_kgf_cm2"]) if (r.get("sigma_solicitante_kgf_cm2") or 0) > 0 else None,
                   "tombamento": r.get("fs_tombamento"), "arrancamento": r.get("fs_arrancamento"), "cisalhamento": r.get("fs_cisalhamento")}}


def _volume(g):
    geo = Geometria(**g)
    if _tem_base():
        return geo.volume_concreto_m3(g["afloramento_max_m"])
    return geo.area_m2 * (g["comprimento_enterrado_m"] + g["afloramento_max_m"])


def _melhor_do_diametro(e, solo, fatores, mat, cc, ct, geos, prof_tensao):
    """Menor profundidade (e menor Db) que atende tudo, para um diâmetro. Devolve (opção ou None, último motivo)."""
    falhas, motivo = 0, None
    for g in geos:
        try:
            rg = _geotecnia(solo, g, fatores, mat, cc, ct)
        except Exception:
            continue
        if not rg["atende"]:
            motivo = "geotecnia: " + ", ".join(rg["reprovadas"])
            continue
        rc = _completa(e, solo.nome, g, prof_tensao)
        if rc["atende"]:
            return {"geometria": g, "volume_m3": _volume(g), "geotecnia": rg, "completa": rc}, None
        motivo = rc.get("erro") or ("cálculo completo: " + ", ".join(rc.get("reprovadas", [])))
        falhas += 1
        if falhas >= FALHAS_COMPLETAS_POR_D:
            break
    return None, motivo


def _buscar_solo(e, solo, fatores, base, mat, cc, ct, grade):
    todas = list(_geometrias_busca(base, grade))
    prof_tensao = base.get("profundidade_tensao_admissivel", "fuste")
    opcoes, motivos = [], {}
    for D in sorted(grade["D"]):
        op, mot = _melhor_do_diametro(e, solo, fatores, mat, cc, ct, [g for g in todas if g["diametro_m"] == D], prof_tensao)
        if op is not None:
            opcoes.append(op)
        else:
            motivos[D] = mot or "nenhuma geometria válida na grade"
    if not opcoes:
        if not todas:
            return {"adotada": None, "alternativas": [], "motivo": {"texto": "Nenhuma geometria válida na grade."}}
        sug = " Tente o tubulão com base." if not _tem_base() and any("compressao" in str(m) or "arrancamento" in str(m) for m in motivos.values()) else ""
        txt = "; ".join("D %s m: %s" % (str(D).replace(".", ","), m) for D, m in motivos.items())
        return {"adotada": None, "alternativas": [], "motivo": {"texto": "Nenhum diâmetro atende até L = %s m. %s.%s" % (str(grade["L_max"]).replace(".", ","), txt, sug)}}
    # critério: menor D com As,calc ≤ As,mín; senão o de As,calc/As,mín mais perto de 1
    def razao(op):
        x = op["completa"].get("razao_As")
        return x if x is not None else float("inf")
    no_minimo = [op for op in opcoes if razao(op) <= 1.0 + 1e-9]
    adotada = no_minimo[0] if no_minimo else min(opcoes, key=lambda op: abs(razao(op) - 1.0))
    adotada["criterio"] = "As,calc ≤ As,mín no menor diâmetro" if no_minimo else "nenhum diâmetro chega à armadura mínima: As,calc mais próxima de As,mín"
    alternativas = [op for op in opcoes if op is not adotada]
    return {"adotada": adotada, "alternativas": alternativas, "motivo": None,
            "sem_solucao": {str(D): m for D, m in motivos.items()}}


def buscar_dimensao_otima(e):
    """Entrada no formato do `rodar` (mais "solos_busca" e "grade", opcionais). Devolve {"busca": {solo: resultado}}."""
    global PROFUNDIDADE_TENSAO_ADMISSIVEL
    grade = dict(GRADE_TUBULAO, **(e.get("grade") or {}))
    mat = Materiais(**e["materiais"])
    cc = [Carga(**c) for c in e["cargas_compressao"]]
    ct = [Carga(**c) for c in e["cargas_tracao"]]
    solos_in = [dict(x) for x in e["solos"]]
    ordem = {d["nome"]: d.pop("ordem", i) for i, d in enumerate(solos_in)}
    nomes = e.get("solos_busca") or [d["nome"] for d in solos_in]
    if _tem_base():
        PROFUNDIDADE_TENSAO_ADMISSIVEL = {k: v.get("profundidade_tensao_admissivel", "fuste") for k, v in e["geometrias"].items()}
    out, erros = {}, {}
    for d in solos_in:
        if d["nome"] not in nomes:
            continue
        try:
            solo = Solo(**d)
            out[solo.nome] = _buscar_solo(e, solo, fatores_solo(solo, ordem[solo.nome]), e["geometrias"].get(solo.nome, {}), mat, cc, ct, grade)
        except Exception as ex:
            erros[d["nome"]] = "%s: %s" % (type(ex).__name__, ex)
        if _tem_base():   # o rodar do cálculo completo troca o global; volta o de todos os solos
            PROFUNDIDADE_TENSAO_ADMISSIVEL = {k: v.get("profundidade_tensao_admissivel", "fuste") for k, v in e["geometrias"].items()}
    return {"busca": out, "erros": erros, "grade": grade}
