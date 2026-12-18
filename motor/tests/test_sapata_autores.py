"""Sapata convertida para "cada autor um motor" (decisão da usuária, A6, 18/12/2026): os autores registrados
(sap.compressao.terzaghi, sap.arrancamento.biarez, sap.tombamento.sapata, sap.deslizamento.sapata) devem dar exatamente
os mesmos FS e situações que a linha do solo já validada. E o Alonso da sapata (σadm = N/5, borda ≤ 1,3·σadm sempre)."""
import json
import math

import pytest

from conftest import MOTOR, rodar_motor

EXEMPLO = MOTOR / "autores" / "sapata" / "compressao_terzaghi" / "exemplo.json"
RXX = json.loads((MOTOR / "autores" / "sapata" / "tombamento_sapata" / "casos_rxx.json").read_text(encoding="utf-8"))
MAPA = {  # esforço, id, FS mínimo da linha, situação da linha
    "compressao": ("sap.compressao.terzaghi", "FS_compressao_min", "compressao", "hip_compressao"),
    "arrancamento": ("sap.arrancamento.biarez", "FS_arrancamento_min", "arrancamento", "hip_arrancamento"),
    "tombamento": ("sap.tombamento.sapata", "FS_tombamento_min", "tombamento", "hip_tombamento"),
    "deslizamento": ("sap.deslizamento.sapata", "FS_deslizamento_min", "deslizamento", "hip_deslizamento"),
}


def _entradas():
    yield "exemplo", None
    for k, c in RXX.items():
        yield "rxx_" + k, c["entrada"]


@pytest.mark.parametrize("nome,entrada", list(_entradas()), ids=[n for n, _ in _entradas()])
def test_autores_iguais_a_linha(nome, entrada, tmp_path):
    caminho = EXEMPLO
    if entrada is not None:
        caminho = tmp_path / "e.json"; caminho.write_text(json.dumps(entrada), encoding="utf-8")
    r = rodar_motor("sapata", caminho)
    if not r["resultados"]:   # RXX solo I: a base sai da tabela kc/ks (pendência S3, erro anterior à conversão)
        assert all("kc/ks" in m for m in r["erros"].values()), r["erros"]
        pytest.skip("erro conhecido da base (S3)")
    for solo, lin in r["resultados"].items():
        for esf, (aid, kfs, kst, khip) in MAPA.items():
            a = lin["autores"][esf][aid]
            assert not a.get("erro"), (solo, esf, a.get("erro"))
            assert (a["fs"] is None and lin[kfs] is None) or math.isclose(a["fs"], lin[kfs], rel_tol=1e-12), (solo, esf, a["fs"], lin[kfs])
            assert (a["atende"] == "ATENDE") == (lin[kst] == "ATENDE"), (solo, esf)
            assert str(a["hipotese"]) == str(lin[khip]), (solo, esf)


def test_alonso_sapata_conta_a_mao(tmp_path):
    e = json.loads(EXEMPLO.read_text(encoding="utf-8"))
    for s, n in zip(e["solos"], (20, 10, 4)):
        s["nspt_inf"] = n
    caminho = tmp_path / "e.json"; caminho.write_text(json.dumps(e), encoding="utf-8")
    r = rodar_motor("sapata", caminho)
    for (solo, lin), n in zip(r["resultados"].items(), (20, 10, 4)):
        a = lin["autores"]["compressao"]["sap.compressao.alonso"]
        adm = n / 5
        esperado = min(min(adm / h["sigma_media"], 1.3 * adm / h["sigma_borda"]) for h in r["tabelas"][solo]["compressao"])
        assert math.isclose(a["fs"], esperado, rel_tol=1e-12) and math.isclose(a["detalhe"]["sigma_adm_kgf_cm2"], adm)
        # 1,3 também nas hipóteses sem vento (decisão A7)
        assert all(math.isclose(h["FS_borda"], 1.3 * adm / h["sigma_borda_kgf_cm2"]) for h in a["detalhe"]["hipoteses"])


def test_alonso_sapata_ignora_sigma_digitada(tmp_path):
    # a coluna σadm da tipificação foi retirada (18/12): mesmo que venha um valor, vale NSPT inferior / 5
    e = json.loads(EXEMPLO.read_text(encoding="utf-8"))
    e["solos"][0]["nspt_inf"] = 20; e["solos"][0]["sigma_adm_kgf_cm2"] = 0.8
    caminho = tmp_path / "e.json"; caminho.write_text(json.dumps(e), encoding="utf-8")
    r = rodar_motor("sapata", caminho)
    a = r["resultados"][e["solos"][0]["nome"]]["autores"]["compressao"]["sap.compressao.alonso"]
    assert a["detalhe"]["sigma_adm_kgf_cm2"] == 4.0 and a["detalhe"]["origem_sigma_adm"] == "NSPT inferior / 5"


def test_alonso_sapata_sem_nspt_nao_se_aplica():
    r = rodar_motor("sapata", EXEMPLO)
    for lin in r["resultados"].values():
        a = lin["autores"]["compressao"]["sap.compressao.alonso"]
        assert a["atende"] == "NA" and a["nao_aplica"]
