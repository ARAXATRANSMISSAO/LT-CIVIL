"""Compara a versão 1 (motor/*.py) com a 2.0 nos casos sintéticos e grava 2.0/MUDANCAS.md.

Cada diferença é atribuída a uma das mudanças intencionais aplicando-a, por substituição de
texto, a uma cópia do código da versão 1. Diferença que nenhuma mudança explica sai como
"NÃO EXPLICADA" e faz o script terminar com código 1.

    python 2.0/ferramentas/comparar_v1.py
"""
import contextlib
import io
import json
import math
import sys
import types
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CASOS = RAIZ / "2.0" / "tests" / "casos"
SAIDA = RAIZ / "2.0" / "MUDANCAS.md"
sys.path.insert(0, str(RAIZ / "2.0" / "motor"))

MUDANCAS = {
    "tan φ com 6 casas": [("    casas_tan = 6 if indice == 0 else 4", "    casas_tan = 6")],
    "fbd até C50": [("if self.fck_mpa <= 500 else", "if self.fck_mpa <= 50 else")],
    "fator 1,3 por tipo de carga": [("adm_b=sadm*(1.3 if i==0 else 1)", "adm_b=sadm*(1.0 if str(ca.get('tipo_carga') or 'vento').lower().startswith(('constr','mont','manut')) else 1.3)")],
}
PRINCIPAIS = ("fs_", "FS_", "sigma", "quantidade_barras", "bitola", "N1_n", "N1_phi", "N2_", "base_", "transpasse",
              "compressao", "tombamento", "arrancamento", "situacao", "As_")


def carregar(tipo, trocas):
    fonte = (RAIZ / "motor" / f"{tipo}.py").read_text(encoding="utf-8")
    for a, b in trocas:
        fonte = fonte.replace(a, b)
    mod = types.ModuleType(f"v1_{tipo}")
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(fonte, f"v1_{tipo}", "exec"), mod.__dict__)
    return mod


def rodar_v1(entrada, trocas):
    e = dict(entrada)
    mod = carregar(e.pop("tipo"), trocas)
    with contextlib.redirect_stdout(io.StringIO()):
        return json.loads(mod.rodar(json.dumps(e)))


def folhas(o, caminho=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from folhas(v, f"{caminho}.{k}" if caminho else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from folhas(v, f"{caminho}[{i}]")
    else:
        yield caminho, o


def igual(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    return a == b


def main():
    from fundacoes import api
    linhas, nao_explicadas, outras = [], 0, 0
    for caso in sorted(CASOS.glob("*.json")):
        entrada = json.loads(caso.read_text(encoding="utf-8"))
        v1 = dict(folhas(rodar_v1(entrada, [])))
        novo = dict(folhas(api.verificar(entrada)))
        variantes = {nome: dict(folhas(rodar_v1(entrada, t))) for nome, t in MUDANCAS.items()}
        todas = dict(folhas(rodar_v1(entrada, [x for t in MUDANCAS.values() for x in t])))
        for campo in sorted(set(v1) | set(novo)):
            a, b = v1.get(campo), novo.get(campo)
            if igual(a, b):
                continue
            causa = next((n for n, var in variantes.items() if igual(var.get(campo), b)), None)
            if causa is None and igual(todas.get(campo), b):
                causa = "combinação das mudanças"
            if causa is None:
                causa = "NÃO EXPLICADA"
                nao_explicadas += 1
            if causa == "NÃO EXPLICADA" or any(p in campo.split(".")[-1] for p in PRINCIPAIS):
                linhas.append((caso.stem, campo, a, b, causa))
            else:
                outras += 1
    with SAIDA.open("w", encoding="utf-8") as f:
        f.write("# Mudanças de resultado da 2.0 em relação à versão 1\n\n")
        f.write("Gerado por `python 2.0/ferramentas/comparar_v1.py` nos casos sintéticos de `2.0/tests/casos/`.\n")
        f.write("Cada diferença é reproduzida aplicando a mudança intencional ao código da versão 1.\n\n")
        f.write("| Mudança | Onde |\n|---|---|\n")
        f.write("| tan φ com 6 casas | `fatores_solo` (tubulões): a v1 usava 6 casas no 1º solo e 4 nos demais |\n")
        f.write("| fbd até C50 | `Materiais.fbd_mpa`: limite `fck <= 500` corrigido para `<= 50` (NBR 6118); sem efeito até C50 |\n")
        f.write("| hipóteses da sapata | a sapata aceita mais de 4 hipóteses por tipo (v1: até 4); sem efeito nos casos com até 4 |\n")
        f.write("| fator 1,3 por tipo de carga | `verificar_geotecnia` (sapata), compressão: σadm da borda × 1,3 nas hipóteses de vento e × 1,0 nas de construção/montagem, conforme o campo `tipo_carga` de cada hipótese (sem o campo = vento). A v1 aplicava 1,3 só na 1ª hipótese |\n")
        f.write("| torre sem tração | tubulões e sapata calculam sem hipóteses de tração (arrancamento \"não se aplica\"; N3 da sapata sem esforço); a v1 parava com erro. Sem efeito nos casos com tração |\n\n")
        f.write(f"Campos principais alterados: {len(linhas)} · demais campos alterados (mesmas causas): {outras} · "
                f"não explicados: {nao_explicadas}\n\n")
        f.write("| Caso | Campo | v1 | 2.0 | Mudança |\n|---|---|---|---|---|\n")
        for c, campo, a, b, causa in linhas:
            f.write(f"| {c} | `{campo}` | {a} | {b} | {causa} |\n")
    print(f"{len(linhas)} principais, {outras} outras, {nao_explicadas} não explicadas -> {SAIDA}")
    return 1 if nao_explicadas else 0


if __name__ == "__main__":
    sys.exit(main())
