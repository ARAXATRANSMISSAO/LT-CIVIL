"""Utilitários dos testes de regressão do motor (carregam motor/<tipo>.py com importlib)."""
import contextlib
import importlib.util
import io
import json
import math
from pathlib import Path

MOTOR = Path(__file__).resolve().parents[1]
GOLDEN = Path(__file__).resolve().parent / "golden"


def rodar_motor(tipo, caminho_exemplo, alteracoes=None):
    """Roda motor/<tipo>.py com o JSON do exemplo (opcionalmente alterando chaves de 1º nível) -> dict."""
    entrada = json.loads(Path(caminho_exemplo).read_text(encoding="utf-8"))
    entrada.update(alteracoes or {})
    spec = importlib.util.spec_from_file_location(f"motor_{tipo}", MOTOR / f"{tipo}.py")
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
        return json.loads(mod.rodar(json.dumps(entrada)))


def rodar_tsb(caminho_exemplo, alteracoes=None):
    """Atalho: roda motor/tubulao_sem_base.py."""
    return rodar_motor("tubulao_sem_base", caminho_exemplo, alteracoes)


def comparar(a, b, ignorar=frozenset(), rel=1e-9, _caminho=""):
    """Lista os caminhos que diferem entre a e b (números com tolerância relativa; ignora chaves em `ignorar`)."""
    if isinstance(a, dict) and isinstance(b, dict):
        difs = []
        for k in sorted((set(a) | set(b)) - set(ignorar)):
            c = f"{_caminho}.{k}" if _caminho else k
            if k not in a or k not in b:
                difs.append(c)
            else:
                difs += comparar(a[k], b[k], ignorar, rel, c)
        return difs
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{_caminho}[len {len(a)} != {len(b)}]"]
        difs = []
        for i, (x, y) in enumerate(zip(a, b)):
            difs += comparar(x, y, ignorar, rel, f"{_caminho}[{i}]")
        return difs
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        ok = math.isclose(a, b, rel_tol=rel, abs_tol=1e-12) or (math.isinf(a) and a == b)
        return [] if ok else [_caminho]
    return [] if a == b else [_caminho]
