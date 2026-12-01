"""Meta da spec: opção adotada em ~10 s por torre com 3 solos no Pyodide (≈ 2,5× mais lento) → 4 s no Python nativo."""
import time

import pytest

from conftest import caso


def com_tres_solos(e):
    nomes = [s["nome"] for s in e["solos"]][:3]
    e["solos"] = [s for s in e["solos"] if s["nome"] in nomes]
    assert len(e["solos"]) == 3
    return e


@pytest.mark.parametrize("nome", ["tubulao_sem_base_1", "tubulao_com_base_1", "sapata_1", "sapata_2", "tubulao_sem_base_2"])
def test_tres_solos_em_menos_de_4s(nome):
    from fundacoes import api
    e = com_tres_solos(caso(nome))
    t = time.perf_counter()
    r = api.dimensionar(e)
    dt = time.perf_counter() - t
    assert not r["erros"]
    print(f"{nome}: {dt:.2f} s")
    assert dt < 4.0, f"{nome}: {dt:.1f} s"
