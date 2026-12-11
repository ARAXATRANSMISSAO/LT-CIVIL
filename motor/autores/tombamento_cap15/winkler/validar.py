"""Valida o motor deste autor: python -X utf8 motor/autores/tombamento_cap15/winkler/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import _validar  # noqa: E402

EXEMPLOS = {'tubulao_sem_base': ('tubulao_sem_base', 'exemplo_tubulao_sem_base.json'), 'tubulao_com_base': ('tubulao_com_base', 'exemplo_tubulao_com_base.json')}


def tomb(linha, nome):
    # o resultado do autor em autores.tombamento (tsb.* ou tcb.*), no formato antigo (detalhe | {nao_aplica} | {erro})
    aut = linha["autores"]["tombamento"]
    x = next(v for k, v in aut.items() if k.split(".", 1)[1] == "tombamento." + nome)
    return {"erro": x["erro"]} if x.get("erro") else {"nao_aplica": x["nao_aplica"]} if x.get("nao_aplica") else x["detalhe"]


extrair = lambda r: {s: {k: {c: v for c, v in tomb(r['resultados'][s], k).items() if c != 'perfil'} for k in ('winkler_arenoso', 'winkler_argiloso')} for s in r['resultados']}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
