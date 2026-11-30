from conftest import assert_quase_igual


def test_verificar_igual_golden(casos):
    from fundacoes import api
    assert casos, "nenhum caso sintético encontrado"
    for nome, entrada, golden in casos:
        assert_quase_igual(api.verificar(entrada), golden, rel=1e-9, caminho=nome)
