"""Dimensionamento automático: procura, por solo, a geometria de menor profundidade que atende.

Etapa 1 (geotecnia, rápida) filtra as geometrias da grade em ordem de escolha; etapa 2 roda o
cálculo completo (armaduras e verificações estruturais) só nas candidatas, até achar a adotada.
"""
import json
import math
from pathlib import Path
from typing import Callable, Iterator

from .erros import NaoAtende

PADRAO = json.loads((Path(__file__).with_name("padrao_araxa.json")).read_text(encoding="utf-8"))

# chaves do solo da sapata (formato v1) que a busca define
GEOMETRIA_SAPATA = ("A", "a", "La", "Lb", "Lf")
# falhas da sapata que se resolvem aumentando La (altura da base)
FALHAS_DA_BASE = {"puncao", "rigidez"}
CODIGOS_DA_BASE = {"fora_tabela_kc", "geometria_invalida"}
# falhas geotécnicas que melhoram com mais peso (La ou `a` maiores): a candidata merece a etapa 2
FALHAS_DE_PESO = {"tombamento", "arrancamento", "deslizamento", "rigidez"}
# falhas que não mudam trocando `a` nem subindo La (D = La + Lf fica constante): descarta a candidata de uma vez
CODIGOS_SEM_SAIDA = {"metodo_nao_disponivel"}


def _motor(tipo):
    from . import api
    return api.MOTORES[tipo]


def _passos(ini, fim, passo):
    n = int(math.floor(round((fim - ini) / passo, 9)))
    if n < 0:
        return []
    return [round(ini + i * passo, 4) for i in range(n + 1)]


def _teto(x, passo):
    return round(math.ceil(round(x / passo, 9)) * passo, 4)


def solo_entrada_de(entrada: dict, solo: str) -> dict:
    """O que não varia na busca para `solo`, a partir da entrada no formato v1 (com padrões ARAXA onde faltar)."""
    tipo = entrada["tipo"]
    if tipo == "sapata":
        s = next(dict(x) for x in entrada["solos"] if x["nome"] == solo)
        for k in GEOMETRIA_SAPATA:
            s.pop(k, None)
        s.setdefault("Lb", PADRAO["sapata"]["Lb"])
        return s
    g = dict(entrada.get("geometrias", {}).get(solo, {}))
    se = {"afloramento_min_m": g.get("afloramento_min_m", 0.0), "afloramento_max_m": g.get("afloramento_max_m", 0.0)}
    if tipo == "tubulao_com_base":
        se["profundidade_tensao_admissivel"] = g.get("profundidade_tensao_admissivel", "fuste")
        se["altura_rodape_m"] = g.get("altura_rodape_m", PADRAO["tubulao_com_base"]["altura_rodape_m"])
        se["angulo_base_graus"] = g.get("angulo_base_graus", PADRAO["tubulao_com_base"]["angulo_base_graus"])
    return se


def _la_minimo(A, a, Lb, passo):
    return max(passo, _teto((A - a) / 3 - Lb, passo))


def _sapata(A, a, La, Lb, prof):
    return {"A": A, "a": a, "La": La, "Lb": Lb, "Lf": round(prof - La - Lb, 4)}


def geometrias(tipo: str, solo_entrada: dict, grade: dict) -> Iterator[dict]:
    """Geometrias válidas na ordem de escolha: profundidade, depois D (ou A), depois Db."""
    if tipo == "sapata":
        Lb, a0 = solo_entrada["Lb"], grade["a_opcoes"][0]
        for prof in _passos(grade["prof_min"], grade["prof_max"], grade["prof_passo"]):
            for A in _passos(grade["A_min"], grade["A_max"], grade["A_passo"]):
                if A <= a0:
                    continue
                La = _la_minimo(A, a0, Lb, grade["La_passo"])
                if prof - La - Lb < 0.10 - 1e-9:
                    continue
                yield _sapata(A, a0, La, Lb, prof)
        return
    base = {"afloramento_min_m": solo_entrada["afloramento_min_m"], "afloramento_max_m": solo_entrada["afloramento_max_m"]}
    for L in _passos(grade["L_min"], grade["L_max"], grade["L_passo"]):
        for D in grade["D"]:
            if tipo == "tubulao_sem_base":
                yield dict(base, diametro_m=D, comprimento_enterrado_m=L)
                continue
            Gb = _motor(tipo).Geometria
            for Db in _passos(D + grade["Db_folga_min"], grade["Db_max"], grade["Db_passo"]):
                g = dict(base, diametro_m=D, diametro_base_m=Db, comprimento_enterrado_m=L,
                         altura_rodape_m=solo_entrada["altura_rodape_m"], angulo_base_graus=solo_entrada["angulo_base_graus"])
                try:
                    Gb(**g)
                except NaoAtende:
                    continue
                yield dict(g, profundidade_tensao_admissivel=solo_entrada["profundidade_tensao_admissivel"])


def _prof(g):
    return round(g["La"] + g["Lb"] + g["Lf"], 4)


def _chave_d(tipo, g):
    return g["A"] if tipo == "sapata" else g["diametro_m"]


def _tentar(m, ctx, solo, g, etapa):
    try:
        return m.verificar_solo(ctx, solo, g, etapa), None
    except NaoAtende as ex:
        return None, ex


def _reprovadas(r):
    return {k for k, v in r["verificacoes"].items() if not v["atende"]}


