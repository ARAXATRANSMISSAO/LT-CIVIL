import json

from conftest import caso


def api():
    from fundacoes import api as a
    return a


def primeira_alternativa(r):
    for s, d in r["solos"].items():
        if d["alternativas"]:
            return s, d["alternativas"][0]
    raise AssertionError("nenhuma alternativa")


def test_padrao_araxa_tem_grade_e_e_copia():
    p = api().padrao_araxa()
    assert p["grade"]["D"] == [0.6, 0.8, 1.0, 1.2] and p["sapata"]["Lb"] == 0.2
    p["grade"]["D"].append(9)
    assert api().padrao_araxa()["grade"]["D"] == [0.6, 0.8, 1.0, 1.2]


def test_dimensionar_todos_os_solos_e_json():
    e = caso("tubulao_sem_base_1")
    r = api().dimensionar(e)
    assert set(r["solos"]) == {s["nome"] for s in e["solos"]}
    json.dumps(r, allow_nan=False)


def test_dimensionar_ignora_geometria_digitada():
    e = caso("tubulao_sem_base_1")
    a = api().dimensionar(e)["solos"]["I"]["adotada"]["geometria"]
    e["geometrias"]["I"].update(diametro_m=0.7, comprimento_enterrado_m=7.3)
    b = api().dimensionar(e)["solos"]["I"]["adotada"]["geometria"]
    assert a == b and a["diametro_m"] in (0.6, 0.8, 1.0, 1.2)


def test_solos_dimensionar_limita_os_solos():
    e = caso("tubulao_sem_base_1")
    e["solos_dimensionar"] = ["II"]
    assert set(api().dimensionar(e)["solos"]) == {"II"}


def test_transpasse_padronizado_entre_adotadas():
    r = api().dimensionar(caso("tubulao_sem_base_2"))
    linhas = [s["adotada"]["verificacao"]["linha"] for s in r["solos"].values() if s["adotada"]]
    assert len(linhas) >= 2
    assert len({l["transpasse_cm"] for l in linhas}) == 1 and linhas[0]["transpasse_cm"] == r["transpasse"]["cm"]
    assert max(l["transpasse_calculado_cm"] for l in linhas) == r["transpasse"]["cm"]


def test_completar_alternativa_traz_estrutura():
    e = caso("tubulao_com_base_1")
    s, alt = primeira_alternativa(api().dimensionar(e))
    c = api().completar_alternativa(caso("tubulao_com_base_1"), s, alt["geometria"])
    assert c["verificacoes"].keys() >= {"n1", "n2", "vsw"}
    json.dumps(c, allow_nan=False)


def test_completar_alternativa_nao_atende_vira_motivo():
    e = caso("tubulao_sem_base_3")
    c = api().completar_alternativa(e, "V", e["geometrias"]["V"])
    assert c["atende"] is False and c["motivo"]["codigo"] == "esbeltez_90"


def test_progresso_chega_a_1():
    fr = []
    api().dimensionar(caso("sapata_1"), lambda p: fr.append(p))
    assert fr and max(p["fracao"] for p in fr) == 1.0
    assert {p["solo"] for p in fr} == {s["nome"] for s in caso("sapata_1")["solos"]}


def test_erro_de_entrada_de_um_solo_nao_derruba_os_outros():
    e = caso("tubulao_sem_base_1")
    e["solos"][1]["phi_graus"] = "x"
    r = api().dimensionar(e)
    assert "II" in r["erros"] and r["solos"]["I"]["adotada"] is not None
