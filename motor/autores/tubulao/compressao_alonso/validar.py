"""Valida o motor deste autor: python -X utf8 motor/autores/tubulao/compressao_alonso/validar.py [--gravar]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import _validar  # noqa: E402

EXEMPLOS = {'tubulao_sem_base': ('tubulao_sem_base', 'exemplo_tubulao_sem_base.json'), 'tubulao_com_base': ('tubulao_com_base', 'exemplo_tubulao_com_base.json')}


def comp(linha):
    # o resultado do autor em autores.compressao (tsb.compressao.alonso ou tcb.compressao.alonso)
    aut = linha["autores"]["compressao"]
    x = next(v for k, v in aut.items() if k.split(".", 1)[1] == "compressao.alonso")
    if x.get("erro") or x.get("nao_aplica"):
        return {k: x[k] for k in ("erro", "nao_aplica") if x.get(k)}
    return {"fs": x["fs"], "atende": x["atende"], **x["detalhe"]}


extrair = lambda r: {s: comp(r['resultados'][s]) for s in r['resultados']}

if __name__ == "__main__":
    sys.exit(_validar.principal(__file__, EXEMPLOS, extrair))
