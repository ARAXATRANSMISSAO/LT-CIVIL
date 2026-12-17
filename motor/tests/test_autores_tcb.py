"""Pacote, maestro e autores geotécnicos do motor do tubulão com base (motor/tubulao_com_base.py)."""
import contextlib
import importlib.util
import io
import json

import pytest

from conftest import GOLDEN, MOTOR
from gerar_golden_tcb import exemplos_tcb, variantes_tcb

EXEMPLOS = exemplos_tcb()
PRIMEIRO = next(iter(EXEMPLOS.values()))
CASOS = {"padrao": ({}, "arrancamento_biarez"), "abaco": (variantes_tcb(PRIMEIRO)["abaco"], "abaco"),
         "total": (variantes_tcb(PRIMEIRO)["total"], "total"), "nivelamento": (variantes_tcb(PRIMEIRO)["nivelamento"], "nivelamento")}
CALCS = {"compressao": ("calc_tcb_compressao_terzaghi", "compressao"),
         "tombamento": ("calc_tcb_tombamento_broms_planilha", "tombamento"),
         "arrancamento": ("calc_tcb_arrancamento_biarez", "arrancamento")}


def carregar_motor():
    spec = importlib.util.spec_from_file_location("motor_tcb_autores", MOTOR / "tubulao_com_base.py")
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def pacotes(alteracoes=None):
    mod = carregar_motor()
    e = dict(json.loads(PRIMEIRO.read_text(encoding="utf-8")), modo="pacotes")
    e.update(alteracoes or {})
    with contextlib.redirect_stdout(io.StringIO()):
        return json.loads(mod.rodar(json.dumps(e)))


def test_pacote_tem_dados_derivados_e_opcoes():
    mod = carregar_motor()
    e = json.loads(PRIMEIRO.read_text(encoding="utf-8"))
    nome = e["solos"][0]["nome"]
    p = pacotes()[nome]
    assert p["tipo_fundacao"] == "tubulao_com_base"
    g = mod.Geometria(**{k: v for k, v in e["geometrias"][nome].items() if k != "profundidade_tensao_admissivel"})
    assert p["geometria"]["area_base_m2"] == g.area_base_m2 and p["geometria"]["comprimento_fuste_m"] == g.comprimento_fuste_m
    assert p["pesos"] == mod.pesos_tubulao(g, mod.Materiais(**e["materiais"]))
    assert p["opcoes"]["profundidade_tensao_admissivel"] == e["geometrias"][nome].get("profundidade_tensao_admissivel", "fuste")
    assert p["opcoes"]["acrescimo_nivelamento_n1_m"] == 0.0
    json.dumps(p)


def test_profundidade_total_vai_no_pacote():
    alt = variantes_tcb(PRIMEIRO)["total"]
    assert all(p["opcoes"]["profundidade_tensao_admissivel"] == "total" for p in pacotes(alt).values())


@pytest.mark.parametrize("esforco", list(CALCS))
@pytest.mark.parametrize("caso", list(CASOS))
def test_autor_igual_ao_antigo_tcb(esforco, caso):
    mod = carregar_motor()
    alt, nome_golden = CASOS[caso]
    if caso == "padrao":
        nome_golden = next(iter(EXEMPLOS))
    golden = json.loads((GOLDEN / f"tcb_{nome_golden}.json").read_text(encoding="utf-8"))["resultados"]
    nome_fn, chave = CALCS[esforco]
    for solo, p in pacotes(alt).items():
        r = getattr(mod, nome_fn)(p)
        antigo = golden[solo]
        assert r["campos"] == {k: antigo[k] for k in r["campos"]}
        assert chave in r["campos"]
        assert (r["atende"] == "ATENDE") == (antigo[chave] == "ATENDE")
        assert r["hipoteses"] and r["passos"] and isinstance(r["detalhe"], dict)
    assert {m["id"] for m in mod.autores_de("tubulao_com_base", esforco)} == {
        "compressao": {"tcb.compressao.terzaghi", "tcb.compressao.alonso"},
        "tombamento": {"tcb.tombamento.broms_planilha", "tcb.tombamento.broms_livro",
                       "tcb.tombamento.winkler_arenoso", "tcb.tombamento.winkler_argiloso",
                       "tcb.tombamento.broms_mod"},
        "arrancamento": {"tcb.arrancamento.biarez"}}[esforco]


