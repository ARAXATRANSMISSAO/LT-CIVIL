# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao_sem_base/tombamento_broms_planilha/validar.py
# Tubulão sem base · tombamento · Broms (planilha ARAXA)
import math


def verificar_tombamento(solo, geometria, materiais, fatores, todas_cargas):
    h_max = max(c.horizontal_kgf for c in todas_cargas)
    md = arred_excel(materiais.coef_geotecnico * h_max * geometria.altura_max_m, 1)
    mr = arred_excel(0.5 * geometria.diametro_m * solo.gamma_kgf_m3 * geometria.comprimento_enterrado_m ** 3 * fatores["Kp"], 1)
    fs = arred_excel(mr / md, 2)
    detalhe = {"H_max_kgf": h_max, "gamma_f": materiais.coef_geotecnico, "altura_max_m": geometria.altura_max_m, "L_m": geometria.comprimento_enterrado_m,
               "G_max_m": geometria.afloramento_max_m, "D_m": geometria.diametro_m, "gamma_kgf_m3": solo.gamma_kgf_m3, "Kp": fatores["Kp"], "Md_kgfm": md, "Mr_kgfm": mr}
    return {"momento_solicitante_kgfm": md, "momento_resistente_kgfm": mr, "fs_tombamento": fs, "tombamento": "ATENDE" if mr > md else "REVER",
            "detalhe_tombamento": detalhe}
