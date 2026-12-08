import pytest

from conftest import caso


def aut():
    from fundacoes import autores
    return autores


def test_registro_tem_os_metodos_de_hoje():
    r = aut().REGISTRO
    assert [a["id"] for a in r["tubulao_sem_base"]["compressao"]] == ["terzaghi"]
    assert r["sapata"]["deslizamento"][0]["nome"] == "Sapata (método da planilha)"
    # os métodos das planilhas são validados; os do cap. 15 (Velloso e Lopes) entram como "validar"
    assert all(a["situacao"] == "validado" for t in r.values() for esf, l in t.items() for a in l if not a["id"].endswith("_livro") and not a["id"].startswith("winkler"))
    assert {a["id"]: a["situacao"] for a in r["tubulao_sem_base"]["tombamento"]} == {"broms": "validado", "broms_livro": "validar", "winkler_arenoso": "validar", "winkler_argiloso": "validar"}


def test_um_autor_mantem_valores_e_marca_conservador():
    v = {"compressao": {"fs": 1.4, "hipotese": "H1", "atende": True}, "n1": {"fs": 2.0, "hipotese": None, "atende": True}}
    out = aut().aplicar("tubulao_sem_base", v, None)
    assert out["compressao"]["fs"] == 1.4 and out["compressao"]["autor"] == "terzaghi"
    assert out["compressao"]["criterio"] == "conservador" and set(out["compressao"]["autores"]) == {"terzaghi"}
    assert "autor" not in out["n1"]          # estrutural não tem autores nesta etapa


def test_dois_autores_vale_o_menor_fs_e_a_escolha_do_engenheiro():
    extra = {"compressao": {"aoki": {"fs": 1.1, "hipotese": "H2", "atende": True}}}
    v = lambda: {"compressao": {"fs": 1.4, "hipotese": "H1", "atende": True}}
    a = aut().aplicar("tubulao_sem_base", v(), None, extras=extra)
    assert (a["compressao"]["autor"], a["compressao"]["fs"]) == ("aoki", 1.1)
    b = aut().aplicar("tubulao_sem_base", v(), {"compressao": "terzaghi"}, extras=extra)
    assert (b["compressao"]["autor"], b["compressao"]["criterio"], b["compressao"]["fs"]) == ("terzaghi", "escolha", 1.4)


def test_nao_atende_vence_mesmo_com_fs_maior():
    r = {"x": {"fs": 0.9, "atende": True}, "y": {"fs": 1.2, "atende": False}}
    assert aut().conservador(r) == "y"


def test_autor_desconhecido_e_erro():
    with pytest.raises(ValueError, match="Autor desconhecido"):
        aut().aplicar("sapata", {"compressao": {"fs": 1, "hipotese": None, "atende": True}}, {"compressao": "vesic"})


def test_motor_devolve_autor_nas_verificacoes():
    from fundacoes import api
    r = api.dimensionar(caso("tubulao_sem_base_1"))
    v = next(d for d in r["solos"].values() if d["adotada"])["adotada"]["verificacao"]["verificacoes"]
    assert v["tombamento"]["autor"] in ("broms", "broms_livro") and v["arrancamento"]["autor"] == "biarez"
