# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao_sem_base/tombamento_broms_planilha/validar.py
# Tubulão sem base · tombamento · Broms (planilha ARAXA)
import math


def calc_tsb_tombamento_broms_planilha(pacote):
    solo, geometria, materiais = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"])
    fatores = pacote["fatores"]
    todas_cargas = obj(pacote["cargas_compressao"]) + obj(pacote["cargas_tracao"])
    h_max = max(c.horizontal_kgf for c in todas_cargas)
    md = arred_excel(materiais.coef_geotecnico * h_max * geometria.altura_max_m, 1)
    mr = arred_excel(0.5 * geometria.diametro_m * solo.gamma_kgf_m3 * geometria.comprimento_enterrado_m ** 3 * fatores["Kp"], 1)
    fs = arred_excel(mr / md, 2)
    detalhe = {"H_max_kgf": h_max, "gamma_f": materiais.coef_geotecnico, "altura_max_m": geometria.altura_max_m, "L_m": geometria.comprimento_enterrado_m,
               "G_max_m": geometria.afloramento_max_m, "D_m": geometria.diametro_m, "gamma_kgf_m3": solo.gamma_kgf_m3, "Kp": fatores["Kp"], "Md_kgfm": md, "Mr_kgfm": mr}
    campos = {"momento_solicitante_kgfm": md, "momento_resistente_kgfm": mr, "fs_tombamento": fs, "tombamento": "ATENDE" if mr > md else "REVER",
            "detalhe_tombamento": detalhe}
    atende = "ATENDE" if campos["tombamento"] == "ATENDE" else "NÃO ATENDE"
    fs = campos["fs_tombamento"]
    return {"fs": fs, "atende": atende, "hipotese": "Broms (planilha)", "hipoteses": [{"nome": "Broms (planilha)", "fs": fs, "atende": atende}],
            "detalhe": detalhe, "passos": ["Md = γf·Hmáx·(L + Gmáx)", "Mr = ½·D·γ·L³·Kp", "FS = Mr / Md"], "campos": campos}

registrar({"id": "tsb.tombamento.broms_planilha", "esforco": "tombamento", "tipos": ["tubulao_sem_base"], "nome": "Broms (planilha ARAXA)",
           "fonte": "Planilha de referência do tubulão", "situacao": "validado (planilha)", "padrao": True,
           "relatorio": True, "ordem": 10, "precisa": []}, calc_tsb_tombamento_broms_planilha)
