# Motor de autor da primeira versão (cada autor um código). No navegador este arquivo é juntado ao motor da
# sapata antes dele; rodando em Python, o motor o carrega com exec. As expressões são as da planilha de referência.
# Sapata · tombamento · método da planilha ("Sapata", pendência P3 do fluxograma); USBR informativo.
import math


def sapata_tombamento(V, h, altura, g, s, A, a, phi, gamma, qrt, coef_geo):
    """Devolve (Mt, Mtomb, Meq, FS tombamento, FS USBR)."""
    mt=h*altura; tomb=(coef_geo*V-g['Pmax'])*A/3+coef_geo*mt
    meq=qrt*A/3
    ps1=(A-a)/2*(g['D']-s['La']/2)*A*gamma
    ps2a=g['D']**2*math.tan(phi)/2*A*gamma
    ps2b=math.pi/6*g['D']**3*math.tan(phi)**2*gamma
    ps2c=g['D']**2*math.tan(phi)/2*(A-a)/2*gamma
    meq_usbr=(ps1+ps2c)*(7*A+3*a)/12+(ps2a+ps2b)*(5*A+2*g['D']*math.tan(phi))/6
    fs_t=meq/tomb if tomb>0 else math.inf
    fs_u=meq_usbr/tomb if tomb>0 else math.inf
    return mt, tomb, meq, fs_t, fs_u
