import ast
from pathlib import Path

import pytest

from conftest import assert_quase_igual, caso

PACOTE = Path(__file__).resolve().parents[1] / "motor" / "fundacoes"
GEOTECNIA = {"tubulao_sem_base": {"compressao", "tombamento", "arrancamento"},
             "tubulao_com_base": {"compressao", "tombamento", "arrancamento"},
             "sapata": {"compressao", "deslizamento", "arrancamento", "tombamento", "rigidez"}}
ESTRUTURA = {"tubulao_sem_base": {"n1", "n2", "vsw"}, "tubulao_com_base": {"n1", "n2", "vsw"},
             "sapata": {"puncao", "n1", "n2", "base"}}
# campos que rodar() padroniza entre solos depois do cálculo de cada um
PADRONIZADOS = {"transpasse_cm", "transpasse_calculado_cm", "transpasse_definido_pelo_solo",
                "N1_transpasse_cm", "N3_transpasse_cm", "N4_transpasse_cm",
                "N1_transpasse_calculado_cm", "N3_transpasse_calculado_cm", "N4_transpasse_calculado_cm"}


def motor(tipo):
    from fundacoes import api
    return api.MOTORES[tipo]


def nomes_dos_solos(entrada):
    return [s["nome"] for s in entrada["solos"]]


def geometria_do_solo(entrada, solo):
    if entrada["tipo"] == "sapata":
        return next(dict(s) for s in entrada["solos"] if s["nome"] == solo)
    return dict(entrada["geometrias"][solo])


def usos_de_global(pasta):
    achados = []
    for arq in Path(pasta).glob("*.py"):
        for n in ast.walk(ast.parse(arq.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Global):
                achados.append(f"{arq.name}:{n.lineno} global {', '.join(n.names)}")
    return achados


def test_sem_vazamento_entre_chamadas():
    from fundacoes import api
    a, b = caso("tubulao_sem_base_1"), caso("tubulao_sem_base_2")
    ra1 = api.verificar(a)
    api.verificar(b)
    ra2 = api.verificar(a)
    assert_quase_igual(ra1, ra2, rel=0)


def test_modulos_sem_estado_global():
    assert usos_de_global(PACOTE) == []


def test_geotecnia_bate_com_completa(casos):
    from fundacoes.erros import NaoAtende
    for nome, entrada, _ in casos:
        tipo = entrada["tipo"]
        ctx = motor(tipo).preparar(entrada)
        for solo in nomes_dos_solos(entrada):
            g = geometria_do_solo(entrada, solo)
            r_g = motor(tipo).verificar_solo(ctx, solo, g, "geotecnia")
            assert set(r_g["verificacoes"]) == GEOTECNIA[tipo], nome
            assert r_g["linha"] is None
            try:
                r_c = motor(tipo).verificar_solo(ctx, solo, g, "completa")
            except NaoAtende:
                continue
            assert set(r_c["verificacoes"]) == GEOTECNIA[tipo] | ESTRUTURA[tipo], nome
            for k, v in r_g["verificacoes"].items():
                if k == "tombamento" and "broms_livro" in v.get("autores", {}):
                    # cap. 15: o cálculo completo acrescenta a estaca longa de Broms (precisa do Mu da armadura) e o Winkler
                    ac, ag = r_c["verificacoes"][k]["autores"], v["autores"]
                    assert ac["broms"] == ag["broms"], (nome, solo, k)
                    assert ac["broms_livro"]["Hu_curta_kgf"] == ag["broms_livro"]["Hu_curta_kgf"], (nome, solo, k)
                    assert ac["broms_livro"]["Hu_kgf"] <= ag["broms_livro"]["Hu_kgf"] + 1e-9, (nome, solo, k)
                    assert "winkler_arenoso" in ac and "winkler_arenoso" not in ag
                    continue
                assert r_c["verificacoes"][k] == v, (nome, solo, k)
            assert r_c["atende"] == all(v["atende"] for v in r_c["verificacoes"].values())


def test_completa_bate_com_linha_golden(casos):
    """A linha de cada solo (antes da padronização de transpasse) é a mesma da versão 1."""
    from fundacoes.erros import NaoAtende
    for nome, entrada, golden in casos:
        tipo = entrada["tipo"]
        ctx = motor(tipo).preparar(entrada)
        for solo in nomes_dos_solos(entrada):
            if solo in golden["erros"]:
                with pytest.raises(NaoAtende):
                    motor(tipo).verificar_solo(ctx, solo, geometria_do_solo(entrada, solo), "completa")
                continue
            r = motor(tipo).verificar_solo(ctx, solo, geometria_do_solo(entrada, solo), "completa")
            obtido = {k: v for k, v in r["linha"].items() if k not in PADRONIZADOS}
            esperado = {k: v for k, v in golden["resultados"][solo].items() if k not in PADRONIZADOS}
            assert_quase_igual(obtido, esperado, rel=1e-9, caminho=f"{nome}.{solo}")


def test_governa_e_a_pior_verificacao():
    ctx = motor("tubulao_sem_base").preparar(caso("tubulao_sem_base_2"))
    r = motor("tubulao_sem_base").verificar_solo(ctx, "V", caso("tubulao_sem_base_2")["geometrias"]["V"], "geotecnia")
    reprovadas = {k: v["fs"] for k, v in r["verificacoes"].items() if not v["atende"]}
    assert not r["atende"] and r["governa"]["verificacao"] == min(reprovadas, key=reprovadas.get)


def test_esbeltez_levanta_codigo():
    from fundacoes.erros import NaoAtende
    e = caso("tubulao_sem_base_3")
    ctx = motor("tubulao_sem_base").preparar(e)
    with pytest.raises(NaoAtende) as exc:
        motor("tubulao_sem_base").verificar_solo(ctx, "V", e["geometrias"]["V"], "completa")
    assert exc.value.codigo == "esbeltez_90"


def test_erro_v1_continua_com_a_mesma_mensagem():
    from fundacoes import api
    r = api.verificar(caso("tubulao_sem_base_3"))
    assert r["erros"]["V"].startswith("ValueError: Hipótese 1: esbeltez do fuste")


def test_verificar_sapata_mantem_mensagem_v1_com_fuste_curto():
    """No modo verificar, a ordem das verificações é a da v1: o fuste curto não pode mascarar outro erro."""
    from fundacoes import api
    e = caso("sapata_1")
    for s in e["solos"]:
        s.update(Lf=0.5, gmin=0.0)
    e["solos"][0]["coesao"] = 500
    e["solos"][1]["A"] = 0.5
    e["solos"][2]["La"] = 0.06
    erros = api.verificar(e)["erros"]
    assert "Modelo coesivo" in erros["I"]
    assert "Geometria inválida" in erros["II"]
    assert "Altura útil" in erros["III"]
