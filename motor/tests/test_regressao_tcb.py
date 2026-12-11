"""Regressão: a saída completa do tubulão com base não pode mudar (golden gerado por gerar_golden_tcb.py)."""
import json

import pytest

from conftest import GOLDEN, comparar
from gerar_golden_tcb import exemplos_tcb, rodar_tcb, variantes_tcb

EXEMPLOS = exemplos_tcb()
PRIMEIRO = next(iter(EXEMPLOS.values()))
VARIANTES = variantes_tcb(PRIMEIRO)
IGNORAR = {"autores", "autores_tombamento"}


def _golden(nome):
    return json.loads((GOLDEN / f"tcb_{nome}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("exemplo", list(EXEMPLOS))
def test_saida_igual_ao_golden_tcb(exemplo):
    atual = rodar_tcb(EXEMPLOS[exemplo])
    assert comparar(atual, _golden(exemplo), ignorar=IGNORAR) == []


@pytest.mark.parametrize("variante", list(VARIANTES))
def test_saida_variante_igual_ao_golden_tcb(variante):
    atual = rodar_tcb(PRIMEIRO, VARIANTES[variante])
    assert comparar(atual, _golden(variante), ignorar=IGNORAR) == []
