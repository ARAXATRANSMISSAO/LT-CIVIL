# Motor de autor da primeira versão (cada autor um código). No navegador este arquivo é juntado ao motor da
# sapata antes dele; rodando em Python, o motor o carrega com exec. As expressões são as da planilha de referência.
# Sapata · arrancamento · Biarez (Grenoble), categoria 2, areia, ruptura generalizada.
import math


def arrancamento(s,g):
    # Biarez, categoria 2, areia, ruptura generalizada: B147:B154.
    if g['D'] >= g['Dc']:
        raise ValueError('D >= Dc: modelo localizado não habilitado; revisar antes de dimensionar.')
    if s['coesao'] != 0:
        raise ValueError('Este cadastro usa categoria 2 / areia / c=0. Modelo coesivo não habilitado.')
    phi=math.radians(s['phi']); rel=g['D']/(2*s['A']/math.pi)
    mg=-.5*math.tan(-phi)*(1-math.tan(-phi)*rel/3)
    ps=g['Psc'] if s['solo_cimento']=='Sim' else g['Ps']
    return 4*s['A']*g['D']**2*s['gamma']*mg+g['Pmin']+ps


def sapata_fs_arrancamento_biarez(qrt, V, coef_geo):
    return qrt/(coef_geo*V)
