"""Sapata · tombamento pela resultante horizontal √(T² + L²) (decisão da usuária em 17/12/2026), contra a planilha
'01b-CCCC-SAPATA - RXX.xlsm' (5 solos × 4 hipóteses de tração; casos_rxx.json). O USBR (informativo) segue a planilha,
que usa a maior componente (célula B88)."""
import contextlib
import importlib.util
import io
import json
import math

import pytest

from conftest import MOTOR

CASOS = json.loads((MOTOR / "autores" / "sapata" / "tombamento_sapata" / "casos_rxx.json").read_text(encoding="utf-8"))


def geotecnia(e):
    spec = importlib.util.spec_from_file_location("m_sapata", MOTOR / "sapata.py")
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    m.COEF_GEO, m.COEF_ESTR, m.MATERIAIS = e["coef_geo"], e["coef_estr"], e["materiais"]
    m.CARGAS_COMPRESSAO, m.CARGAS_TRACAO = e["cargas_compressao"], e["cargas_tracao"]
    g, _ = m.verificar_geotecnia(dict(e["solos"][0]))
    return [r for r in g.to_dict("records") if r["tipo"] == "Tração"]


@pytest.mark.parametrize("solo", list(CASOS))
def test_tombamento_igual_a_planilha_rxx(solo):
    p = CASOS[solo]["planilha"]
    for i, r in enumerate(geotecnia(CASOS[solo]["entrada"])):
        assert math.isclose(r["Mt"], p["Mt"][i], rel_tol=1e-6), (solo, i, "Mt")
        assert math.isclose(r["Mtomb"], p["Mtomb"][i], rel_tol=1e-6), (solo, i, "Mtomb")
        assert math.isclose(r["FS_tombamento"], p["FS_tomb"][i], rel_tol=1e-6), (solo, i, "FS")
        assert math.isclose(r["FS_USBR"], p["FS_usbr"][i], rel_tol=1e-6), (solo, i, "USBR")