def test_rodar_expoe_autores():
    from conftest import rodar_motor
    r = rodar_motor("tubulao_com_base", PRIMEIRO)
    for linha in r["resultados"].values():
        assert set(linha["autores"]) == {"compressao", "tombamento", "arrancamento", "estribos", "armadura_fuste"}
        assert "tcb.compressao.terzaghi" in linha["autores"]["compressao"]
        assert all("campos" not in x for esf in linha["autores"].values() for x in esf.values())


def test_erro_do_padrao_mantem_texto_original():
    from conftest import rodar_motor
    e = json.loads(PRIMEIRO.read_text(encoding="utf-8"))
    geoms = {k: dict(g, profundidade_tensao_admissivel="x") for k, g in e["geometrias"].items()}
    r = rodar_motor("tubulao_com_base", PRIMEIRO, {"geometrias": geoms})
    assert r["erros"] and all(v == "ValueError: Profundidade deve ser total ou fuste." for v in r["erros"].values())


def _formato_antigo(aut):
    # o que linhaTb (tela.html) remonta: {broms_livro|winkler_*: detalhe | {nao_aplica} | {erro}}
    out = {}
    for nome in ("broms_livro", "winkler_arenoso", "winkler_argiloso"):
        x = aut[f"tcb.tombamento.{nome}"]
        out[nome] = {"erro": x["erro"]} if x.get("erro") else {"nao_aplica": x["nao_aplica"]} if x.get("nao_aplica") else x["detalhe"]
    return out


@pytest.mark.parametrize("caso", list(CASOS))
def test_autores_cap15_tcb_igual_ao_golden(caso):
    from conftest import comparar, rodar_motor
    alt, nome_golden = CASOS[caso]
    g = json.loads((GOLDEN / f"tcb_{nome_golden}.json").read_text(encoding="utf-8"))["resultados"]
    r = rodar_motor("tubulao_com_base", PRIMEIRO, alt)
    assert r["resultados"]
    for s, linha in r["resultados"].items():
        aut = linha["autores"]["tombamento"]
        assert list(aut)[0] == "tcb.tombamento.broms_planilha"
        assert "autores_tombamento" not in linha
        assert comparar(_formato_antigo(aut), {k: g[s]["autores_tombamento"][k] for k in ("broms_livro", "winkler_arenoso", "winkler_argiloso")}) == []
        assert aut["tcb.tombamento.broms_livro"]["autor"]["padrao"] is False


# ---- Task 5: estrutura (N2, N1 envoltória e ábaco próprio) ----
@pytest.mark.parametrize("caso", list(CASOS))
def test_n1_n2_igual_ao_golden_tcb(caso):
    from conftest import comparar, rodar_motor
    alt, nome_golden = CASOS[caso]
    if caso == "padrao":
        nome_golden = next(iter(EXEMPLOS))
    g = json.loads((GOLDEN / f"tcb_{nome_golden}.json").read_text(encoding="utf-8"))["resultados"]
    r = rodar_motor("tubulao_com_base", PRIMEIRO, alt)
    assert r["resultados"] and not r["erros"]
    for s, linha in r["resultados"].items():
        chaves = [k for k in g[s] if k not in ("autores", "autores_tombamento")]
        assert comparar({k: linha[k] for k in chaves}, {k: g[s][k] for k in chaves}) == []


def test_n1_abaco_calculado_sempre_tcb():
    from conftest import rodar_motor
    r = rodar_motor("tubulao_com_base", PRIMEIRO)
    assert not r["erros"]
    for linha in r["resultados"].values():
        a = linha["autores"]["armadura_fuste"]
        assert "erro" not in a["tcb.armadura_fuste.abaco"]
        assert a["tcb.armadura_fuste.abaco"]["informacao"] == "informativo — conferência com a planilha"
        assert a["tcb.armadura_fuste.abaco"]["autor"]["padrao"] is False
        assert a["tub.armadura_fuste.envoltoria"]["autor"]["padrao"] is True
        assert list(a) == ["tub.armadura_fuste.envoltoria", "tcb.armadura_fuste.abaco"]
        assert "estribos" in linha["autores"] and "tub.estribos.n2" in linha["autores"]["estribos"]
        assert all("campos" not in x for esf in linha["autores"].values() for x in esf.values())


