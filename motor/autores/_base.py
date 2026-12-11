# =====================================================================
# BASE COMUM DOS AUTORES — registro, contrato do resultado, execução segura.
# Concatenado (navegador) ou exec'ado (local) no mesmo espaço global dos motores;
# pode ser executado mais de uma vez. Não importa nada dos motores por tipo.
#
# Contrato do resultado de um autor: fs (float|None), atende ("ATENDE"|"NÃO ATENDE"|"NA"),
# hipotese (str, a que governa), hipoteses (list[dict]), detalhe (dict), passos (list[str]),
# campos (dict: chaves antigas copiadas para a linha quando o autor é o padrão);
# opcionais: nao_aplica, erro, informacao.
# =====================================================================
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING, ROUND_FLOOR
from types import SimpleNamespace as _SimpleNamespace

if "REGISTRO" not in globals():
    REGISTRO = []


def registrar(meta, fn):
    # Reregistrar o mesmo id substitui o anterior.
    meta["fn"] = fn
    for i, m in enumerate(REGISTRO):
        if m["id"] == meta["id"]:
            REGISTRO[i] = meta
            break
    else:
        REGISTRO.append(meta)
    return meta


def autores_de(tipo, esforco):
    return sorted((m for m in REGISTRO if tipo in m["tipos"] and m["esforco"] == esforco),
                  key=lambda m: m["ordem"])


def obj(d):
    if isinstance(d, dict):
        return _SimpleNamespace(**{k: obj(v) for k, v in d.items()})
    if isinstance(d, list):
        return [obj(v) for v in d]
    return d


def executar(meta, pacote):
    autor = {k: v for k, v in meta.items() if k != "fn"}
    try:
        resultado = meta["fn"](pacote)
        if not isinstance(resultado, dict):
            raise TypeError(f"o autor devolveu {type(resultado).__name__}, esperado dict")
        resultado["autor"] = autor
    except Exception as ex:
        return {"autor": autor, "erro": f"{type(ex).__name__}: {ex}"}
    return resultado


def _quantidade(casas: int) -> Decimal:
    return Decimal("1").scaleb(-casas)


def arred_excel(valor: float, casas: int = 0) -> float:
    # Equivalente ao ROUND do Excel: metade afastada de zero.
    return float(Decimal(str(valor)).quantize(_quantidade(casas), rounding=ROUND_HALF_UP))


def arred_cima_excel(valor: float, casas: int = 0) -> float:
    # Equivalente ao ROUNDUP do Excel: afasta de zero.
    d = Decimal(str(valor))
    modo = ROUND_CEILING if d >= 0 else ROUND_FLOOR
    return float(d.quantize(_quantidade(casas), rounding=modo))


def arred_baixo_excel(valor: float, casas: int = 0) -> float:
    # Equivalente ao ROUNDDOWN do Excel: aproxima de zero.
    d = Decimal(str(valor))
    modo = ROUND_FLOOR if d >= 0 else ROUND_CEILING
    return float(d.quantize(_quantidade(casas), rounding=modo))


def rodar_isolado(caminho_calculo, caminho_pacote):
    # Roda só o(s) autor(es) de um calculo.py, num espaço novo: {id: resultado}.
    import json
    import os
    aqui = globals().get("__file__")
    if not aqui:  # exec sem __file__: procura autores/_base.py acima do calculo.py
        pasta = os.path.dirname(os.path.abspath(caminho_calculo))
        while not os.path.exists(os.path.join(pasta, "_base.py")) and os.path.dirname(pasta) != pasta:
            pasta = os.path.dirname(pasta)
        aqui = os.path.join(pasta, "_base.py")
    ns = {}
    for caminho in (aqui, caminho_calculo):
        with open(caminho, encoding="utf-8") as f:
            exec(compile(f.read(), caminho, "exec"), ns)
    with open(caminho_pacote, encoding="utf-8") as f:
        pacote = json.load(f)
    return {m["id"]: ns["executar"](m, pacote) for m in ns["REGISTRO"]}
