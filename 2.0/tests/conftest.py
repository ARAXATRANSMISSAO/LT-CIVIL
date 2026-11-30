import json
import math
import sys
from pathlib import Path

import pytest

RAIZ_20 = Path(__file__).resolve().parents[1]
CASOS = RAIZ_20 / "tests" / "casos"
GOLDEN = RAIZ_20 / "tests" / "golden"
sys.path.insert(0, str(RAIZ_20 / "motor"))


def ler(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def caso(nome):
    """Entrada do caso sintético `nome` (ex.: 'sapata_1'), como dict novo a cada chamada."""
    return ler(CASOS / f"{nome}.json")


@pytest.fixture
def casos():
    return [(p.stem, ler(p), ler(GOLDEN / p.name)) for p in sorted(CASOS.glob("*.json"))]


def assert_quase_igual(obtido, esperado, rel=1e-9, caminho=""):
    if isinstance(esperado, dict):
        assert isinstance(obtido, dict), f"{caminho}: esperado dict, obtido {type(obtido).__name__}"
        assert set(obtido) == set(esperado), f"{caminho}: chaves diferem: {sorted(set(obtido) ^ set(esperado))}"
        for k in esperado:
            assert_quase_igual(obtido[k], esperado[k], rel, f"{caminho}.{k}")
    elif isinstance(esperado, list):
        assert isinstance(obtido, list) and len(obtido) == len(esperado), f"{caminho}: listas diferem"
        for i, (o, e) in enumerate(zip(obtido, esperado)):
            assert_quase_igual(o, e, rel, f"{caminho}[{i}]")
    elif isinstance(esperado, (int, float)) and not isinstance(esperado, bool) and isinstance(obtido, (int, float)):
        assert math.isclose(obtido, esperado, rel_tol=rel, abs_tol=1e-12), f"{caminho}: {obtido!r} != {esperado!r}"
    else:
        assert obtido == esperado, f"{caminho}: {obtido!r} != {esperado!r}"
