# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/sapata/compressao_terzaghi/validar.py
# Sapata · compressão · Terzaghi (e critério empírico)
import math


def sapata_sigma_adm_terzaghi(phi, c, gamma, L, A):
    """σadm = [c·Nc·Sc + γ·L·Nq·Sq + ½·γ·A·Nγ·0,6] / 3, em kgf/cm² (phi em radianos)."""
    nq=math.exp(math.pi*math.tan(phi))*math.tan(math.pi/4+phi/2)**2
    nc=(nq-1)/math.tan(phi);ng=2*(nq+1)*math.tan(phi)
    return (c*nc*(1+nq/nc)+gamma*L*nq*(1+math.tan(phi))+.5*gamma*A*ng*.6)/30000


def sapata_fatores_terzaghi(phi):
    """Nq, Nc, Nγ (as mesmas expressões de sapata_sigma_adm_terzaghi), para a memória passo a passo."""
    nq=math.exp(math.pi*math.tan(phi))*math.tan(math.pi/4+phi/2)**2
    nc=(nq-1)/math.tan(phi);ng=2*(nq+1)*math.tan(phi)
    return {"Nq": nq, "Nc": nc, "Ngamma": ng, "Sc": 1+nq/nc, "Sq": 1+math.tan(phi), "Sgamma": 0.6}


def sapata_fs_compressao_terzaghi(sadm, med, sb, tipo_carga):
    """FS = mín(σadm/σméd ; fator·σadm/σborda); fator 1,3 nas hipóteses de vento e 1,0 nas sem vento."""
    adm_b=sadm*(1.3 if tipo_carga!='construcao' else 1)
    return min(sadm/med,adm_b/sb)


def sapata_sigma_empirica(sigma_adm_ref, L, gamma):
    return sigma_adm_ref+L*gamma/10000


def sapata_fs_empirico(sempir, med, borda):
    return min(sempir/med,1.3*sempir/borda)


def _sap_min(hips, chave):
    # menor FS e a hipótese dele (a primeira, em empate, como _minimo do motor); FS infinito/None fica de fora
    v = [(h[chave], h["hipotese"]) for h in hips if h.get(chave) is not None and math.isfinite(h[chave])]
    return min(v, key=lambda x: x[0]) if v else (None, "")


def calc_sap_compressao_terzaghi(pacote):
    """Terzaghi (σadm teórico) e o critério empírico (σadm de referência + γ·L), como a planilha da sapata.
    Solicitações por hipótese (σméd, σborda com o contato parcial) vêm do motor da sapata no pacote."""
    s, g = pacote["solo"], pacote["geometria"]
    phi = math.radians(s["phi"]); L = g["L"]
    sadm = sapata_sigma_adm_terzaghi(phi, s["coesao"], s["gamma"], L, s["A"])
    sempir = sapata_sigma_empirica(s["sigma_adm"], L, s["gamma"])
    hips = []
    for h in pacote["compressao"]:
        fs = sapata_fs_compressao_terzaghi(sadm, h["sigma_media"], h["sigma_borda"], h.get("tipo_carga", "vento"))
        fe = sapata_fs_empirico(sempir, h["sigma_media"], h["sigma_borda_linear"])
        hips.append({"hipotese": h["hipotese"], "FS_compressao": fs, "FS_empirico": fe,
                     "atende": "ATENDE" if min(fs, fe) >= 1 else "NÃO ATENDE"})
    fs, hip = _sap_min(hips, "FS_compressao"); fe, _ = _sap_min(hips, "FS_empirico")
    atende = "ATENDE" if (fs is not None and fs >= 1 and fe is not None and fe >= 1) else "NÃO ATENDE"
    return {"fs": fs, "atende": atende, "hipotese": hip,
            "hipoteses": [{"nome": h["hipotese"], "fs": h["FS_compressao"], "atende": h["atende"]} for h in hips],
            "detalhe": {"sigma_adm_kgf_cm2": sadm, "sigma_emp_kgf_cm2": sempir, "FS_empirico_min": fe, "hipoteses": hips},
            "passos": ["σadm = [c·Nc·Sc + γ·L·Nq·Sq + ½·γ·A·Nγ·0,6] / 3",
                       "FS = mín(σadm/σméd ; fator·σadm/σborda), fator 1,3 com vento e 1,0 sem vento",
                       "Empírico: σemp = σadm,ref + γ·L; FS = mín(σemp/σméd ; 1,3·σemp/σborda)"],
            "campos": {}}


if "registrar" in globals():
    registrar({"id": "sap.compressao.terzaghi", "esforco": "compressao", "tipos": ["sapata"], "nome": "Terzaghi",
               "fonte": "Planilha de referência da sapata (linhas 34–46)", "situacao": "validado (planilha)", "padrao": True,
               "relatorio": True, "ordem": 10, "precisa": []}, calc_sap_compressao_terzaghi)
