# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/sapata/deslizamento_sapata/validar.py
# Sapata · deslizamento · método da planilha ("Sapata", P3)
import math


def sapata_fs_deslizamento(V, T, H, g, phi, A, c, coef_geo):
    """FS = [(V + Pfm + Ps)·tanφ + A²·c] / (γf·HR)."""
    return ((V+g['Pmin']+g['Ps'])*math.tan(phi)+A*A*c)/(math.hypot(T,H)*coef_geo)
