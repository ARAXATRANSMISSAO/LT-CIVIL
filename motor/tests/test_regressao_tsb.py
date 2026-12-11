"""Regressão: a saída completa do tubulão sem base não pode mudar (golden gerado por gerar_golden_tsb.py)."""
import json

import pytest

from conftest import GOLDEN, comparar, rodar_tsb
from gerar_golden_tsb import exemplos_tsb

EXEMPLOS = exemplos_tsb()
IGNORAR = {"autores", "autores_tombamento"}


def _golden(nome):
    return json.loads((GOLDEN / f"tsb_{nome}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("exemplo", list(EXEMPLOS))
def test_saida_igual_ao_golden(exemplo):
    atual = rodar_tsb(EXEMPLOS[exemplo])
    assert comparar(atual, _golden(exemplo), ignorar=IGNORAR) == []


def test_saida_abaco_igual_ao_golden():
    atual = rodar_tsb(next(iter(EXEMPLOS.values())), {"metodo_n1": "abaco"})
    assert comparar(atual, _golden("abaco"), ignorar=IGNORAR) == []


def test_comparar_detecta_diferenca():
    assert comparar({"a": [1.0, 2.0]}, {"a": [1.0, 2.1]}) == ["a[1]"]
    assert comparar({"a": 1, "autores": 5}, {"a": 1, "autores": 6}, ignorar={"autores"}) == []
