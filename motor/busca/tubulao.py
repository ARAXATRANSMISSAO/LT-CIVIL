"""Dimensão ótima dos tubulões (sem base e com base), na versão 1 — adaptada da busca da 2.0 (2.0/motor/fundacoes/busca.py).

Este arquivo é carregado junto com o motor (lista PARTES de motor/tubulao_sem_base.py e motor/tubulao_com_base.py) e usa
as classes e os autores dele (Geometria, Solo, Materiais, Carga, verificar_compressao, verificar_tombamento,
verificar_arrancamento_grenoble, rodar).

Por solo, percorre as geometrias da grade em ordem de escolha — menor L enterrado, depois menor D (e menor Db no tubulão
com base) — e:
  1. faz a geotecnia (compressão, tombamento e arrancamento pelos autores do relatório), que é rápida;
  2. na primeira que passa, roda o cálculo completo (o mesmo `rodar`, com armaduras N1/N2 e cisalhamento);
     se o cálculo completo atende, é a adotada; senão segue para a próxima.
Depois da adotada, lista até 4 alternativas com outros diâmetros (só geotecnia; o cálculo completo sai ao usá-las).
Se nada atende, devolve o motivo na maior geometria da grade.
"""
import copy as _copy
import json as _json
import math as _math

GRADE_TUBULAO = {"D": [0.6, 0.8, 1.0, 1.2], "L_min": 2.0, "L_max": 12.0, "L_passo": 0.5,
                 "Db_folga_min": 0.5, "Db_max": 3.0, "Db_passo": 0.5}
VERIFICACOES_GEO = ("compressao", "tombamento", "arrancamento")
MAX_ALTERNATIVAS = 4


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
    fs = {"compressao": (r["sigma_admissivel_kgf_cm2"] / r["sigma_solicitante_kgf_cm2"]) if r["sigma_solicitante_kgf_cm2"] > 0 else None,
          "tombamento": r.get("fs_tombamento"), "arrancamento": r.get("fs_arrancamento")}
    reprovadas = [k for k in VERIFICACOES_GEO if r.get(k) != "ATENDE"]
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
    reprov = [k for k in ("compressao", "tombamento", "arrancamento", "cisalhamento") if r.get(k) != "ATENDE"]
    if r.get("faixa_espacamento_n1") == "REVER":
        reprov.append("espacamento_n1")
    return {"atende": not reprov, "reprovadas": reprov,
            "n1": "%s Ø %s" % (r.get("quantidade_barras"), r.get("bitola_longitudinal_mm")),
            "n2": "Ø %s c/%s" % (r.get("bitola_estribo_adotada_mm"), r.get("espacamento_estribo_adotado_cm")),
            "fs": {"compressao": (r["sigma_admissivel_kgf_cm2"] / r["sigma_solicitante_kgf_cm2"]) if r.get("sigma_solicitante_kgf_cm2", 0) > 0 else None,
                   "tombamento": r.get("fs_tombamento"), "arrancamento": r.get("fs_arrancamento"), "cisalhamento": r.get("fs_cisalhamento")}}


def _volume(g):
    geo = Geometria(**g)
    if _tem_base():
        return geo.volume_concreto_m3(g["afloramento_max_m"])
    return geo.area_m2 * (g["comprimento_enterrado_m"] + g["afloramento_max_m"])


def _buscar_solo(e, solo, fatores, base, mat, cc, ct, grade):
    todas = list(_geometrias_busca(base, grade))
    prof_tensao = base.get("profundidade_tensao_admissivel", "fuste")
    adotada, alternativas, vistos, completas = None, [], set(), 0
    diametros = {g["diametro_m"] for g in todas}
    for g in todas:
        try:
            rg = _geotecnia(solo, g, fatores, mat, cc, ct)
        except Exception:
            continue
        if not rg["atende"]:
            continue
        if adotada is None:
            rc = _completa(e, solo.nome, g, prof_tensao)
            completas += 1
            if rc["atende"]:
                adotada = {"geometria": g, "volume_m3": _volume(g), "geotecnia": rg, "completa": rc}
                vistos.add(g["diametro_m"])
        elif g["diametro_m"] not in vistos:
            alternativas.append({"geometria": g, "volume_m3": _volume(g), "geotecnia": rg})
            vistos.add(g["diametro_m"])
        if adotada is not None and (len(alternativas) >= MAX_ALTERNATIVAS or vistos >= diametros):
            break
    if adotada is not None:
        return {"adotada": adotada, "alternativas": alternativas, "motivo": None, "testadas_completas": completas}
    if not todas:
        return {"adotada": None, "alternativas": [], "motivo": {"texto": "Nenhuma geometria válida na grade."}}
    # o motivo vem da maior geometria da grade
    g = todas[-1]
    try:
        rg = _geotecnia(solo, g, fatores, mat, cc, ct)
    except Exception as ex:
        return {"adotada": None, "alternativas": [], "motivo": {"texto": str(ex), "geometria": g}}
    if rg["atende"]:
        rc = _completa(e, solo.nome, g, prof_tensao)
        txt = rc.get("erro") or ("não atende: " + ", ".join(rc.get("reprovadas", [])))
        return {"adotada": None, "alternativas": [], "motivo": {"texto": "Na maior geometria da grade, o cálculo completo " + txt, "geometria": g}}
    sug = " Tente o tubulão com base." if not _tem_base() and set(rg["reprovadas"]) & {"compressao", "arrancamento"} else ""
    return {"adotada": None, "alternativas": [], "motivo": {"texto": "Na maior geometria da grade não atende: " + ", ".join(rg["reprovadas"]) + "." + sug, "geometria": g}}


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
