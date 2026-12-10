"""Valida o motor deste autor: python -X utf8 motor/autores/sapata/compressao_terzaghi/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import _validar  # noqa: E402

EXEMPLOS = {'sapata': ('sapata', 'exemplo.json')}
extrair = lambda r: {s: dict(sigma_adm=r['resultados'][s]['sigma_adm_calc'], sigma_empirica=r['resultados'][s]['sigma_empirica'], FS_compressao_min=r['resultados'][s]['FS_compressao_min'], FS_empirico_min=r['resultados'][s]['FS_empirico_min'], hipoteses=[dict(hipotese=x['hipotese'], sigma_media=x['sigma_media'], sigma_borda=x['sigma_borda'], FS_compressao=x['FS_compressao'], FS_empirico=x['FS_empirico']) for x in r['tabelas'][s]['compressao']]) for s in r['resultados']}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
