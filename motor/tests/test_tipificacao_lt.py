"""Testes do motor de leitura da tipificação da LT (planilha sintética gerada aqui)."""
import base64
import importlib.util
import io
import json
from pathlib import Path

import openpyxl
import pytest

MOTOR = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("motor_tipificacao_lt", MOTOR / "tipificacao_lt.py")
tip = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tip)

PROFS = ["1,5", "2,5", "3,5"]


def cab_padrao():
    """Linhas 1-2 de cabeçalho com a mesma estrutura da planilha do cliente (menos colunas de NSPT)."""
    c2 = ["N°", "N° Da estrutura", "E  \n(m)", "N  \n(m)", "Estrutura", "Extensão", "Planta e Perfil", "N° Boletim",
          "E \n(m)", "N\n(m)", "Distância", "Ensaio", "Solo", "Solo Característico (x)", "NA", "Prof. (m)"]
    c2 += PROFS
    c2 += ["Principal", "Alternativa I", "Alternativa II"] * 3  # bloco curto, sem profundidade
    for g in range(3):
        c2 += ["Código", "Prof.\n(m)", "Código", "Prof.", "Código", "Prof."]
    c2 += ["Form. CD", "Observações"]
    c1 = [None] * len(c2)
    c1[2] = "Coordenadas UTM"
    c1[8] = "Coordenadas UTM"
    c1[16] = "N° de Golpes"
    i0 = 16 + len(PROFS)
    for k, g in enumerate(("Mastro", "Estai", "Autoportante")):
        c1[i0 + 3 * k] = g
    i1 = i0 + 9
    for k, g in enumerate(("Mastro", "Estai", "Autoportante")):
        c1[i1 + 6 * k] = g
    return c1, c2


def linha(seq, num, e, n, est, boletim, solo, na, prof, nspt, mastro=None, estai=None, auto=None):
    r = [seq, num, e, n, est, 12, "PP", boletim, e + 1, n + 1, 3.5, "SPT", solo, "Argila", na, prof]
    r += nspt
    r += [None] * 9
    for g in (mastro, estai, auto):
        g = g or [("-", None)] * 3
        for cod, p in g:
            r += [cod, p]
    r += ["CD", "obs"]
    return r


def montar(linhas, cab=None, ensaios=None, aba="Tipif."):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = aba
    c1, c2 = cab or cab_padrao()
    ws.append(c1)
    ws.append(c2)
    for r in linhas:
        ws.append(r)
    if ensaios:
        we = wb.create_sheet("Ensaios")
        we.append([])
        we.append(["x", "N° Da estrutura", "a", "b", "Zterreno (m)", "Progressiva (m)"])
        we.append([])
        for num, z in ensaios:
            we.append([1, num, None, None, z, 999])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def tres_torres():
    return [
        linha(1, "A/1", 1000.0, 2000.0, "XT1", "B-1", "ARGILA", "SECO", 8.5, [5, 7, 9],
              auto=[("XT1-BAR-VI", None), ("-", None), ("-", None)]),
        linha(2, "A/2", 1030.0, 2040.0, "XT2", "B-2", "AREIA", 2.5, 8.0, [3, "-", "IMPENETRÁVEL"],
              mastro=[("XT2-BARM-VI", None), ("XT2-SPM-I", 1.2), ("-", None)],
              estai=[("XT2-TARE-VI", None), ("XT2-VL-I", 2.5), ("-", None)]),
        linha(3, "A/3", 1030.0, 2100.0, "XT3", None, None, None, None, [None, None, None],
              auto=[("XT3-TB-IV", 3.0), ("XT4-T-I", 2.0), ("-", None)]),
    ]


