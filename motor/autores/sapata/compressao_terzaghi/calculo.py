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
