"""Gera o golden dos casos sintéticos (2.0/tests/casos -> 2.0/tests/golden).

    python 2.0/ferramentas/gerar_golden.py            # saída dos motores da versão 1 (motor/*.py)
    python 2.0/ferramentas/gerar_golden.py --fonte 2.0  # saída do pacote 2.0 (fundacoes.api.verificar)
"""
import argparse
import contextlib
import importlib.util
import io
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CASOS = RAIZ / "2.0" / "tests" / "casos"
GOLDEN = RAIZ / "2.0" / "tests" / "golden"


def carregar_v1(tipo):
    spec = importlib.util.spec_from_file_location(f"v1_{tipo}", RAIZ / "motor" / f"{tipo}.py")
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def rodar_v1(entrada):
    e = dict(entrada)
    tipo = e.pop("tipo")
    mod = carregar_v1(tipo)
    with contextlib.redirect_stdout(io.StringIO()):
        return json.loads(mod.rodar(json.dumps(e)))


def rodar_20(entrada):
    sys.path.insert(0, str(RAIZ / "2.0" / "motor"))
    from fundacoes import api
    with contextlib.redirect_stdout(io.StringIO()):
        return api.verificar(entrada)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--fonte", choices=["v1", "2.0"], default="v1")
    a = p.parse_args()
    rodar = rodar_v1 if a.fonte == "v1" else rodar_20
    GOLDEN.mkdir(parents=True, exist_ok=True)
    for caso in sorted(CASOS.glob("*.json")):
        entrada = json.loads(caso.read_text(encoding="utf-8"))
        saida = rodar(entrada)
        (GOLDEN / caso.name).write_text(json.dumps(saida, indent=1, sort_keys=True, ensure_ascii=False), encoding="utf-8")
        print(caso.name, "erros:", saida.get("erros"))


if __name__ == "__main__":
    main()
