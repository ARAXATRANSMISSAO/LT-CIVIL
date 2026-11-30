import ast
import sys
from pathlib import Path

PACOTE = Path(__file__).resolve().parents[1] / "motor" / "fundacoes"
MOTORES = ["sapata", "tubulao_sem_base", "tubulao_com_base"]


def definicoes(modulo):
    """{nome: código normalizado (ast.dump, sem comentários)} das def/class de nível superior."""
    arvore = ast.parse((PACOTE / f"{modulo}.py").read_text(encoding="utf-8"))
    return {n.name: ast.dump(n) for n in arvore.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


def duplicadas(modulos):
    """Nomes cujo código é idêntico em dois ou mais motores (cópia que deveria estar no código comum).
    Funções diferentes com o mesmo nome são permitidas: cada motor mantém a sua."""
    defs = [definicoes(m) for m in modulos]
    dup = set()
    for i in range(len(defs)):
        for j in range(i + 1, len(defs)):
            dup |= {n for n in defs[i].keys() & defs[j].keys() if defs[i][n] == defs[j][n]}
    return dup


def importacoes_externas(pasta):
    externas = set()
    for arq in Path(pasta).glob("*.py"):
        for n in ast.walk(ast.parse(arq.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Import):
                raizes = [a.name.split(".")[0] for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                raizes = [] if n.level else [(n.module or "").split(".")[0]]
            else:
                continue
            externas |= {r for r in raizes if r and r not in sys.stdlib_module_names and r != "fundacoes"}
    return externas


def test_sem_definicoes_duplicadas():
    assert duplicadas(MOTORES) == set()


def test_importacoes_permitidas():
    assert importacoes_externas(PACOTE) <= {"numpy", "pandas"}
