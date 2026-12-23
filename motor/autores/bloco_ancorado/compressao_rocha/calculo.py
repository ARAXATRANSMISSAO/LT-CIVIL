# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/bloco_ancorado/compressao_rocha/validar.py
# Bloco ancorado em rocha · compressão · tensão máxima na rocha
#
# Planilha: 2.0/referencia/BLOCO ANCORADO.xlsx, aba M5AH-VIb (0A), B100:F109.
# Livro: Fundações de Torres de LT (2004), eq. 7.38 (qmax = Nc/A² + 6ML/A³ + 6MT/A³), Nc com o peso de terra.
# N = C·γf + PfM + PS (PS com o γ da rocha, decisão R6 de 18/12/2026); momentos do motor do tipo (com a excentricidade
# do fuste inclinado quando ligada, R9). FS = σr / σmáx ≥ 1,00 (σr da tabela de rochas, R7).
# Decisão R10 (18/12): a coluna paralela de 6·1,3 = 7,8 kgf/cm² (H108:K109) era uma validação em paralelo: não entra.
# σmín ≥ 0 não é exigido (os chumbadores absorvem a tração), como a planilha; σmín vai no detalhe.
BA_COMP_FS_MIN = 1.0


def calc_ba_compressao_rocha(pacote):
    r, g = pacote["rocha"], pacote["geometria"]
    fs_min = float((pacote.get("fs_min") or {}).get("compressao", BA_COMP_FS_MIN))
    sr = float(r["sigma_r_kgf_cm2"])
    A = g["A_m"]
    hips = []
    for h in pacote["compressao"]:
        N = h["N_kgf"]
        smax = (N / A ** 2 + 6 * (h["M_T_kgfm"] + h["M_L_kgfm"]) / A ** 3) / 1e4
        smin = (N / A ** 2 - 6 * (h["M_T_kgfm"] + h["M_L_kgfm"]) / A ** 3) / 1e4
        fs = sr / smax
        hips.append({"nome": h["hipotese"], "fs": fs, "atende": "ATENDE" if fs >= fs_min else "NÃO ATENDE",
                     "N_kgf": N, "M_T_kgfm": h["M_T_kgfm"], "M_L_kgfm": h["M_L_kgfm"],
                     "sigma_max_kgf_cm2": smax, "sigma_min_kgf_cm2": smin})
    m = min(hips, key=lambda x: x["fs"]) if hips else None
    return {"fs": m["fs"] if m else None, "atende": m["atende"] if m else "NA", "hipotese": m["nome"] if m else "",
            "hipoteses": [{"nome": x["nome"], "fs": x["fs"], "atende": x["atende"]} for x in hips],
            "detalhe": {"sigma_r_kgf_cm2": sr, "FS_min": fs_min, "hipoteses": hips},
            "passos": ["N = C·γf + PfM + PS (PS com o γ da rocha)",
                       "σmáx = [N/A² + 6(MT + ML)/A³] / 10⁴", "FS = σr / σmáx ≥ " + f"{fs_min:g}".replace(".", ",")],
            "campos": {"FS_compressao": m["fs"] if m else None}}


if "registrar" in globals():
    registrar({"id": "ba.compressao.rocha", "tipos": ["bloco_ancorado"], "esforco": "compressao", "nome": "Tensão na rocha",
               "descricao": "Compressão do bloco ancorado · σmáx na rocha ≤ σr",
               "fonte": "BLOCO ANCORADO.xlsx (B100:F109); Fund. Torres LT (2004), eq. 7.38",
               "situacao": "método novo, validar", "padrao": True, "relatorio": True, "ordem": 10, "precisa": []},
              calc_ba_compressao_rocha)
