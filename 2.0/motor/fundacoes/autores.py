"""Autores (métodos de cálculo) de cada esforço geotécnico, por tipo de fundação.

O registro fica em autores.json, lido também pela tela. Nesta etapa cada esforço tem um autor só: o método que o
motor já calcula. Autores novos entram como `extras` ({esforço: {autor: verificação}}) sem mexer nos outros.
"""
import json
import math
from pathlib import Path

REGISTRO = json.loads(Path(__file__).with_name("autores.json").read_text(encoding="utf-8"))


def conservador(resultados: dict) -> str:
    """Autor que vale sem escolha do engenheiro: um que não atende, se houver; senão o de menor FS (nulo = +∞)."""
    ids = [i for i in resultados if not resultados[i].get("informativo")]   # informativo (Winkler) não governa
    if not ids:
        return next(iter(resultados))
    reprovados = [i for i in ids if not resultados[i].get("atende", True)]
    grupo = reprovados or ids
    com_fs = [i for i in grupo if resultados[i].get("fs") is not None]
    if not com_fs:
        return grupo[0]
    return min(com_fs, key=lambda i: resultados[i]["fs"] if resultados[i]["fs"] is not None else math.inf)


def aplicar(tipo: str, verificacoes: dict, escolhas: dict | None, extras: dict | None = None,
            registro: dict | None = None) -> dict:
    reg = (registro or REGISTRO).get(tipo, {})
    escolhas, extras = escolhas or {}, extras or {}
    for esf, lista in reg.items():
        if esf not in verificacoes or not lista:
            continue
        base = {k: v for k, v in verificacoes[esf].items() if k not in ("autor", "criterio", "autores")}
        resultados = {lista[0]["id"]: base}
        resultados.update(extras.get(esf, {}))
        escolha = escolhas.get(esf)
        if escolha:
            if escolha not in resultados:
                raise ValueError(f"Autor desconhecido para {esf}: {escolha}")
            if resultados[escolha].get("informativo"):
                raise ValueError(f"Autor {escolha} é informativo e não pode valer para {esf}")
            autor, criterio = escolha, "escolha"
        else:
            autor, criterio = conservador(resultados), "conservador"
        verificacoes[esf] = {**resultados[autor], "autor": autor, "criterio": criterio, "autores": resultados}
    return verificacoes
