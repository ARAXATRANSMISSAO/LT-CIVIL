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


def test_sapata_fator_13_vento_10_construcao():
    """Compressão da sapata: σadm da borda × 1,3 nas hipóteses de vento e × 1,0 nas de construção/montagem."""
    from fundacoes import api
    for nome in ("sapata_1", "sapata_2"):
        e = caso(nome)
        h = copy.deepcopy(e["cargas_compressao"][0])
        e["cargas_compressao"] = [dict(h, tipo_carga="vento"), dict(h, hipotese=h["hipotese"] + "c", tipo_carga="construcao")]
        r = api.verificar(e)
        for solo, lin in r["resultados"].items():
            sadm = lin["sigma_adm_calc"]
            ven, con = r["tabelas"][solo]["compressao"]
            assert abs(ven["FS_compressao"] - min(sadm / ven["sigma_media"], 1.3 * sadm / ven["sigma_borda"])) < 1e-9, solo
            assert abs(con["FS_compressao"] - min(sadm / con["sigma_media"], 1.0 * sadm / con["sigma_borda"])) < 1e-9, solo


def test_tipo_de_carga_sem_informar_e_vento_e_tubulao_aceita_o_campo():
    from fundacoes import api
    e = caso("sapata_1")
    r1 = api.verificar(e)
    for c in e["cargas_compressao"]:
        c["tipo_carga"] = "vento"
    assert api.verificar(e)["resultados"] == r1["resultados"]
    t = caso("tubulao_sem_base_1")
    for c in t["cargas_compressao"] + t["cargas_tracao"]:
        c["tipo_carga"] = "construcao"
    assert not api.verificar(t)["erros"]


def test_hipotese_com_descricao_e_aceita_nos_tres_motores():
    """A tela envia a descrição de cada hipótese (copiada da memória da torre); os motores ignoram no cálculo."""
    from fundacoes import api
    for nome in ("tubulao_sem_base_1", "tubulao_com_base_1", "sapata_1"):
        e = caso(nome)
        for c in e["cargas_compressao"] + e["cargas_tracao"]:
            c["descricao"] = "Vento máximo"
        r = api.verificar(e)
        assert not r["erros"], (nome, r["erros"])