def test_le_torres_e_colunas():
    r = tip.ler_tipificacao(montar(tres_torres(), ensaios=[("A/2", 812.4)]))
    assert r["aba"] == "Tipif."
    assert r["avisos"] == []
    t = r["torres"]
    assert [x["numero"] for x in t] == ["A/1", "A/2", "A/3"]
    a, b, c = t
    assert a["seq"] == 1 and a["e"] == 1000.0 and a["n"] == 2000.0 and a["estrutura"] == "XT1"
    assert a["extensao"] == "12" and a["boletim"] == "B-1" and a["dist_sondagem_m"] == 3.5
    assert a["solo"] == "ARGILA" and a["solo_caracteristico"] == "Argila" and a["na"] == "SECO"
    assert a["prof_m"] == 8.5
    assert a["nspt"] == [{"prof_m": 1.5, "golpes": 5}, {"prof_m": 2.5, "golpes": 7}, {"prof_m": 3.5, "golpes": 9}]
    assert a["fundacoes"]["autoportante"]["principal"] == {"codigo": "XT1-BAR-VI", "prof_m": None}
    assert a["fundacoes"]["autoportante"]["alt1"] is None
    assert b["na"] == 2.5
    assert b["fundacoes"]["mastro"]["principal"]["codigo"] == "XT2-BARM-VI"
    assert b["fundacoes"]["mastro"]["alt1"] == {"codigo": "XT2-SPM-I", "prof_m": 1.2}
    assert b["fundacoes"]["estai"]["alt1"] == {"codigo": "XT2-VL-I", "prof_m": 2.5}
    assert c["fundacoes"]["autoportante"]["alt1"]["codigo"] == "XT4-T-I"
    assert b["z_terreno_m"] == 812.4 and a["z_terreno_m"] is None


def test_colunas_em_outra_ordem():
    c1, c2 = cab_padrao()
    lin = tres_torres()
    # troca N° Da estrutura (1) com Estrutura (4) e Solo (12) com NA (14), em cabeçalho e dados
    for row in (c1, c2, *lin):
        row[1], row[4] = row[4], row[1]
        row[12], row[14] = row[14], row[12]
    r = tip.ler_tipificacao(montar(lin, cab=(c1, c2)))
    a = r["torres"][0]
    assert a["numero"] == "A/1" and a["estrutura"] == "XT1" and a["solo"] == "ARGILA" and a["na"] == "SECO"
    assert r["torres"][1]["fundacoes"]["estai"]["alt1"]["prof_m"] == 2.5


def test_coluna_ausente_vira_aviso():
    c1, c2 = cab_padrao()
    lin = tres_torres()
    for row in (c1, c2, *lin):
        del row[5]  # Extensão
    r = tip.ler_tipificacao(montar(lin, cab=(c1, c2)))
    assert r["torres"][0]["extensao"] is None
    assert any("Extensão" in a for a in r["avisos"])
    assert r["torres"][1]["fundacoes"]["mastro"]["principal"]["codigo"] == "XT2-BARM-VI"


def test_valores_vazios_e_texto():
    r = tip.ler_tipificacao(montar(tres_torres()))
    b, c = r["torres"][1], r["torres"][2]
    assert b["nspt"] == [{"prof_m": 1.5, "golpes": 3}, {"prof_m": 3.5, "golpes": "IMPENETRÁVEL"}]
    assert c["nspt"] == [] and c["na"] is None and c["prof_m"] is None and c["boletim"] is None
    assert r["torres"][0]["na"] == "SECO"


def test_pula_linhas_sem_numero_ou_estrutura():
    lin = tres_torres()
    lin.append(linha(4, None, 1, 1, "XT2", None, None, None, None, [None] * 3))
    lin.append(linha(5, "Z/9", 1, 1, None, None, None, None, None, [None] * 3))
    assert len(tip.ler_tipificacao(montar(lin))["torres"]) == 3


def test_decompor_codigo():
    d = tip.decompor_codigo("XT3-TB-IV")
    assert d == {"codigo": "XT3-TB-IV", "estrutura": "XT3", "tipo": "TB", "solo": "IV", "ft": "tcb"}
    d = tip.decompor_codigo("XT4-T-I")
    assert d["estrutura"] == "XT4" and d["ft"] == "tsb" and d["solo"] == "I"
    assert tip.decompor_codigo("XT5-S-II")["ft"] == "sap"
    d = tip.decompor_codigo("XT2-BARM-VI")
    assert d["ft"] is None and d["tipo"] == "BARM"
    assert tip.decompor_codigo("-") is None and tip.decompor_codigo("") is None and tip.decompor_codigo(None) is None


