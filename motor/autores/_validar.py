"""Validação dos motores de autor (cada pasta em motor/autores/ tem um validar.py que chama este módulo).

Cada validar.py:
  - roda o motor completo (motor/<tipo>.py) com o exemplo da própria pasta (exemplo*.json);
  - separa só os valores daquele autor (função extrair);
  - mostra os valores, solo a solo, e compara com esperado.json.

    python -X utf8 motor/autores/sapata/compressao_terzaghi/validar.py            # mostra e confere
    python -X utf8 motor/autores/sapata/compressao_terzaghi/validar.py --gravar   # grava o esperado atual

O esperado.json guarda o resultado aceito daquele autor (referência de regressão). Para validar o método em si,
confira os valores mostrados com a planilha ou com um cálculo à mão; quando estiverem certos, grave o esperado.
"""
import contextlib
import importlib.util
import io
import json
import math
import sys
from pathlib import Path

MOTOR = Path(__file__).resolve().parents[1]


def rodar(tipo, exemplo):
    """Roda motor/<tipo>.py (com todos os autores) para a entrada do arquivo exemplo."""
    spec = importlib.util.spec_from_file_location("motor_" + tipo, MOTOR / (tipo + ".py"))
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
        return json.loads(mod.rodar(Path(exemplo).read_text(encoding="utf-8")))


def _igual(a, b, rel=1e-9):
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(_igual(a[k], b[k], rel) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_igual(x, y, rel) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return math.isclose(a, b, rel_tol=rel, abs_tol=1e-9) or (math.isinf(a) and a == b)
    return a == b


def _mostrar(v, nivel=2):
    pad = " " * nivel
    if isinstance(v, dict):
        for k, x in v.items():
            if isinstance(x, (dict, list)):
                print(f"{pad}{k}:")
                _mostrar(x, nivel + 2)
            else:
                print(f"{pad}{k}: {x}")
    elif isinstance(v, list):
        for x in v:
            print(f"{pad}- {x}")
    else:
        print(f"{pad}{v}")


def principal(arquivo_validar, exemplos, extrair):
    """exemplos: {rótulo: (tipo do motor, nome do arquivo de exemplo na pasta)}; extrair(saida_do_motor) -> dict."""
    pasta = Path(arquivo_validar).resolve().parent
    atual = {}
    for rot, (tipo, arq) in exemplos.items():
        atual[rot] = extrair(rodar(tipo, pasta / arq))
    print(f"== {pasta.relative_to(MOTOR.parent)}")
    _mostrar(atual)
    esp = pasta / "esperado.json"
    if "--gravar" in sys.argv:
        esp.write_text(json.dumps(atual, ensure_ascii=False, indent=1), encoding="utf-8")
        print("esperado.json gravado")
        return 0
    if not esp.exists():
        print("sem esperado.json: confira os valores e grave com --gravar")
        return 1
    ok = _igual(json.loads(json.dumps(atual)), json.loads(esp.read_text(encoding="utf-8")))
    print("CONFERE com esperado.json" if ok else "DIFERENTE de esperado.json")
    return 0 if ok else 1
