"""Testes da base comum dos autores (motor/autores/_base.py)."""
from pathlib import Path

CAMINHO = Path(__file__).resolve().parents[1] / "autores" / "_base.py"


def carregar():
    ns = {}
    exec(compile(CAMINHO.read_text(encoding="utf-8"), str(CAMINHO), "exec"), ns)
    return ns


def meta(id_, ordem=1, tipos=("tubulao_sem_base",), esforco="tombamento"):
    return {"id": id_, "esforco": esforco, "tipos": list(tipos), "nome": id_, "fonte": "f",
            "situacao": "informativo", "padrao": False, "relatorio": True, "ordem": ordem, "precisa": []}


def test_registrar_e_listar_por_ordem():
    b = carregar()
    b["registrar"](meta("b", 2), lambda p: {})
    b["registrar"](meta("a", 1), lambda p: {})
    b["registrar"](meta("c", 0, tipos=("sapata",)), lambda p: {})
    assert [m["id"] for m in b["autores_de"]("tubulao_sem_base", "tombamento")] == ["a", "b"]
    assert b["autores_de"]("tubulao_sem_base", "compressao") == []


def test_registrar_mesmo_id_substitui():
    b = carregar()
    b["registrar"](meta("a"), lambda p: {"v": 1})
    b["registrar"](meta("a"), lambda p: {"v": 2})
    assert len(b["REGISTRO"]) == 1
    assert b["REGISTRO"][0]["fn"]({})["v"] == 2


def test_reexec_preserva_registro():
    b = carregar()
    b["registrar"](meta("a"), lambda p: {})
    exec(CAMINHO.read_text(encoding="utf-8"), b)
    assert len(b["REGISTRO"]) == 1


def test_obj_recursivo():
    o = carregar()["obj"]({"a": {"b": 1}, "l": [{"c": 2}]})
    assert o.a.b == 1 and o.l[0].c == 2


def test_executar_captura_erro():
    b = carregar()

    def ruim(p):
        raise ValueError("x")

    m = b["registrar"](meta("a"), ruim)
    res = b["executar"](m, {})
    assert res["erro"] == "ValueError: x"
    assert res["autor"]["id"] == "a" and "fn" not in res["autor"]


def test_executar_acrescenta_autor():
    b = carregar()
    m = b["registrar"](meta("a"), lambda p: {"fs": 2.0})
    res = b["executar"](m, {})
    assert res["fs"] == 2.0 and res["autor"]["id"] == "a"


def test_arred_excel_meio_para_cima():
    b = carregar()
    assert b["arred_excel"](2.675, 2) == 2.68
    assert b["arred_excel"](-1.5) == -2
    assert b["arred_cima_excel"](1.01, 1) == 1.1
    assert b["arred_baixo_excel"](-1.99, 1) == -1.9


def test_executar_captura_retorno_nao_dict():
    b = carregar()
    m = b["registrar"](meta("x"), lambda p: None)
    r = b["executar"](m, {})
    assert r["autor"]["id"] == "x"
    assert r["erro"].startswith("TypeError")
