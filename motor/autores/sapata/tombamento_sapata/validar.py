"""Valida o motor deste autor: python -X utf8 motor/autores/sapata/tombamento_sapata/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import _validar  # noqa: E402

EXEMPLOS = {'sapata': ('sapata', 'exemplo.json')}
extrair = lambda r: {s: dict(FS_tombamento_min=r['resultados'][s]['FS_tombamento_min'], hipoteses=[dict(hipotese=x['hipotese'], FS_tombamento=x['FS_tombamento'], FS_USBR=x['FS_USBR']) for x in r['tabelas'][s]['tracao']]) for s in r['resultados']}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
