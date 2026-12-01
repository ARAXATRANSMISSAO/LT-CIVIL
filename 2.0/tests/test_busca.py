import copy
import math

import pytest

from conftest import caso


def busca():
    from fundacoes import busca as b
    return b


def grade():
    return copy.deepcopy(busca().PADRAO["grade"])


def motor(tipo):
    from fundacoes import api
    return api.MOTORES[tipo]


def dimensionar_entrada(e, solo, g=None):
    b = busca()
    ctx = motor(e["tipo"]).preparar(e)
    return b.dimensionar_solo(e["tipo"], ctx, solo, b.solo_entrada_de(e, solo), g or grade())


def dimensionar(nome, solo):
    return dimensionar_entrada(caso(nome), solo)


def chave_ordem(tipo, g):
    if tipo == "sapata":
        return (round(g["La"] + g["Lb"] + g["Lf"], 6), g["A"])
    return (g["comprimento_enterrado_m"], g["diametro_m"], g.get("diametro_base_m", 0))


def atende_completo(tipo, e, solo, g):
    from fundacoes.erros import NaoAtende
    ctx = motor(tipo).preparar(e)
    try:
        return motor(tipo).verificar_solo(ctx, solo, g, "completa")["atende"]
    except NaoAtende:
        return False


# ---------------------------------------------------------------- grade

def test_ordem_da_grade_tubulao():
    e = caso("tubulao_sem_base_1")
    gs = list(busca().geometrias("tubulao_sem_base", busca().solo_entrada_de(e, "I"), grade()))
    assert [(g["comprimento_enterrado_m"], g["diametro_m"]) for g in gs[:5]] == \
        [(2.0, 0.6), (2.0, 0.8), (2.0, 1.0), (2.0, 1.2), (2.5, 0.6)]
    assert len(gs) == 4 * 21
    assert gs[0]["afloramento_max_m"] == e["geometrias"]["I"]["afloramento_max_m"]


def test_com_base_db_respeita_limites():
    e = caso("tubulao_com_base_1")
    gs = list(busca().geometrias("tubulao_com_base", busca().solo_entrada_de(e, "I"), grade()))
    assert gs
    for g in gs:
        assert g["diametro_base_m"] >= g["diametro_m"] + 0.5 - 1e-9 and g["diametro_base_m"] <= 3.0 + 1e-9
        assert g["altura_rodape_m"] == 0.2 and g["angulo_base_graus"] == 60
    assert [chave_ordem("tubulao_com_base", g) for g in gs] == sorted(chave_ordem("tubulao_com_base", g) for g in gs)


def test_combinacoes_invalidas_sao_puladas():
    b = busca()
    e = caso("sapata_1")
    gs = list(b.geometrias("sapata", b.solo_entrada_de(e, "I"), grade()))
    assert gs
    for g in gs:
        assert g["A"] > g["a"] and g["Lf"] > 0 and g["La"] > 0
        assert g["La"] + g["Lb"] >= (g["A"] - g["a"]) / 3 - 1e-9      # rigidez mínima
    e = caso("tubulao_com_base_1")
    for g in b.geometrias("tubulao_com_base", b.solo_entrada_de(e, "I"), grade()):
        assert g["diametro_base_m"] > g["diametro_m"]
        motor("tubulao_com_base").Geometria(**{k: v for k, v in g.items() if k != "profundidade_tensao_admissivel"})


# ---------------------------------------------------------------- escolha

@pytest.mark.parametrize("nome,solo", [("tubulao_sem_base_1", "I"), ("tubulao_com_base_1", "II")])
def test_adotada_e_a_mais_rasa_que_atende(nome, solo):
    e = caso(nome)
    r = dimensionar(nome, solo)
    adot = r["adotada"]["geometria"]
    assert r["adotada"]["verificacao"]["atende"]
    tipo = e["tipo"]
    for g in busca().geometrias(tipo, busca().solo_entrada_de(e, solo), grade()):
        if chave_ordem(tipo, g) >= chave_ordem(tipo, adot):
            break
        assert not atende_completo(tipo, e, solo, g), g


