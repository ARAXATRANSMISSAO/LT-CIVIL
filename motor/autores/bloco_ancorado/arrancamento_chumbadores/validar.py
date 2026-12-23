"""Valida o motor deste autor: python -X utf8 motor/autores/bloco_ancorado/arrancamento_chumbadores/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1].parent))
import _validar  # noqa: E402

# o exemplo é o caso M5AH-VIb (0A) da planilha BLOCO ANCORADO.xlsx (fica em motor/autores/bloco_ancorado/)
EXEMPLOS = {'M5AH-VIb (0A)': ('bloco_ancorado', '../exemplo_M5AH.json')}


def autor(linha):
    x = linha["autores"]["arrancamento"]["ba.arrancamento.chumbadores"]
    if x.get("erro") or x.get("nao_aplica"):
        return {k: x[k] for k in ("erro", "nao_aplica") if x.get(k)}
    return {"fs": x["fs"], "atende": x["atende"], "hipotese": x["hipotese"], **x["detalhe"]}


extrair = lambda r: {s: autor(r['resultados'][s]) for s in r['resultados']}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
