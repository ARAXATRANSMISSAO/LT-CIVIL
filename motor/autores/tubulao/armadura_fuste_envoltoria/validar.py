"""Valida o motor deste autor: python -X utf8 motor/autores/tubulao/armadura_fuste_envoltoria/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import _validar  # noqa: E402

EXEMPLOS = {'tubulao_sem_base': ('tubulao_sem_base', '../../tubulao_sem_base/arrancamento_biarez/exemplo.json')}
CHAVES = ('hipotese_compressao_n1', 'hipotese_tracao_n1', 'nu', 'mu', 'omega', 'rho_percentual', 'As_calculada_cm2', 'As_minima_cm2', 'As_requerida_cm2', 'As_adotada_cm2', 'bitola_longitudinal_mm', 'quantidade_barras', 'espacamento_longitudinal_cm', 'transpasse_cm', 'omega_abaco', 'caso_governante_n1', 'MRd_n1_kgfm', 'utilizacao_n1')
# do detalhe do autor (o campos não vai para a saída; a linha tem o transpasse padronizado entre solos)
extrair = lambda r: {s: {k: c[k] for k in CHAVES if k in c} for s in r['resultados'] for c in [r['resultados'][s]['autores']['armadura_fuste']['tub.armadura_fuste.envoltoria']['detalhe']]}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
