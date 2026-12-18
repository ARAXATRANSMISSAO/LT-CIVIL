"""Valida o motor deste autor: python -X utf8 motor/autores/viga_l/lateral_tensao_admissivel/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1].parent))
import _validar  # noqa: E402

# os exemplos são as três abas de caso da planilha VIGA L.xlsm (ficam em motor/autores/viga_l/)
EXEMPLOS = {'M2EL (0Aa)': ('viga_l', '../exemplo_0Aa.json'), 'M2EL': ('viga_l', '../exemplo_M2EL.json'),
            'M2EL (0Ab)': ('viga_l', '../exemplo_0Ab.json')}


def autor(linha):
    x = linha["autores"]["lateral"]["vl.lateral.tensao_admissivel"]
    if x.get("erro") or x.get("nao_aplica"):
        return {k: x[k] for k in ("erro", "nao_aplica") if x.get(k)}
    return {"fs": x["fs"], "atende": x["atende"], "hipotese": x["hipotese"], **x["detalhe"]}


extrair = lambda r: {s: autor(r['resultados'][s]) for s in r['resultados']}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