def test_metodo_abaco_usa_campos_do_abaco_tcb():
    from conftest import comparar, rodar_motor
    alt, nome_golden = CASOS["abaco"]
    r = rodar_motor("tubulao_com_base", PRIMEIRO, alt)
    g = json.loads((GOLDEN / f"tcb_{nome_golden}.json").read_text(encoding="utf-8"))["resultados"]
    for s, linha in r["resultados"].items():
        campos = linha["autores"]["armadura_fuste"]["tcb.armadura_fuste.abaco"]["detalhe"]
        assert comparar(campos, {k: g[s][k] for k in campos}, ignorar={"transpasse_cm"}) == []
        assert comparar({k: linha[k] for k in campos}, campos, ignorar={"transpasse_cm"}) == []


def test_wrappers_n1_n2_tcb_mantem_assinatura():
    mod = carregar_motor()
    e = json.loads(PRIMEIRO.read_text(encoding="utf-8"))
    nome = e["solos"][0]["nome"]
    p = pacotes()[nome]
    solo = next(mod.Solo(**{k: v for k, v in d.items() if k != "ordem"}) for d in e["solos"] if d["nome"] == nome)
    geo = mod.Geometria(**{k: v for k, v in e["geometrias"][nome].items() if k != "profundidade_tensao_admissivel"})
    mat, arm = mod.Materiais(**e["materiais"]), mod.Armaduras(**e["armaduras"])
    cc, ct = [mod.Carga(**c) for c in e["cargas_compressao"]], [mod.Carga(**c) for c in e["cargas_tracao"]]
    args = (solo, geo, mat, p["fatores"], cc, ct, arm, 8.0, p["opcoes"]["excentricidade_vertical_mm"], 0.0)
    with contextlib.redirect_stdout(io.StringIO()):
        a = mod.dimensionar_n1_abaco(*args)
        v = mod.dimensionar_n1_envoltoria(*args)
        d = mod.dimensionar_n1(*args)
        n2 = mod.dimensionar_n2(geo, mat, cc + ct, arm)
    assert "omega" in a and "mxmy_n1" in v and d == v and "cisalhamento" in n2


PASTAS_ISOLADAS_TCB = [
    ("tubulao_com_base/compressao_terzaghi", "pacote.json"),
    ("tubulao_com_base/tombamento_broms_planilha", "pacote.json"),
    ("tubulao_com_base/arrancamento_biarez", "pacote.json"),
    ("tubulao_com_base/armadura_fuste_abaco", "pacote.json"),
    ("tubulao/estribos_n2", "pacote_tubulao_com_base.json"),
    ("tubulao/armadura_fuste_envoltoria", "pacote_tubulao_com_base.json"),
    ("tombamento_cap15/broms_livro", "pacote_tubulao_com_base.json"),
    ("tombamento_cap15/winkler", "pacote_tubulao_com_base.json"),
]


@pytest.mark.parametrize("pasta,arquivo", PASTAS_ISOLADAS_TCB)
def test_rodar_isolado_tcb(pasta, arquivo):
    """O autor roda sozinho com o pacote da pasta e dá o mesmo resultado da saída completa do motor com base."""
    from conftest import comparar, rodar_motor
    base = MOTOR / "autores" / pasta
    ns = {}
    caminho_base = MOTOR / "autores" / "_base.py"
    exec(compile(caminho_base.read_text(encoding="utf-8"), str(caminho_base), "exec"), ns)
    with contextlib.redirect_stdout(io.StringIO()):
        isolado = ns["rodar_isolado"](str(base / "calculo.py"), str(base / arquivo))
        completo = rodar_motor("tubulao_com_base", PRIMEIRO)
    pacote = json.loads((base / arquivo).read_text(encoding="utf-8"))
    assert pacote["tipo_fundacao"] == "tubulao_com_base"
    linha = completo["resultados"][pacote["solo"]["nome"]]
    todos = {i: r for esf in linha["autores"].values() for i, r in esf.items()}
    assert isolado and not any(i.startswith("tsb.") for i in isolado)
    for id_, r in isolado.items():
        assert "erro" not in r, r
        c = todos[id_]
        for k in ("fs", "atende", "hipotese", "nao_aplica", "informacao", "passos"):
            assert r.get(k) == c.get(k), (id_, k)
        assert "campos" not in c and set(c.get("detalhe", {})) <= set(r.get("detalhe", {})), id_
        assert comparar({k: r["detalhe"][k] for k in c.get("detalhe", {})}, c.get("detalhe", {})) == [], id_
        if c["autor"]["padrao"]:
            assert comparar({k: linha[k] for k in r["campos"]}, r["campos"], ignorar={"transpasse_cm"}) == [], id_
