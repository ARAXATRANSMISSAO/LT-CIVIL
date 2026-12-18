"""Valida o motor deste autor: python -X utf8 motor/autores/sapata/compressao_alonso/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import _validar  # noqa: E402

EXEMPLOS = {'sapata': ('sapata', 'exemplo.json')}


def alonso(linha):
    x = linha["autores"]["compressao"]["sap.compressao.alonso"]
    if x.get("erro") or x.get("nao_aplica"):
        return {k: x[k] for k in ("erro", "nao_aplica") if x.get(k)}
    return {"fs": x["fs"], "atende": x["atende"], "hipotese": x["hipotese"], **x["detalhe"]}


extrair = lambda r: {s: alonso(r['resultados'][s]) for s in r['resultados']}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
