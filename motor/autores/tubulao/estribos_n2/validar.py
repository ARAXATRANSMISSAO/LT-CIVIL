"""Valida o motor deste autor: python -X utf8 motor/autores/tubulao/estribos_n2/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import _validar  # noqa: E402

EXEMPLOS = {'tubulao_sem_base': ('tubulao_sem_base', '../../tubulao_sem_base/arrancamento_biarez/exemplo.json')}
CHAVES = ('Vd_kgf', 'Vrd2_kgf', 'Vc_kgf', 'bitola_estribo_adotada_mm', 'espacamento_estribo_adotado_cm', 'Vsw_kgf', 'Vrd3_kgf', 'consumo_n2_kg_m', 'fs_cisalhamento', 'criterio_Vsw_maior_Vd', 'cisalhamento')
extrair = lambda r: {s: {k: r['resultados'][s][k] for k in CHAVES if k in r['resultados'][s]} for s in r['resultados']}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
