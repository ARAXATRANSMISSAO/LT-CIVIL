"""Pacote e maestro do motor do tubulão sem base (motor/tubulao_sem_base.py)."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path

import pytest

from conftest import MOTOR

EXEMPLO = MOTOR / "autores" / "tubulao_sem_base" / "arrancamento_biarez" / "exemplo.json"


def carregar_motor():
    spec = importlib.util.spec_from_file_location("motor_tsb_autores", MOTOR / "tubulao_sem_base.py")
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def pacotes(entrada):
    mod = carregar_motor()
    e = dict(entrada, modo="pacotes")
    with contextlib.redirect_stdout(io.StringIO()):
        return json.loads(mod.rodar(json.dumps(e)))


def entrada():
    return json.loads(EXEMPLO.read_text(encoding="utf-8"))


def test_pacote_tem_dados_derivados():
    mod = carregar_motor()
    e = entrada()
    pac = pacotes(e)
    nome = e["solos"][0]["nome"]
    p = pac[nome]
    assert p["tipo_fundacao"] == "tubulao_sem_base"
    g = mod.Geometria(**e["geometrias"][nome])
    assert p["geometria"]["area_m2"] == g.area_m2
    assert p["geometria"]["altura_max_m"] == g.altura_max_m
    m = mod.Materiais(**e["materiais"])
    assert p["materiais"]["fyd_mpa"] == m.fyd_mpa
    assert p["pesos"] == mod.pesos_tubulao(g, m)
    assert p["cargas_tracao"][0]["horizontal_kgf"] == mod.Carga(**e["cargas_tracao"][0]).horizontal_kgf
    assert p["opcoes"]["metodo_n1"] == "envoltoria"
    assert p["opcoes"]["lancamento_mxmy"] == "eixo"
    assert set(p["fatores"]) >= {"Nq", "Nc", "Kp"}
    assert isinstance(p["estrutural"], dict)


def test_pacote_preserva_ordem_original():
    e = entrada()
    segundo = e["solos"][1]["nome"]
    e["solos"] = e["solos"][1:]
    pac = pacotes(e)
    assert list(pac)[0] == segundo
    assert pac[segundo]["solo"]["ordem"] == 1


def test_pacote_e_json():
    pac = pacotes(entrada())
    json.dumps(pac)


def _registrar_dummy(mod, fn, padrao=True):
    meta = {"id": "dummy", "esforco": "teste", "tipos": ["tubulao_sem_base"], "nome": "d", "fonte": "f",
            "situacao": "informativo", "padrao": padrao, "relatorio": True, "ordem": 1, "precisa": []}
    mod.registrar(meta, fn)


def test_rodar_autores_erro_do_padrao_vira_runtimeerror():
    mod = carregar_motor()

    def ruim(p):
        raise ValueError("boom")
    _registrar_dummy(mod, ruim)
    with pytest.raises(RuntimeError, match="boom"):
        mod.rodar_autores("teste", {})


def test_rodar_autores_e_padrao():
    mod = carregar_motor()
    _registrar_dummy(mod, lambda p: {"fs": 2.0})
    res = mod.rodar_autores("teste", {})
    assert res["dummy"]["fs"] == 2.0
    assert mod.padrao(res)["fs"] == 2.0


def test_padrao_n1_segue_metodo_n1():
    mod = carregar_motor()
    for mid, pad in (("tsb.armadura_fuste.envoltoria", True), ("tsb.armadura_fuste.abaco", False)):
        meta = {"id": mid, "esforco": "armadura_fuste", "tipos": ["tubulao_sem_base"], "nome": mid, "fonte": "f",
                "situacao": "informativo", "padrao": pad, "relatorio": True, "ordem": 1 if pad else 2, "precisa": []}
        mod.registrar(meta, lambda p, mid=mid: {"fs": None, "qual": mid})
    res = mod.rodar_autores("armadura_fuste", {})
    assert mod.padrao(res)["qual"].endswith("envoltoria")
    assert mod.padrao(res, {"metodo_n1": "envoltoria"})["qual"].endswith("envoltoria")
    assert mod.padrao(res, {"metodo_n1": "abaco"})["qual"].endswith("abaco")


GOLDEN_EXEMPLO = MOTOR / "tests" / "golden" / "tsb_arrancamento_biarez.json"
CALCS = {"compressao": ("calc_tsb_compressao_terzaghi", "compressao"),
         "tombamento": ("calc_tsb_tombamento_broms_planilha", "tombamento"),
         "arrancamento": ("calc_tsb_arrancamento_biarez", "arrancamento")}


@pytest.mark.parametrize("esforco", list(CALCS))
def test_autor_igual_ao_antigo(esforco):
    mod = carregar_motor()
    golden = json.loads(GOLDEN_EXEMPLO.read_text(encoding="utf-8"))["resultados"]
    pac = pacotes(entrada())
    nome_fn, chave_status = CALCS[esforco]
    for solo, p in pac.items():
        r = getattr(mod, nome_fn)(p)
        antigo = golden[solo]
        assert r["campos"] == {k: antigo[k] for k in r["campos"]}
        assert chave_status in r["campos"]
        assert (r["atende"] == "ATENDE") == (antigo[chave_status] == "ATENDE")
        assert r["atende"] in ("ATENDE", "NÃO ATENDE")
        assert r["hipoteses"] and r["passos"] and isinstance(r["detalhe"], dict)
    assert {m["id"] for m in mod.autores_de("tubulao_sem_base", esforco)} == {
        "compressao": {"tsb.compressao.terzaghi"},
        "tombamento": {"tsb.tombamento.broms_planilha", "tsb.tombamento.broms_livro",
                       "tsb.tombamento.winkler_arenoso", "tsb.tombamento.winkler_argiloso"},
        "arrancamento": {"tsb.arrancamento.biarez"}}[esforco]


def test_fs_dos_autores():
    mod = carregar_motor()
    for p in pacotes(entrada()).values():
        _checar_fs(mod, p)


def _checar_fs(mod, p):
    c = mod.calc_tsb_compressao_terzaghi(p)["campos"]
    esperado = c["sigma_admissivel_kgf_cm2"] / c["sigma_solicitante_kgf_cm2"] if c["sigma_solicitante_kgf_cm2"] > 0 else None
    assert mod.calc_tsb_compressao_terzaghi(p)["fs"] == esperado
    assert mod.calc_tsb_tombamento_broms_planilha(p)["fs"] == mod.calc_tsb_tombamento_broms_planilha(p)["campos"]["fs_tombamento"]
    assert mod.calc_tsb_arrancamento_biarez(p)["fs"] == mod.calc_tsb_arrancamento_biarez(p)["campos"]["fs_arrancamento"]


def test_rodar_expoe_autores():
    from conftest import rodar_tsb
    r = rodar_tsb(EXEMPLO)
    linha = next(iter(r["resultados"].values()))
    assert set(linha["autores"]) == {"compressao", "tombamento", "arrancamento", "estribos", "armadura_fuste"}
    assert "tsb.compressao.terzaghi" in linha["autores"]["compressao"]


# ---- Task 5: autores do cap. 15 ----
def _exemplos():
    from gerar_golden_tsb import exemplos_tsb
    return exemplos_tsb()


@pytest.mark.parametrize("exemplo", list(_exemplos()))
def test_autores_cap15_registrados_e_compat_igual_ao_golden(exemplo):
    from conftest import GOLDEN, comparar, rodar_tsb
    r = rodar_tsb(_exemplos()[exemplo])
    g = json.loads((GOLDEN / f"tsb_{exemplo}.json").read_text(encoding="utf-8"))
    gr = g.get("resultados", g)
    for s, linha in r["resultados"].items():
        aut = linha["autores"]["tombamento"]
        assert list(aut)[0] == "tsb.tombamento.broms_planilha"
        assert {"tsb.tombamento.broms_livro", "tsb.tombamento.winkler_arenoso", "tsb.tombamento.winkler_argiloso"} <= set(aut)
        assert comparar(linha["autores_tombamento"], gr[s]["autores_tombamento"]) == []
        bl = aut["tsb.tombamento.broms_livro"]
        assert bl["detalhe"] == linha["autores_tombamento"]["broms_livro"]
        assert bl["atende"] == ("ATENDE" if bl["fs"] >= 1 else "NÃO ATENDE") and bl["autor"]["padrao"] is False


def test_winkler_nao_aplica_sem_coesao():
    mod = carregar_motor()
    e = entrada()
    p = pacotes(e)[e["solos"][0]["nome"]]
    p["solo"]["coesao_kgf_m2"] = 0
    with contextlib.redirect_stdout(io.StringIO()):
        r = mod.calc_tsb_tombamento_winkler_argiloso(p)
    assert r["nao_aplica"] == "solo sem coesão (c = 0)" and r["atende"] == "NA"
    p["solo"]["phi_graus"] = 0
    p["solo"]["coesao_kgf_m2"] = 1000
    r = mod.calc_tsb_tombamento_winkler_arenoso(p)
    assert r["nao_aplica"] == "solo sem atrito (φ = 0)" and r["atende"] == "NA"


# ---- Task 6: estribos (N2) ----
def test_estribos_igual_ao_antigo():
    mod = carregar_motor()
    golden = json.loads(GOLDEN_EXEMPLO.read_text(encoding="utf-8"))["resultados"]
    for solo, p in pacotes(entrada()).items():
        r = mod.calc_tsb_estribos_n2(p)
        antigo = golden[solo]
        assert r["campos"] == {k: antigo[k] for k in r["campos"]}
        assert "cisalhamento" in r["campos"] and r["fs"] is None
        assert r["atende"] == ("ATENDE" if antigo["cisalhamento"] == "ATENDE" else "NÃO ATENDE")
    assert {m["id"] for m in mod.autores_de("tubulao_sem_base", "estribos")} == {"tsb.estribos.n2"}


# ---- Task 7: armadura do fuste (N1) ----
def test_n1_envoltoria_igual_ao_antigo():
    from conftest import comparar
    mod = carregar_motor()
    golden = json.loads(GOLDEN_EXEMPLO.read_text(encoding="utf-8"))["resultados"]
    e = entrada()
    for solo, p in pacotes(e).items():
        p["estrutural"] = {"bitola_estribo_mm": golden[solo]["bitola_estribo_adotada_mm"]}
        with contextlib.redirect_stdout(io.StringIO()):
            r = mod.calc_tsb_armadura_fuste_envoltoria(p)
        antigo = golden[solo]
        # transpasse_cm é padronizado entre solos depois (_padronizar_transpasse), por isso fica de fora
        assert comparar(r["campos"], {k: antigo[k] for k in r["campos"]}, ignorar={"transpasse_cm"}) == []
        assert set(r["campos"]) <= set(antigo) and "mxmy_n1" in r["campos"]
        assert r["atende"] == "ATENDE" and r["hipoteses"] and r["passos"] and isinstance(r["detalhe"], dict)


def test_n1_abaco_calculado_sempre():
    from conftest import rodar_tsb
    r = rodar_tsb(EXEMPLO)
    for linha in r["resultados"].values():
        a = linha["autores"]["armadura_fuste"]
        assert "erro" not in a["tsb.armadura_fuste.abaco"]
        assert a["tsb.armadura_fuste.abaco"]["informacao"] == "informativo — conferência com a planilha"
        assert a["tsb.armadura_fuste.abaco"]["autor"]["padrao"] is False
        assert a["tsb.armadura_fuste.envoltoria"]["autor"]["padrao"] is True
        assert list(a) == ["tsb.armadura_fuste.envoltoria", "tsb.armadura_fuste.abaco"]
        # o padrão (envoltória) governa a linha
        assert linha["metodo_n1"] == a["tsb.armadura_fuste.envoltoria"]["campos"]["metodo_n1"]


def test_metodo_abaco_usa_campos_do_abaco():
    from conftest import GOLDEN, comparar, rodar_tsb
    r = rodar_tsb(EXEMPLO, {"metodo_n1": "abaco"})
    g = json.loads((GOLDEN / "tsb_abaco.json").read_text(encoding="utf-8"))["resultados"]
    for s, linha in r["resultados"].items():
        campos = linha["autores"]["armadura_fuste"]["tsb.armadura_fuste.abaco"]["campos"]
        assert comparar(campos, {k: g[s][k] for k in campos}, ignorar={"transpasse_cm"}) == []
        assert comparar({k: linha[k] for k in campos}, campos, ignorar={"transpasse_cm"}) == []
        assert "metodo_n1" not in linha


def test_wrappers_n1_mantem_assinatura():
    mod = carregar_motor()
    e = entrada()
    nome = e["solos"][0]["nome"]
    p = pacotes(e)[nome]
    solo = next(mod.Solo(**{k: v for k, v in d.items() if k != "ordem"}) for d in e["solos"] if d["nome"] == nome)
    args = (solo, mod.Geometria(**e["geometrias"][nome]), mod.Materiais(**e["materiais"]), p["fatores"],
            [mod.Carga(**c) for c in e["cargas_compressao"]], [mod.Carga(**c) for c in e["cargas_tracao"]],
            mod.Armaduras(**e["armaduras"]), 8.0, p["opcoes"]["excentricidade_vertical_mm"], 0.0)
    with contextlib.redirect_stdout(io.StringIO()):
        a = mod.dimensionar_n1_abaco(*args)
        v = mod.dimensionar_n1_envoltoria(*args)
        d = mod.dimensionar_n1(*args)
    assert "omega_abaco" not in a and "mxmy_n1" in v and d == v


def test_erro_do_padrao_mantem_texto_original():
    mod = carregar_motor()

    def ruim(p):
        raise ValueError("Nenhuma combinação X")
    _registrar_dummy(mod, ruim)
    with pytest.raises(mod.ErroAutor) as ex:
        mod.rodar_autores("teste", {})
    assert str(ex.value) == "ValueError: Nenhuma combinação X"


PASTAS_ISOLADAS = [
    ("tubulao_sem_base/compressao_terzaghi", "pacote.json"),
    ("tubulao_sem_base/tombamento_broms_planilha", "pacote.json"),
    ("tubulao_sem_base/arrancamento_biarez", "pacote.json"),
    ("tubulao_sem_base/estribos_n2", "pacote.json"),
    ("tubulao_sem_base/armadura_fuste_envoltoria", "pacote.json"),
    ("tubulao_sem_base/armadura_fuste_abaco", "pacote.json"),
    ("tombamento_cap15/broms_livro", "pacote_tubulao_sem_base.json"),
    ("tombamento_cap15/winkler", "pacote_tubulao_sem_base.json"),
]


@pytest.mark.parametrize("pasta,arquivo", PASTAS_ISOLADAS)
def test_rodar_isolado(pasta, arquivo):
    """O autor roda sozinho com o pacote.json da pasta e dá os mesmos campos da saída completa do motor."""
    from conftest import rodar_tsb
    base = MOTOR / "autores" / pasta
    ns = {}
    caminho_base = MOTOR / "autores" / "_base.py"
    exec(compile(caminho_base.read_text(encoding="utf-8"), str(caminho_base), "exec"), ns)
    with contextlib.redirect_stdout(io.StringIO()):
        isolado = ns["rodar_isolado"](str(base / "calculo.py"), str(base / arquivo))
        completo = rodar_tsb(EXEMPLO)
    solo = json.loads((base / arquivo).read_text(encoding="utf-8"))["solo"]["nome"]
    autores = completo["resultados"][solo]["autores"]
    todos = {i: r for esf in autores.values() for i, r in esf.items()}
    assert isolado
    for id_, r in isolado.items():
        assert "erro" not in r, r
        assert r["campos"] == todos[id_]["campos"], id_
