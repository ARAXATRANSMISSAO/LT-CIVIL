"""Comparação com as planilhas validadas (fixtures locais, fora do git: 2.0/referencia/fixtures/).

Gere as fixtures com `python 2.0/ferramentas/extrair_referencias.py`. Cada campo precisa bater com a
planilha (0,011 ou 0,5 %) ou estar em `diferencas_conhecidas` — e, nesse caso, a 2.0 não pode ter se
mexido em relação ao valor registrado na extração.
"""
import json
from pathlib import Path

import pytest

FIX = Path(__file__).resolve().parents[1] / "referencia" / "fixtures"
ARQS = sorted(FIX.glob("*.json")) if FIX.exists() else []
pytestmark = pytest.mark.skipif(not ARQS, reason="planilhas de referência ausentes (locais, fora do git)")


def igual(a, b):
    if a is None or b is None:
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= max(0.011, 0.005 * abs(a))
    return a == b


def extrair_campo(r, solo, campo):
    lin = r["resultados"][solo]
    if campo == "FS_compressao_geral_min":
        fs = [lin.get(k) for k in ("FS_compressao_min", "FS_empirico_min") if lin.get(k) is not None]
        return min(fs) if fs else None
    return lin.get(campo)


@pytest.mark.parametrize("arq", ARQS, ids=[a.stem for a in ARQS])
def test_bate_com_planilha(arq):
    from fundacoes import api
    f = json.loads(arq.read_text(encoding="utf-8"))
    r = api.verificar(f["entrada"])
    assert not r["erros"], r["erros"]
    for solo, campos in f["esperado"].items():
        conhecidas = f["diferencas_conhecidas"].get(solo, {})
        for campo, esperado in campos.items():
            if esperado is None:
                continue
            obtido = extrair_campo(r, solo, campo)
            if campo in conhecidas:
                assert igual(conhecidas[campo]["valor_20"], obtido), (solo, campo, "2.0 mudou desde a extração")
            else:
                assert igual(esperado, obtido), (solo, campo, esperado, obtido)