def test_sapata_adotada_atende_e_e_a_mais_rasa():
    e = caso("sapata_1")
    r = dimensionar("sapata_1", "I")
    adot = r["adotada"]["geometria"]
    assert r["adotada"]["verificacao"]["atende"]
    prof = round(adot["La"] + adot["Lb"] + adot["Lf"], 6)
    b = busca()
    rasas = [g for g in b.geometrias("sapata", b.solo_entrada_de(e, "I"), grade()) if round(g["La"] + g["Lb"] + g["Lf"], 6) < prof]
    for g in rasas:   # na geometria inicial (a e La mínimos) nenhuma mais rasa atende
        assert not atende_completo("sapata", e, "I", g)


def test_alternativas_diametros_diferentes():
    r = dimensionar("tubulao_sem_base_1", "I")
    ds = [a["geometria"]["diametro_m"] for a in r["alternativas"]]
    assert len(ds) == len(set(ds)) <= 4
    assert r["adotada"]["geometria"]["diametro_m"] not in ds
    for a in r["alternativas"]:
        assert a["verificacao"]["atende"] and a["verificacao"]["linha"] is None   # só geotecnia


def test_sapata_la_sobe_quando_puncao_falha():
    # solo muito resistente + compressão alta: A fica pequena e a punção passa a governar a base
    e = caso("sapata_2")
    for s in e["solos"]:
        s.update(phi=42, sigma_adm=20, gamma=2000)
    e["cargas_compressao"] = [dict(c, vertical_kgf=c["vertical_kgf"] * 20) for c in e["cargas_compressao"]]
    r = dimensionar_entrada(e, "I")
    g = r["adotada"]["geometria"]
    minimo = max(0.05, math.ceil(round(((g["A"] - g["a"]) / 3 - g["Lb"]) / 0.05, 9)) * 0.05)
    assert g["La"] > minimo + 1e-9
    assert r["adotada"]["verificacao"]["atende"]


# ---------------------------------------------------------------- Review Focus

def test_sem_tracao_dimensiona():
    e = caso("tubulao_sem_base_1")
    e["cargas_tracao"] = []
    r = dimensionar_entrada(e, "I")
    assert r["adotada"] is not None
    assert r["adotada"]["verificacao"]["verificacoes"]["arrancamento"]["fs"] is None


def test_estrutura_falha_em_tudo_vira_motivo():
    e = caso("tubulao_sem_base_1")
    e["cargas_compressao"] = [dict(c, vertical_kgf=c["vertical_kgf"] * 12) for c in e["cargas_compressao"]]
    e["cargas_tracao"] = [dict(c, vertical_kgf=500, transversal_kgf=c["transversal_kgf"] * 12) for c in e["cargas_tracao"]]
    g = grade()
    g["D"] = [0.6]
    r = dimensionar_entrada(e, "I", g)
    assert r["adotada"] is None
    assert r["motivo"]["codigo"] in {"as_maior_8", "estribo_nao_atende", "esbeltez_90", "fora_abaco", "nao_atende"}


def test_nada_atende_motivo_maior_geometria():
    e = caso("tubulao_sem_base_1")
    e["cargas_tracao"] = [dict(c, vertical_kgf=c["vertical_kgf"] * 40) for c in e["cargas_tracao"]]
    r = dimensionar_entrada(e, "I")
    m = r["motivo"]
    assert r["adotada"] is None and r["alternativas"] == []
    assert m["verificacao"] == "arrancamento" and m["fs"] < 1
    assert m["geometria"]["diametro_m"] == 1.2 and m["geometria"]["comprimento_enterrado_m"] == 12.0
    assert m["sugestao"] == "tubulao_com_base"


def test_sapata_coesiva_motivo():
    e = caso("sapata_1")
    for s in e["solos"]:
        s["coesao"] = 1000
    r = dimensionar_entrada(e, "I")
    assert r["adotada"] is None and r["motivo"]["codigo"] == "metodo_nao_disponivel"
    assert r["motivo"]["sugestao"] is None


def test_progresso_termina_em_1():
    e = caso("tubulao_sem_base_1")
    b = busca()
    fr = []
    b.dimensionar_solo("tubulao_sem_base", motor("tubulao_sem_base").preparar(e), "I", b.solo_entrada_de(e, "I"), grade(), fr.append)
    assert fr and fr[-1] == 1.0 and all(0 <= x <= 1 for x in fr)


