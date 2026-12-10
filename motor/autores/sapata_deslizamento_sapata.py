# Motor de autor da primeira versão (cada autor um código). No navegador este arquivo é juntado ao motor da
# sapata antes dele; rodando em Python, o motor o carrega com exec. As expressões são as da planilha de referência.
# Sapata · deslizamento · método da planilha ("Sapata", pendência P3 do fluxograma).
import math


def sapata_fs_deslizamento(V, T, H, g, phi, A, c, coef_geo):
    """FS = [(V + Pfm + Ps)·tanφ + A²·c] / (γf·HR)."""
    return ((V+g['Pmin']+g['Ps'])*math.tan(phi)+A*A*c)/(math.hypot(T,H)*coef_geo)
