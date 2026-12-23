# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/bloco_ancorado/deslizamento_atrito/validar.py
# Bloco ancorado em rocha · deslizamento · atrito rocha × concreto (compressão)
#
# Livro: Fund. Torres LT (2004), p.180–181: na compressão o H é resistido pelo atrito rocha × concreto; na tração, pelos
# chumbadores (H/n por chumbador, verificado na tensão combinada do aço, no motor do tipo). O livro não dá fórmula nem μ.
# A planilha não verifica (decisão R11, 18/12/2026: incluir).
# Como a sapata: FS = μ·(C + PP + PS) / (γf·HR) ≥ 1,00, com o perfil mínimo (PP e PS com Gmin/Lfmin) e sem majorar a vertical.
# μ (atrito rocha × concreto) vem da tabela de rochas; sem μ, não se aplica.
BA_DESL_FS_MIN = 1.0


def calc_ba_deslizamento_atrito(pacote):
    r, g = pacote["rocha"], pacote["geometria"]
    mu = r.get("mu_atrito")
    if mu is None or not float(mu) > 0:
        return {"fs": None, "atende": "NA", "hipotese": "", "hipoteses": [], "detalhe": {}, "passos": [], "campos": {},
                "nao_aplica": "sem o coeficiente de atrito rocha × concreto (μ): informe-o na rocha do bloco"}
    mu = float(mu)
    fs_min = float((pacote.get("fs_min") or {}).get("deslizamento", BA_DESL_FS_MIN))
    cg = pacote["coef_carga"]
    hips = []
    for h in pacote["compressao"]:
        Nres = h["C_kgf"] + g["PP_kgf"] + g["PS_min_kgf"]   # perfil mínimo coerente (fuste e terra)
        Hd = h["HR_kgf"] * cg
        fs = mu * Nres / Hd if Hd > 0 else float("inf")
        hips.append({"nome": h["hipotese"], "fs": fs, "atende": "ATENDE" if fs >= fs_min else "NÃO ATENDE",
                     "N_resistente_kgf": Nres, "HR_d_kgf": Hd})
    m = min(hips, key=lambda x: x["fs"]) if hips else None
    return {"fs": m["fs"] if m else None, "atende": m["atende"] if m else "NA", "hipotese": m["nome"] if m else "",
            "hipoteses": [{"nome": x["nome"], "fs": x["fs"], "atende": x["atende"]} for x in hips],
            "detalhe": {"mu": mu, "FS_min": fs_min, "hipoteses": hips},
            "passos": ["FS = μ·(C + PP + PS) / (γf·HR) ≥ " + f"{fs_min:g}".replace(".", ","),
                       "Na tração o H vai para os chumbadores (tensão combinada no aço)"],
            "campos": {"FS_deslizamento": m["fs"] if m else None}}


if "registrar" in globals():
    registrar({"id": "ba.deslizamento.atrito", "tipos": ["bloco_ancorado"], "esforco": "deslizamento",
               "nome": "Atrito rocha × concreto",
               "descricao": "Deslizamento do bloco ancorado na compressão · atrito rocha × concreto",
               "fonte": "Fund. Torres LT (2004), p.180–181 (sem fórmula); mesma forma da sapata",
               "situacao": "método novo, validar", "padrao": True, "relatorio": True, "ordem": 10, "precisa": []},
              calc_ba_deslizamento_atrito)