def test_sapata_fuste_curto_nao_repete_calculo():
    """fuste_curto depende só de Lf: não adianta trocar `a`, e A maior na mesma profundidade só encurta o fuste."""
    from fundacoes import sapata
    e = caso("sapata_2")
    chamadas = []
    orig = sapata.verificar_solo

    def contar(ctx, solo, g, etapa="completa"):
        if etapa == "completa":
            chamadas.append(g)
        return orig(ctx, solo, g, etapa)

    sapata.verificar_solo = contar
    try:
        r = dimensionar_entrada(e, "I")
    finally:
        sapata.verificar_solo = orig
    assert r["adotada"] is not None
    assert len(chamadas) <= 3, [(g["A"], g["a"], g["La"]) for g in chamadas]


# ---------------------------------------------------------------- revisão final

def _prof(g):
    return round(g["La"] + g["Lb"] + g["Lf"], 4)


def test_fuste_curto_nao_pula_geometria_que_passa_com_a_maior():
    """fuste curto depende de `a` (a maior → La mínimo menor → fuste maior): não pode descartar a profundidade."""
    e = caso("sapata_1")
    for s in e["solos"]:
        s["gmin"] = 0.27
    r = dimensionar_entrada(e, "I")
    assert r["adotada"]["verificacao"]["atende"]
    assert _prof(r["adotada"]["geometria"]) == 1.5, r["adotada"]["geometria"]


def test_sapata_sem_tracao_dimensiona():
    e = caso("sapata_1")
    e["cargas_tracao"] = []
    r = dimensionar_entrada(e, "I")
    assert r["adotada"] is not None and r["adotada"]["verificacao"]["atende"]


def _otimo_forca_bruta(e, solo, ate_prof):
    """Menor (profundidade, A) que atende testando todo `a` e todo La (passo 0,05) — referência para a busca."""
    from fundacoes.erros import NaoAtende
    b, m = busca(), motor("sapata")
    g, ctx = grade(), m.preparar(e)
    for prof in b._passos(g["prof_min"], ate_prof, g["prof_passo"]):
        for A in b._passos(g["A_min"], g["A_max"], g["A_passo"]):
            for a in g["a_opcoes"]:
                if a >= A:
                    continue
                La = b._la_minimo(A, a, 0.2, g["La_passo"])
                while prof - La - 0.2 >= 0.10 - 1e-9:
                    geo = b._sapata(A, a, La, 0.2, prof)
                    try:
                        # quem não passa na geotecnia não passa no cálculo completo: filtro exato e rápido
                        if m.verificar_solo(ctx, solo, geo, "geotecnia")["atende"] and \
                                m.verificar_solo(ctx, solo, geo, "completa")["atende"]:
                            return prof, A
                    except NaoAtende:
                        pass
                    La = round(La + g["La_passo"], 4)
    return None


@pytest.mark.parametrize("nome,solo", [("sapata_3", "III"), ("sapata_1", "III")])
def test_sapata_busca_acha_o_mesmo_otimo_da_forca_bruta(nome, solo):
    """A busca (etapas e atalhos) não pode perder a sapata mais rasa nem, na mesma profundidade, a de menor A."""
    e = caso(nome)
    for s in e["solos"]:
        s["gmin"] = 0.0
    r = dimensionar_entrada(e, solo)
    g = r["adotada"]["geometria"]
    assert (_prof(g), g["A"]) == _otimo_forca_bruta(e, solo, _prof(g))


def test_estrutura_falha_com_geotecnia_ok_vira_motivo_estrutural():
    e = caso("tubulao_sem_base_1")
    for chave in ("cargas_compressao", "cargas_tracao"):
        e[chave] = [dict(c, transversal_kgf=30000) for c in e[chave]]
    g = grade()
    g["D"] = [0.6]
    b = busca()
    ctx = motor("tubulao_sem_base").preparar(e)
    gmax = list(b.geometrias("tubulao_sem_base", b.solo_entrada_de(e, "I"), g))[-1]
    assert motor("tubulao_sem_base").verificar_solo(ctx, "I", gmax, "geotecnia")["atende"]   # geotecnia passa
    r = dimensionar_entrada(e, "I", g)
    assert r["adotada"] is None
    assert r["motivo"]["codigo"] in {"as_maior_8", "estribo_nao_atende", "esbeltez_90", "fora_abaco"}
