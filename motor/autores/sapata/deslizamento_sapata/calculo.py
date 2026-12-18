# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/sapata/deslizamento_sapata/validar.py
# Sapata · deslizamento · método da planilha ("Sapata", P3)
import math


def sapata_fs_deslizamento(V, T, H, g, phi, A, c, coef_geo):
    """FS = [(V + Pfm + Ps)·tanφ + A²·c] / (γf·HR)."""
    return ((V+g['Pmin']+g['Ps'])*math.tan(phi)+A*A*c)/(math.hypot(T,H)*coef_geo)


def calc_sap_deslizamento_sapata(pacote):
    s, g, cg = pacote["solo"], pacote["geometria"], pacote["coef_geo"]
    phi = math.radians(s["phi"])
    hips = [{"nome": h["hipotese"], "fs": sapata_fs_deslizamento(h["V"], h["T"], h["L_carga"], g, phi, s["A"], s["coesao"], cg)}
            for h in pacote["compressao"]]
    for h in hips:
        h["atende"] = "ATENDE" if h["fs"] >= 1 else "NÃO ATENDE"
    m = min(hips, key=lambda h: h["fs"]) if hips else None
    return {"fs": m["fs"] if m else None, "atende": ("ATENDE" if m and m["fs"] >= 1 else "NÃO ATENDE"), "hipotese": m["nome"] if m else "",
            "hipoteses": hips, "detalhe": {}, "passos": ["FS = [(V + Pfm + Ps)·tanφ + A²·c] / (γf·HR) ≥ 1,0"], "campos": {}}


if "registrar" in globals():
    registrar({"id": "sap.deslizamento.sapata", "esforco": "deslizamento", "tipos": ["sapata"], "nome": "Sapata (método da planilha)",
               "fonte": "Planilha de referência da sapata (linha 168)", "situacao": "validado (planilha)", "padrao": True,
               "relatorio": True, "ordem": 10, "precisa": []}, calc_sap_deslizamento_sapata)
