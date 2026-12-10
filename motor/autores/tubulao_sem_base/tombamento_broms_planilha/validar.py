"""Valida o motor deste autor: python -X utf8 motor/autores/tubulao_sem_base/tombamento_broms_planilha/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import _validar  # noqa: E402

EXEMPLOS = {'tubulao_sem_base': ('tubulao_sem_base', 'exemplo.json')}
extrair = lambda r: {s: {k: r['resultados'][s][k] for k in ('momento_solicitante_kgfm', 'momento_resistente_kgfm', 'fs_tombamento', 'tombamento')} for s in r['resultados']}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
