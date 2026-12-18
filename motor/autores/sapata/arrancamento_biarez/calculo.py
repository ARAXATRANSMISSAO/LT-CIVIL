# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/sapata/arrancamento_biarez/validar.py
# Sapata · arrancamento · Biarez (Grenoble)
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


def calc_sap_arrancamento_biarez(pacote):
    s, g, cg = pacote["solo"], pacote["geometria"], pacote["coef_geo"]
    qrt = arrancamento(s, g)
    hips = [{"nome": h["hipotese"], "fs": sapata_fs_arrancamento_biarez(qrt, h["V"], cg)} for h in pacote["tracao"]]
    for h in hips:
        h["atende"] = "ATENDE" if h["fs"] >= 1 else "NÃO ATENDE"
    m = min(hips, key=lambda h: h["fs"]) if hips else None
    return {"fs": m["fs"] if m else None, "atende": "ATENDE" if (m is None or m["fs"] >= 1) else "NÃO ATENDE", "hipotese": m["nome"] if m else "",
            "hipoteses": hips, "detalhe": {"Qrt_kgf": qrt, "D_m": g["D"], "Dc_m": g["Dc"]},
            "passos": ["Qrt = 4·A·D²·γ·Mγ + Pfm + Ps (categoria 2, ruptura generalizada)", "FS = Qrt / (γf·T) ≥ 1,0"], "campos": {}}


if "registrar" in globals():
    registrar({"id": "sap.arrancamento.biarez", "esforco": "arrancamento", "tipos": ["sapata"], "nome": "Biarez (Grenoble)",
               "fonte": "Biarez e Barraud (CIGRÉ 1968); planilha de referência da sapata (linhas 147–154)", "situacao": "validado (planilha)",
               "padrao": True, "relatorio": True, "ordem": 10, "precisa": []}, calc_sap_arrancamento_biarez)
