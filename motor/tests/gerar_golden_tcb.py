"""Grava os golden da saída completa de motor/tubulao_com_base.py (rodar antes de mudar o motor).

    python -X utf8 motor/tests/gerar_golden_tcb.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import GOLDEN, MOTOR, rodar_motor  # noqa: E402

AUT = MOTOR / "autores"


def exemplos_tcb():
    """{nome: caminho} dos exemplos do tubulão com base, sem repetir arquivos de conteúdo idêntico."""
    achados = sorted(AUT.glob("tubulao_com_base/*/exemplo.json")) + sorted(AUT.glob("tombamento_cap15/*/exemplo_tubulao_com_base.json"))
    vistos, saida = {}, {}
    for p in achados:
        conteudo = p.read_bytes()
        if conteudo in vistos:
            continue
        vistos[conteudo] = p
        saida[p.parent.name] = p
    return saida


def variantes_tcb(caminho):
    """{nome: alterações} dos casos extras, derivados do primeiro exemplo."""
    geoms = json.loads(Path(caminho).read_text(encoding="utf-8"))["geometrias"]
    total = {k: {**g, "profundidade_tensao_admissivel": "total"} for k, g in geoms.items()}
    return {
        "abaco": {"metodo_n1": "abaco"},
        "total": {"geometrias": total},
        "nivelamento": {"acrescimo_nivelamento_n1_m": 0.30},
    }


def rodar_tcb(caminho, alteracoes=None):
    return rodar_motor("tubulao_com_base", caminho, alteracoes)


def main():
    GOLDEN.mkdir(exist_ok=True)
    ex = exemplos_tcb()
    for nome, p in ex.items():
        (GOLDEN / f"tcb_{nome}.json").write_text(json.dumps(rodar_tcb(p), ensure_ascii=False, indent=1), encoding="utf-8")
        print("gravado", f"tcb_{nome}.json")
    primeiro = next(iter(ex.values()))
    for nome, alt in variantes_tcb(primeiro).items():
        (GOLDEN / f"tcb_{nome}.json").write_text(json.dumps(rodar_tcb(primeiro, alt), ensure_ascii=False, indent=1), encoding="utf-8")
        print("gravado", f"tcb_{nome}.json")


if __name__ == "__main__":
    main()
