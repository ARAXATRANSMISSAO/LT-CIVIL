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


def calc_sap_tombamento_sapata(pacote):
    s, g, cg = pacote["solo"], pacote["geometria"], pacote["coef_geo"]
    phi = math.radians(s["phi"]); altura = g["L"] + s["gmax"]
    qrt = pacote["Qrt_kgf"]   # Biarez, calculado pelo motor (o mesmo de sap.arrancamento.biarez)
    hips = []
    for h in pacote["tracao"]:
        hr = math.hypot(h["T"], h["L_carga"])
        mt, tomb, meq, fs, fsu = sapata_tombamento(h["V"], hr, altura, g, s, s["A"], s["a"], phi, s["gamma"], qrt, cg,
                                                   h_usbr=max(h["T"], h["L_carga"]))
        hips.append({"nome": h["hipotese"], "fs": fs, "FS_USBR": fsu, "HR_kgf": hr, "Mtomb_kgfm": tomb, "Meq_kgfm": meq,
                     "atende": "ATENDE" if fs >= 1 else "NÃO ATENDE"})
    v = [h for h in hips if math.isfinite(h["fs"])]
    m = min(v, key=lambda h: h["fs"]) if v else None
    return {"fs": m["fs"] if m else None, "atende": "ATENDE" if (m is None or m["fs"] >= 1) else "NÃO ATENDE", "hipotese": m["nome"] if m else "",
            "hipoteses": hips, "detalhe": {"Qrt_kgf": qrt, "altura_m": altura},
            "passos": ["Mtomb = (γf·T − PfM)·A/3 + γf·HR·(L + Gmáx), HR = √(T² + L²)", "Meq = Qrt·A/3", "FS = Meq / Mtomb ≥ 1,0 (USBR informativo)"],
            "campos": {}}


if "registrar" in globals():
    registrar({"id": "sap.tombamento.sapata", "esforco": "tombamento", "tipos": ["sapata"], "nome": "Sapata (método da planilha)",
               "fonte": "Planilha de referência da sapata (linhas 81–94)", "situacao": "validado (planilha)", "padrao": True,
               "relatorio": True, "ordem": 10, "precisa": []}, calc_sap_tombamento_sapata)
