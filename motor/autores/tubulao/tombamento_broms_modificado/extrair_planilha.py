"""Extrai da planilha ARAXA '09-CCCC-TUBULÃO - RXXg.xlsm' (2.0/referencia, fora do git) os casos do Broms modificado
(seção 3, 'Solos coesivos') das abas TEMPLATE-T-I..V e grava casos_planilha.json nesta pasta.

    py -3.13 -X utf8 motor/autores/tubulao/tombamento_broms_modificado/extrair_planilha.py
"""
import json
from pathlib import Path

import openpyxl

AQUI = Path(__file__).resolve().parent
XLSX = AQUI.parents[3] / "2.0" / "referencia" / "09-CCCC-TUBULÃO - RXXg.xlsm"
COLS_CB, COLS_SB = "BCDE", "IJKL"   # colunas das 4 hipóteses: com base (B..E) e sem base (I..L)
CARGA = "FGHI"                      # colunas das cargas (hipóteses 1..4 de compressão e 5..8 de tração)


def main():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    casos = []
    for rom in ("I", "II", "III", "IV", "V"):
        ws = wb[f"TEMPLATE-T-{rom}"]
        v = lambda c: ws[c].value
        caso = {
            "id": f"RXXg-T-{rom}",
            "fonte": "planilha ARAXA 09-CCCC-TUBULÃO - RXXg.xlsm, aba TEMPLATE-T-" + rom + ", seção 3 (Broms modificado, solos coesivos)",
            "entrada": {
                "coesao_kgf_m2": v("B13"), "gamma_kgf_m3": v("B11"), "phi_graus": v("B12"),
                "diametro_m": v("L9"), "afloramento_max_m": v("L11"),
                "comprimento_enterrado_com_base_m": v("L13"), "comprimento_enterrado_sem_base_m": v("M13"),
                "coef_geotecnico": v("F14"),
                "H_compressao_kgf": [v(c + "8") for c in CARGA], "H_tracao_kgf": [v(c + "13") for c in CARGA],
            },
            "esperado": {
                "lambda": v("B161"), "A_kgf": v("B162"),
                "verif_1a": v("B168"), "verif_2a": v("B183"),
                "hip1": {"n": v("B173"), "f": v("B174"), "yp": v("B175"), "Lmin_m": v("B176"),
                         "fs_com_base": [v(c + "178") for c in COLS_CB], "fs_sem_base": [v(c + "178") for c in COLS_SB]},
                "hip2": {"f": v("B190"), "l_linha": v("B191"), "yp": v("B192"), "yq": v("B193"), "h": v("B195"), "Q_kgf": v("B196"),
                         "Lmin_m": v("B197"),
                         "fs_com_base": [v(c + "199") for c in COLS_CB], "fs_sem_base": [v(c + "199") for c in COLS_SB]},
                "hip4": {"Lmin_m": v("B213"), "fs_com_base": [v(c + "215") for c in COLS_CB], "fs_sem_base": [v(c + "215") for c in COLS_SB]},
            },
            "material_na_aba": v("B158"),
            "fs_resumo_planilha": {"com_base": v("F19"), "sem_base": v("F25")},
            "tolerancia_rel": 1e-9,
        }
        casos.append(caso)
    (AQUI / "casos_planilha.json").write_text(json.dumps(casos, ensure_ascii=False, indent=1), encoding="utf-8")
    for c in casos:
        e = c["esperado"]
        print(c["id"], "cu", c["entrada"]["coesao_kgf_m2"], "A", e["A_kgf"], "1a", e["verif_1a"], "2a", e["verif_2a"],
              "FS1", round(e["hip1"]["fs_com_base"][0], 4), round(e["hip1"]["fs_sem_base"][0], 4),
              "FS2", round(e["hip2"]["fs_com_base"][0], 4), "FS4", round(e["hip4"]["fs_com_base"][0], 4),
              "material", c["material_na_aba"], "resumo", c["fs_resumo_planilha"])


if __name__ == "__main__":
    main()