def _completa_sapata(m, ctx, solo, solo_entrada, g0, grade):
    """Tenta a candidata (A, profundidade) com `a` crescente e, para cada `a`, La subindo a partir do mínimo de rigidez.

    La sobe enquanto a falha melhora com ele: na geotecnia (rápida), as que dependem do peso; no cálculo completo,
    as da base. Fuste curto ou falha de fuste passam para o próximo `a` (La maior só encurta o fuste).
    Devolve (geometria, resultado, erro) da última tentativa.
    """
    prof = round(g0["La"] + g0["Lb"] + g0["Lf"], 4)
    ultimo = (g0, None, None)
    for a in sorted(grade["a_opcoes"]):
        if a >= g0["A"]:
            break
        La = _la_minimo(g0["A"], a, g0["Lb"], grade["La_passo"])
        while prof - La - g0["Lb"] >= 0.10 - 1e-9:
            g = _sapata(g0["A"], a, La, g0["Lb"], prof)
            if m.fuste_insuficiente(ctx, solo, g):
                break
            rg, ex = _tentar(m, ctx, solo, g, "geotecnia")
            if ex is not None and ex.codigo in CODIGOS_SEM_SAIDA:
                return (g, None, ex)
            if rg is not None and not rg["atende"]:
                ultimo = (g, rg, None)
                if _reprovadas(rg) <= FALHAS_DE_PESO:
                    La = round(La + grade["La_passo"], 4)
                    continue
                break
            if ex is not None:
                ultimo = (g, None, ex)
                if ex.codigo in CODIGOS_DA_BASE:
                    La = round(La + grade["La_passo"], 4)
                    continue
                break
            r, ex = _tentar(m, ctx, solo, g, "completa")
            ultimo = (g, r, ex)
            if r is not None and r["atende"]:
                return ultimo
            base = (ex is not None and ex.codigo in CODIGOS_DA_BASE) or (r is not None and _reprovadas(r) <= FALHAS_DA_BASE)
            if not base:
                break
            La = round(La + grade["La_passo"], 4)
    return ultimo


def _motivo(tipo, g, r, ex):
    if ex is not None:
        codigo, verif, fs = ex.codigo, None, None
    else:
        codigo, verif, fs = "nao_atende", r["governa"]["verificacao"], r["governa"]["fs"]
    sug = "tubulao_com_base" if tipo == "tubulao_sem_base" and verif in ("arrancamento", "compressao") else None
    return {"codigo": codigo, "verificacao": verif, "fs": fs, "geometria": g, "sugestao": sug}


def _completa(tipo, m, ctx, solo, solo_entrada, g, grade):
    if tipo == "sapata":
        return _completa_sapata(m, ctx, solo, solo_entrada, g, grade)
    r, ex = _tentar(m, ctx, solo, g, "completa")
    return g, r, ex


def dimensionar_solo(tipo: str, ctx, solo: str, solo_entrada: dict, grade: dict,
                     progresso: Callable[[float], None] | None = None) -> dict:
    m = _motor(tipo)
    todas = list(geometrias(tipo, solo_entrada, grade))
    chaves = {_chave_d(tipo, g) for g in todas}
    adotada, alternativas, vistas = None, [], set()
    # sapata: profundidades em que nem o maior `a` (menor La mínimo, maior fuste) comporta o fuste;
    # A maior na mesma profundidade só aumenta o La mínimo e encurta o fuste, então o resto da profundidade cai junto
    sem_fuste, a_max = set(), max(grade.get("a_opcoes") or [0])
    for i, g in enumerate(todas):
        r = None
        if tipo == "sapata" and _prof(g) not in sem_fuste:
            g_amax = _sapata(g["A"], a_max, _la_minimo(g["A"], a_max, g["Lb"], grade["La_passo"]), g["Lb"], _prof(g)) \
                if a_max < g["A"] else g
            if g_amax["Lf"] < 0.10 - 1e-9 or m.fuste_insuficiente(ctx, solo, g_amax):
                sem_fuste.add(_prof(g))
        if not (tipo == "sapata" and _prof(g) in sem_fuste):
            r, _ = _tentar(m, ctx, solo, g, "geotecnia")
        candidata = r is not None and (r["atende"] or (tipo == "sapata" and _reprovadas(r) <= FALHAS_DE_PESO))
        if candidata:
            if adotada is None:
                gc, rc, _ = _completa(tipo, m, ctx, solo, solo_entrada, g, grade)
                if rc is not None and rc["atende"]:
                    adotada = {"geometria": gc, "verificacao": rc}
                    vistas.add(_chave_d(tipo, gc))
            elif r["atende"] and _chave_d(tipo, g) not in vistas:
                alternativas.append({"geometria": g, "verificacao": r})
                vistas.add(_chave_d(tipo, g))
        if progresso:
            progresso((i + 1) / len(todas))
        if adotada is not None and (len(alternativas) >= 4 or vistas >= chaves):
            break
    if progresso:
        progresso(1.0)
    if adotada is not None:
        return {"adotada": adotada, "alternativas": alternativas, "motivo": None}
    if not todas:
        return {"adotada": None, "alternativas": [],
                "motivo": {"codigo": "nao_atende", "verificacao": None, "fs": None, "geometria": None, "sugestao": None}}
    # o motivo vem sempre da maior geometria da grade
    g = todas[-1]
    r, ex = _tentar(m, ctx, solo, g, "geotecnia")
    if r is not None and r["atende"]:
        g, r, ex = _completa(tipo, m, ctx, solo, solo_entrada, g, grade)
    return {"adotada": None, "alternativas": [], "motivo": _motivo(tipo, g, r, ex)}
