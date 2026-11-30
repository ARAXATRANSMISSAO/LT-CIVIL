"""As quatro mudanças intencionais de resultado aprovadas na spec (seção 6.5, item 4)."""
import copy

from conftest import caso


def entrada_com_solos_iguais(tipo):
    e = caso(f"{tipo}_1")
    base = dict(e["solos"][0])
    e["solos"] = [dict(base, nome="A", ordem=0), dict(base, nome="B", ordem=1)]
    g = e["geometrias"][base["nome"]]
    e["geometrias"] = {"A": dict(g), "B": dict(g)}
    a = e["afloramentos_cm"][base["nome"]]
    e["afloramentos_cm"] = {"A": list(a), "B": list(a)}
    return e


def materiais(fck):
    from fundacoes.tubulao_comum import Materiais
    return Materiais(fck_mpa=fck, fyk_mpa=500, gamma_aco=1.15, gamma_concreto=1.4, peso_especifico_concreto_kgf_m3=2500,
                     peso_especifico_aco_kgf_m3=7850, cobrimento_cm=5, coef_geotecnico=1.1, coef_estrutural=1.1)


def test_tan_phi_nao_depende_da_posicao():
    from fundacoes import api
    for tipo in ("tubulao_sem_base", "tubulao_com_base"):
        r = api.verificar(entrada_com_solos_iguais(tipo))
        assert not r["erros"]
        assert r["resultados"]["A"]["fatores"] == r["resultados"]["B"]["fatores"], tipo
        assert r["resultados"]["A"]["fatores"]["tan_phi"] == round(r["resultados"]["A"]["fatores"]["tan_phi"], 6)


def test_fbd_acima_de_c50():
    from fundacoes.comum import arred_excel
    assert materiais(60).fbd_mpa == 4.837
    assert materiais(25).fbd_mpa == arred_excel(0.7 * 0.3 * 25 ** (2 / 3) / 1.4 * 2.25, 3)


def test_sapata_aceita_mais_de_4_hipoteses():
    from fundacoes import api
    e = caso("sapata_3")
    assert len(e["cargas_compressao"]) == 4
    e["cargas_compressao"] = e["cargas_compressao"] * 2
    e["cargas_tracao"] = e["cargas_tracao"] * 2
    r = api.verificar(e)
    assert not r["erros"], r["erros"]
    for solo in r["resultados"]:
        assert len(r["tabelas"][solo]["compressao"]) == 8
        assert len(r["tabelas"][solo]["tracao"]) == 8


def test_sapata_fator_13_em_todas():
    from fundacoes import api
    e = caso("sapata_1")
    h = copy.deepcopy(e["cargas_compressao"][0])
    e["cargas_compressao"] = [h, dict(h, hipotese=h["hipotese"] + "b")]
    r = api.verificar(e)
    for solo in r["resultados"]:
        linhas = r["tabelas"][solo]["compressao"]
        assert linhas[0]["FS_compressao"] == linhas[1]["FS_compressao"], solo
