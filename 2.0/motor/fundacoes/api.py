"""Ponto único de entrada que a tela (Pyodide, num Web Worker) chama.

- padrao_araxa()                         valores do Padrão ARAXA e limites da busca
- verificar(entrada)                     modo "verificar geometria" (saída igual à da versão 1)
- dimensionar(entrada, progresso)        busca automática, solo a solo
- completar_alternativa(entrada, solo, geometria)   cálculo completo de uma alternativa da lista
- verificar_autores(entrada)             autores de cada esforço por solo (memória de cálculo)
"""
import contextlib
import copy
import io
from typing import Callable

from . import busca, sapata, tubulao_com_base, tubulao_sem_base
from .comum import _limpa
from .erros import NaoAtende, nome_do_erro
from .tubulao_comum import _padronizar_transpasse

MOTORES = {"sapata": sapata, "tubulao_sem_base": tubulao_sem_base, "tubulao_com_base": tubulao_com_base}


def padrao_araxa() -> dict:
    return copy.deepcopy(busca.PADRAO)


def verificar(entrada: dict) -> dict:
    """Modo "verificar geometria": a geometria digitada em `entrada` é só verificada (saída igual à da versão 1)."""
    with contextlib.redirect_stdout(io.StringIO()):
        return MOTORES[entrada["tipo"]].verificar(entrada)


def _transpasse(tipo, solos):
    linhas = {n: d["adotada"]["verificacao"]["linha"] for n, d in solos.items() if d["adotada"]}
    if not linhas:
        return None
    if tipo == "sapata":
        sapata._padronizar_transpasses(linhas)
        cm = max(l["N1_transpasse_cm"] for l in linhas.values())
        solo = next(n for n, l in linhas.items() if l.get("N1_transpasse_calculado_cm") == cm)
        return {"cm": cm, "solo": solo,
                "N3_cm": max(l["N3_transpasse_cm"] for l in linhas.values()),
                "N4_cm": max(l["N4_transpasse_cm"] for l in linhas.values())}
    _padronizar_transpasse(linhas)
    l0 = next(iter(linhas.values()))
    return {"cm": l0["transpasse_cm"], "solo": l0["transpasse_definido_pelo_solo"]}


def dimensionar(entrada: dict, progresso: Callable[[dict], None] | None = None) -> dict:
    tipo = entrada["tipo"]
    grade = entrada.get("grade") or busca.PADRAO["grade"]
    solos, erros = {}, {}
    with contextlib.redirect_stdout(io.StringIO()):
        ctx = MOTORES[tipo].preparar(entrada)
        nomes = entrada.get("solos_dimensionar") or list(ctx.nomes)
        for nome in nomes:
            avisar = (lambda f, n=nome: progresso({"solo": n, "fracao": f})) if progresso else None
            try:
                solos[nome] = busca.dimensionar_solo(tipo, ctx, nome, busca.solo_entrada_de(entrada, nome), grade, avisar)
            except Exception as ex:
                erros[nome] = f"{nome_do_erro(ex)}: {ex}"
                if progresso:
                    progresso({"solo": nome, "fracao": 1.0})
        transpasse = _transpasse(tipo, solos)
    return _limpa({"solos": solos, "transpasse": transpasse, "erros": erros})


def verificar_autores(entrada: dict) -> dict:
    """Para a memória: por solo, os esforços que têm autores, com o resultado de cada autor e qual vale.
    O perfil completo do Winkler fica de fora (só os valores principais)."""
    m = MOTORES[entrada["tipo"]]
    solos, erros = {}, {}
    with contextlib.redirect_stdout(io.StringIO()):
        ctx = m.preparar(entrada)
        for nome in ctx.nomes:
            geo = entrada.get("geometrias", {}).get(nome, {}) if entrada["tipo"] != "sapata" else {}
            try:
                v = m.verificar_solo(ctx, nome, geo, "completa")["verificacoes"]
            except Exception as ex:
                erros[nome] = f"{nome_do_erro(ex)}: {ex}"
                continue
            out = {}
            for esf, x in v.items():
                if "autores" not in x:
                    continue
                x = copy.deepcopy(x)
                for a in x["autores"].values():
                    a.pop("perfil", None)
                out[esf] = x
            solos[nome] = out
    return _limpa({"solos": solos, "erros": erros})


def completar_alternativa(entrada: dict, solo: str, geometria: dict) -> dict:
    m = MOTORES[entrada["tipo"]]
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            return _limpa(m.verificar_solo(m.preparar(entrada), solo, geometria, "completa"))
        except NaoAtende as ex:
            return {"atende": False, "motivo": {"codigo": ex.codigo, "detalhe": _limpa(ex.detalhe), "mensagem": str(ex)}}
