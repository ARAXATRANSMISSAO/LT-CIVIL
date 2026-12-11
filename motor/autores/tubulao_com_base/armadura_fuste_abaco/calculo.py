# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao_com_base/armadura_fuste_abaco/validar.py
# Tubulão com base · armadura do fuste (N1) · ábaco (informativo; sem arredondar e = Md/Nd antes do ábaco — planilha TB, célula B212)
import math


def calc_tcb_armadura_fuste_abaco(pacote):
    solo, geometria, materiais = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"])
    armaduras, fatores = obj(pacote["armaduras"]), pacote["fatores"]
    cargas_compressao, cargas_tracao = obj(pacote["cargas_compressao"]), obj(pacote["cargas_tracao"])
    bitola_estribo_mm = pacote["estrutural"]["bitola_estribo_mm"]
    excentricidade_vertical_mm = pacote["opcoes"]["excentricidade_vertical_mm"]
    excentricidade_horizontal_mm = pacote["opcoes"]["excentricidade_horizontal_mm"]
    casos_c = []
    for carga in cargas_compressao:
        nd = arred_excel(carga.vertical_kgf * materiais.coef_estrutural, 0)
        md = momento_no_fuste(carga, solo, geometria, materiais, fatores["Kp"], excentricidade_vertical_mm, excentricidade_horizontal_mm)
        casos_c.append((carga.hipotese, nd, md))
    caso_c = max(casos_c, key=lambda x: x[2])

    casos_t = []
    for carga in cargas_tracao:
        nd = arred_excel(carga.vertical_kgf * materiais.coef_estrutural, 0)
        md = momento_no_fuste(carga, solo, geometria, materiais, fatores["Kp"], excentricidade_vertical_mm, excentricidade_horizontal_mm)
        e = md / nd  # TB!B212: sem arredondamento antes da interpolação
        nu = (1 / (0.85 * materiais.fcd_mpa * 10)) * nd / (geometria.diametro_m * 100) ** 2
        mu = nu * (e / geometria.diametro_m)
        tabela = ABACO_54 if geometria.diametro_m * 0.05 >= materiais.cobrimento_cm / 100 else ABACO_52
        omega = interpolar_abaco(nu, mu, tabela)
        casos_t.append((carga.hipotese, nd, md, e, nu, mu, omega))
    caso_t = max(casos_t, key=lambda x: x[6])
    hipotese, nd, md, e, nu, mu, omega_abaco = caso_t
    omega = omega_abaco

    rho = omega * (0.85 * materiais.fcd_mpa / materiais.fyd_mpa)
    rho_percentual = arred_cima_excel(rho * 100, 3)
    area_secao_cm2 = math.pi * (geometria.diametro_m * 100) ** 2 / 4
    as_calculada = arred_cima_excel(rho_percentual / 100 * area_secao_cm2, 2)
    as_minima = arred_excel(armaduras.taxa_minima_longitudinal * area_secao_cm2, 2)
    as_requerida = max(as_calculada, as_minima)

    escolha, alternativas = selecionar_bitola_longitudinal(
        as_requerida, geometria, materiais, armaduras, bitola_estribo_mm
    )
    bitola_longitudinal_mm = escolha["bitola_mm"]
    n_barras = escolha["n_barras"]
    as_adotada = escolha["as_adotada_cm2"]
    espacamento = escolha["espacamento_cm"]

    phi_cm = bitola_longitudinal_mm / 10
    lb = max(phi_cm / 4 * (materiais.fyd_mpa / materiais.fbd_mpa), phi_cm * 25)
    lb_min = max(0.3 * lb, 10 * phi_cm, 10)
    fator_momento = 1 if md == 0 else 2
    transpasse_calculado = (
        fator_momento * (lb_min if as_calculada == 0 else
        armaduras.alfa_gancho * (as_calculada / as_adotada) * max(lb, lb_min))
    )
    # Adota sempre o próximo múltiplo de 5 cm, sem reduzir o valor calculado.
    transpasse = _arredondar_transpasse(transpasse_calculado, fator_momento)

    campos = {
        "hipotese_compressao_n1": caso_c[0], "Nd_compressao_kgf": caso_c[1], "Md_compressao_kgfm": caso_c[2],
        "hipotese_tracao_n1": hipotese, "Nd_tracao_kgf": nd, "Md_tracao_kgfm": md,
        "nu": nu, "mu": mu, "omega": omega, "rho_percentual": rho_percentual,
        "As_calculada_cm2": as_calculada, "As_minima_cm2": as_minima, "As_requerida_cm2": as_requerida,
        "As_adotada_cm2": as_adotada, "bitola_longitudinal_mm": bitola_longitudinal_mm,
        "quantidade_minima_por_area": escolha["n_por_area"], "quantidade_barras": n_barras,
        "espacamento_longitudinal_cm": espacamento, "faixa_espacamento_n1": escolha["faixa"],
        "transpasse_cm": transpasse,
    }

    PASSOS = ["Nd = γ·N; Md do momento no fuste (cargas de tração)", "ν = Nd/(0,85·fcd·A), μ = ν·e/D (e = Md/Nd sem arredondar)", "ω pelo ábaco (interpolação)", "As = ω·0,85·fcd/fyd·A; As,req = máx(As, As,mín)", "bitola e quantidade pelo critério da planilha; transpasse"]

    # não atende com espaçamento fora da faixa (classificação REVER); o ábaco não verifica MRd
    atende = "NÃO ATENDE" if campos["faixa_espacamento_n1"] == "REVER" else "ATENDE"
    return {"fs": None, "atende": atende, "hipotese": campos["hipotese_tracao_n1"],
            "hipoteses": [{"nome": campos["hipotese_tracao_n1"], "fs": None, "atende": atende}],
            "detalhe": campos,
            "passos": PASSOS,
            "campos": campos,
            "informacao": "informativo — conferência com a planilha"}

registrar({"id": "tcb.armadura_fuste.abaco", "esforco": "armadura_fuste", "tipos": ["tubulao_com_base"], "nome": "Ábaco",
           "fonte": "Ábaco de dimensionamento da planilha de referência do tubulão", "situacao": "informativo",
           "padrao": False, "relatorio": False, "ordem": 20, "precisa": ["bitola_estribo_mm"]}, calc_tcb_armadura_fuste_abaco)