def test_progressiva():
    r = tip.ler_tipificacao(montar(tres_torres(), ensaios=[("A/2", 800.0)]))
    p = [t["progressiva_m"] for t in r["torres"]]
    assert p[0] == 0.0
    assert p[1] == pytest.approx(50.0)
    assert p[2] == pytest.approx(110.0)


def test_sem_aba_tipif():
    with pytest.raises(ValueError, match="aba 'Tipif.'"):
        tip.ler_tipificacao(montar(tres_torres(), aba="Outra"))


def test_rodar_json():
    b64 = base64.b64encode(montar(tres_torres())).decode()
    r = json.loads(tip.rodar(json.dumps({"arquivo_b64": b64})))
    assert len(r["torres"]) == 3
    r = json.loads(tip.rodar(json.dumps({"arquivo_b64": base64.b64encode(b"lixo").decode()})))
    assert "erro" in r


REAL = Path(__file__).resolve().parents[2] / "2.0" / "referencia" / "01-CCCC-TIPIFICAÇÃO.xlsm"


@pytest.mark.skipif(not REAL.exists(), reason="planilha real ausente")
def test_planilha_real():
    # só verificações estruturais: os dados do cliente (códigos, números, contagens) não ficam no teste
    r = tip.ler_tipificacao(REAL.read_bytes())
    t = r["torres"]
    assert len(t) >= 1
    assert all(x["numero"] and x["estrutura"] for x in t)
    cods = [p["codigo"] for x in t for g in x["fundacoes"].values() for p in g.values() if p]
    assert any(tip.decompor_codigo(c) for c in cods)
    assert all("z_terreno_m" in x for x in t)
    prog = [x["progressiva_m"] for x in t if x["progressiva_m"] is not None]
    assert all(b >= a for a, b in zip(prog, prog[1:]))


def test_n_coordenada_nao_vira_seq_e_aviso_sem_numero():
    c1, c2 = cab_padrao()
    lin = tres_torres()
    for row in (c1, c2, *lin):
        del row[0]  # coluna "N°"
    r = tip.ler_tipificacao(montar(lin, cab=(c1, c2)))
    assert any("'N°'" in a for a in r["avisos"])
    assert [t["seq"] for t in r["torres"]] == [1, 2, 3]
    assert r["torres"][0]["n"] == 2000.0


def test_prof_nao_pega_prof_de_fundacao_sem_nspt():
    c1, c2 = cab_padrao()
    lin = tres_torres()
    for row in (c1, c2, *lin):
        del row[15:19]  # "Prof. (m)" e as 3 colunas de NSPT
    r = tip.ler_tipificacao(montar(lin, cab=(c1, c2)))
    assert all(t["prof_m"] is None for t in r["torres"])


def test_celula_com_texto_virgula():
    lin = tres_torres()
    lin[0][17] = "1,2"  # NSPT da 2ª profundidade
    r = tip.ler_tipificacao(montar(lin))
    assert r["torres"][0]["nspt"][1] == {"prof_m": 2.5, "golpes": 1.2}


def test_cabecalho_com_ordinal_n_o():
    """Cabeçalhos com "Nº" (ordinal masculino, U+00BA) em vez de "N°" (grau) são reconhecidos."""
    c1, c2 = cab_padrao()
    c2 = [x.replace("N°", "Nº") if isinstance(x, str) else x for x in c2]
    r = tip.ler_tipificacao(montar(tres_torres(), cab=(c1, c2)))
    assert not any("N°" in a for a in r["avisos"])
    assert [t["numero"] for t in r["torres"]] == ["A/1", "A/2", "A/3"]
    assert r["torres"][0]["seq"] == 1 and r["torres"][0]["boletim"] == "B-1"
