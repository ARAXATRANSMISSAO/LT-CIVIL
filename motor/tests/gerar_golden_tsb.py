"""Grava os golden da saída completa de motor/tubulao_sem_base.py (rodar antes de mudar o motor).

    python -X utf8 motor/tests/gerar_golden_tsb.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import GOLDEN, MOTOR, rodar_tsb  # noqa: E402

AUT = MOTOR / "autores"


def exemplos_tsb():
    """{nome: caminho} dos exemplos do tubulão sem base, sem repetir arquivos de conteúdo idêntico."""
    achados = sorted(AUT.glob("tubulao_sem_base/*/exemplo.json")) + sorted(AUT.glob("tombamento_cap15/*/exemplo_tubulao_sem_base.json"))
    vistos, saida = {}, {}
    for p in achados:
        conteudo = p.read_bytes()
        if conteudo in vistos:
            continue
        vistos[conteudo] = p
        saida[p.parent.name] = p
    return saida


def main():
    GOLDEN.mkdir(exist_ok=True)
    ex = exemplos_tsb()
    for nome, p in ex.items():
        (GOLDEN / f"tsb_{nome}.json").write_text(json.dumps(rodar_tsb(p), ensure_ascii=False, indent=1), encoding="utf-8")
        print("gravado", f"tsb_{nome}.json")
    primeiro = next(iter(ex.values()))
    (GOLDEN / "tsb_abaco.json").write_text(
        json.dumps(rodar_tsb(primeiro, {"metodo_n1": "abaco"}), ensure_ascii=False, indent=1), encoding="utf-8")
    print("gravado tsb_abaco.json")


if __name__ == "__main__":
    main()
