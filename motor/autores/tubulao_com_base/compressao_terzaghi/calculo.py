# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao_com_base/compressao_terzaghi/validar.py
# Tubulão com base · compressão · Terzaghi
import math


def verificar_compressao(solo, geometria, materiais, fatores, cargas_compressao):
    # Inputs!B106:F107. A área resistente é a área da BASE.
    g = geometria
    trecho_atrito = g.comprimento_enterrado_m-1.5*g.diametro_base_m
    if trecho_atrito < 0:
        raise ValueError("L < 1,5 Db: fórmula de atrito da referência fora do domínio adotado.")
    atrito = solo.aderencia_kgf_cm2*10000*math.pi*g.diametro_m*trecho_atrito
    pp = pesos_tubulao(g,materiais)["peso_proprio_max_kgf"]
    sig = arred_excel((materiais.coef_geotecnico*max(c.vertical_kgf for c in cargas_compressao)+pp-atrito)/g.area_base_m2/10000,2)
    criterio = PROFUNDIDADE_TENSAO_ADMISSIVEL[solo.nome]
    if criterio not in {"total", "fuste"}: raise ValueError("Profundidade deve ser total ou fuste.")
    profundidade = g.comprimento_enterrado_m if criterio == "total" else g.comprimento_fuste_m
    adm = arred_excel((solo.coesao_kgf_m2*fatores['Nc']*fatores['Sc']
        +solo.gamma_kgf_m3*profundidade*fatores['Nq']*fatores['Sq']
        +.5*solo.gamma_kgf_m3*g.diametro_base_m*fatores['Ngamma']*fatores['Sgamma'])/3/10000,2)
    return dict(sigma_solicitante_kgf_cm2=sig,sigma_admissivel_kgf_cm2=adm,
        profundidade_admissivel_m=profundidade, comprimento_atrito_m=trecho_atrito,
        compressao="ATENDE" if adm>=sig else "REVER")
