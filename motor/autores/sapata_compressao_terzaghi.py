# Motor de autor da primeira versão (cada autor um código). No navegador este arquivo é juntado ao motor da
# sapata antes dele; rodando em Python, o motor o carrega com exec. As expressões são as da planilha de referência.
# Sapata · compressão · Terzaghi (capacidade de carga) e critério empírico da planilha.
import math


def sapata_sigma_adm_terzaghi(phi, c, gamma, L, A):
    """σadm = [c·Nc·Sc + γ·L·Nq·Sq + ½·γ·A·Nγ·0,6] / 3, em kgf/cm² (phi em radianos)."""
    nq=math.exp(math.pi*math.tan(phi))*math.tan(math.pi/4+phi/2)**2
    nc=(nq-1)/math.tan(phi);ng=2*(nq+1)*math.tan(phi)
    return (c*nc*(1+nq/nc)+gamma*L*nq*(1+math.tan(phi))+.5*gamma*A*ng*.6)/30000


def sapata_fs_compressao_terzaghi(sadm, med, sb, tipo_carga):
    """FS = mín(σadm/σméd ; fator·σadm/σborda); fator 1,3 nas hipóteses de vento e 1,0 nas sem vento."""
    adm_b=sadm*(1.3 if tipo_carga!='construcao' else 1)
    return min(sadm/med,adm_b/sb)


def sapata_sigma_empirica(sigma_adm_ref, L, gamma):
    return sigma_adm_ref+L*gamma/10000


def sapata_fs_empirico(sempir, med, borda):
    return min(sempir/med,1.3*sempir/borda)
