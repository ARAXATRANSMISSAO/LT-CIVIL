"""Alonso (motor/autores/tubulao/compressao_alonso): σadm = N/3 kgf/cm² (planilha RXXg; livro N/30 MPa), N = NSPT
inferior do solo, limitado a 20; σsol igual à do Terzaghi do tipo. Contas de referência feitas à mão nos comentários."""
import copy
import json
import math

from conftest import MOTOR, rodar_motor

PASTA = MOTOR / "autores" / "tubulao" / "compressao_alonso"


def carregar():
    ns = {}
    for p in (MOTOR / "autores" / "_base.py", PASTA / "calculo.py"):
        exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), ns)
    return ns


NS = carregar()
perto = lambda a, b: math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)


def pacote(tipo, **solo):
    p = json.loads((MOTOR / "autores" / tipo / "compressao_terzaghi" / "pacote.json").read_text(encoding="utf-8"))
    p = copy.deepcopy(p)
    p["solo"].update(solo)
    return p


def test_sigma_adm_da_tipificacao_ou_nspt_sobre_5():
    # decisão da usuária em 18/12/2026 (A2): σadm do solo na tipificação; em branco, NSPT inferior / 5; sem limite de N
    f = NS["alonso_sigma_adm"]
    assert f({"nspt_inf": 15}) == (3.0, "NSPT inferior / 5", 15.0)
    assert f({"nspt_inf": 35})[0] == 7.0
    assert f({"nspt_inf": 15, "sigma_adm_kgf_cm2": 0.8}) == (0.8, "digitada na tipificação", 15.0)
    assert f({"sigma_adm_kgf_cm2": 2.0})[0] == 2.0
    assert f({"sigma_adm_kgf_cm2": None, "nspt_inf": None}) is None


def test_tubulao_sem_base_conta_a_mao():
    # D = 0,8; L = 5; aderência 0,05 -> Ql = 0,05·10⁴·π·0,8·5 = 6283,19 kgf
    # σsol = (1,1·20500 + 8168,14 − 6283,19) / 0,502655 / 10⁴ = 4,861 -> 4,86 ; σadm = 30/5 = 6 ; FS = 6/4,86
    r = NS["calc_tsb_compressao_alonso"](pacote("tubulao_sem_base", aderencia_kgf_cm2=0.05, nspt_inf=30))
    assert perto(r["detalhe"]["sigma_sol_kgf_cm2"], 4.86)
    assert perto(r["fs"], 6 / 4.86) and r["atende"] == "ATENDE"


def test_tubulao_com_base_conta_a_mao():
    # D = 1; Db = 2; L = 4 -> trecho 4 − 3 = 1 m; Ql = 0,3·10⁴·π·1·1 = 9424,78
    # σsol = (22550 + 14398,97 − 9424,78) / π / 10⁴ = 0,876 -> 0,88 ; σadm digitada 1,0 ; FS = 1,0/0,88
    r = NS["calc_tcb_compressao_alonso"](pacote("tubulao_com_base", nspt_inf=10, sigma_adm_kgf_cm2=1.0))
    assert perto(r["detalhe"]["sigma_sol_kgf_cm2"], 0.88)
    assert perto(r["fs"], 1.0 / 0.88) and r["detalhe"]["origem_sigma_adm"] == "digitada na tipificação"


def test_mesma_sigma_sol_do_terzaghi():
    ns = {}
    for p in (MOTOR / "autores" / "_base.py", MOTOR / "autores" / "tubulao_com_base" / "compressao_terzaghi" / "calculo.py"):
        exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), ns)
    pac = pacote("tubulao_com_base", nspt_inf=10)
    assert perto(ns["calc_tcb_compressao_terzaghi"](pac)["campos"]["sigma_solicitante_kgf_cm2"],
                 NS["calc_tcb_compressao_alonso"](pac)["campos"]["sigma_solicitante_kgf_cm2"])


def test_nao_atende_com_n_baixo():
    # σsol 4,86 e N = 5 -> σadm = 1 -> FS = 0,206
    r = NS["calc_tsb_compressao_alonso"](pacote("tubulao_sem_base", aderencia_kgf_cm2=0.05, nspt_inf=5))
    assert r["atende"] == "NÃO ATENDE" and perto(r["fs"], 1 / 4.86)


def test_sem_nspt_nao_se_aplica():
    for v in (None, "", "abc", 0, -2):
        r = NS["calc_tsb_compressao_alonso"](pacote("tubulao_sem_base", nspt_inf=v))
        assert r["atende"] == "NA" and r["nao_aplica"], v
    r = NS["calc_tcb_compressao_alonso"](pacote("tubulao_com_base"))   # pacote antigo, sem a chave
    assert r["atende"] == "NA"


def test_atrito_vence_a_carga():
    # pacote de exemplo do tsb: σsol < 0 -> sem FS, atende, com aviso
    r = NS["calc_tsb_compressao_alonso"](pacote("tubulao_sem_base", nspt_inf=10))
    assert r["fs"] is None and r["atende"] == "ATENDE" and "atrito" in r["informacao"]


def test_motores_rodam_alonso_com_nspt():
    for tipo, ex, sid in (("tubulao_sem_base", "tubulao_sem_base/compressao_terzaghi/exemplo.json", "tsb"),
                          ("tubulao_com_base", "tubulao_com_base/compressao_terzaghi/exemplo.json", "tcb")):
        e = json.loads((MOTOR / "autores" / ex).read_text(encoding="utf-8"))
        for s in e["solos"]:
            s["nspt_inf"] = 12
        r = rodar_motor(tipo, MOTOR / "autores" / ex, {"solos": e["solos"]})
        for nome, linha in r["resultados"].items():
            a = linha["autores"]["compressao"][f"{sid}.compressao.alonso"]
            assert a["atende"] in ("ATENDE", "NÃO ATENDE"), (tipo, nome, a)
            assert perto(a["detalhe"]["sigma_adm_kgf_cm2"], 12 / 5)
