# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/sapata/tombamento_sapata/validar.py
# Sapata · tombamento · método da planilha ("Sapata", P3)
import math


def sapata_tombamento(V, h, altura, g, s, A, a, phi, gamma, qrt, coef_geo, h_usbr=None):
    """Devolve (Mt, Mtomb, Meq, FS tombamento, FS USBR).
    h = resultante horizontal √(T² + L²) (decisão da usuária em 17/12/2026, como a planilha RXX, célula B82);
    h_usbr = maior componente, só para o USBR informativo (a planilha usa MAX na célula B88)."""
    mt=h*altura; tomb=(coef_geo*V-g['Pmax'])*A/3+coef_geo*mt
    h_usbr=h if h_usbr is None else h_usbr
    tomb_usbr=(coef_geo*V-g['Pmax'])*A/3+coef_geo*h_usbr*altura
    meq=qrt*A/3
    ps1=(A-a)/2*(g['D']-s['La']/2)*A*gamma
    ps2a=g['D']**2*math.tan(phi)/2*A*gamma
    ps2b=math.pi/6*g['D']**3*math.tan(phi)**2*gamma
    ps2c=g['D']**2*math.tan(phi)/2*(A-a)/2*gamma
    meq_usbr=(ps1+ps2c)*(7*A+3*a)/12+(ps2a+ps2b)*(5*A+2*g['D']*math.tan(phi))/6
    fs_t=meq/tomb if tomb>0 else math.inf
    fs_u=meq_usbr/tomb_usbr if tomb_usbr>0 else math.inf
    return mt, tomb, meq, fs_t, fs_u
