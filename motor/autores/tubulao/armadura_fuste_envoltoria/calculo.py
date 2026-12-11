# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao/armadura_fuste_envoltoria/validar.py
# Tubulão (com e sem base) · armadura do fuste (N1) · envoltória N×M (NBR 6118)
import math
import numpy as np


def calc_tub_armadura_fuste_envoltoria(pacote):
    solo, geometria, materiais = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"])
    armaduras, fatores = obj(pacote["armaduras"]), pacote["fatores"]
    cargas_compressao, cargas_tracao = obj(pacote["cargas_compressao"]), obj(pacote["cargas_tracao"])
    bitola_estribo_mm = pacote["estrutural"]["bitola_estribo_mm"]
    excentricidade_vertical_mm = pacote["opcoes"]["excentricidade_vertical_mm"]
    excentricidade_horizontal_mm = pacote["opcoes"]["excentricidade_horizontal_mm"]
    lancamento = pacote["opcoes"]["lancamento_mxmy"]
    # Uma única análise pela envoltória N×M define a As; as bitolas saem
    # dessa área pelo mesmo critério da planilha (selecionar_bitola_longitudinal).
    casos = _casos_n1(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, excentricidade_vertical_mm, excentricidade_horizontal_mm)
    d_cm = geometria.diametro_m * 100
    area_secao_cm2 = math.pi * d_cm ** 2 / 4
    sigma_cd = alfa_c(materiais.fck_mpa) * materiais.fcd_mpa * 10
    fyd = materiais.fyd_mpa * 10
    y_conc, a_conc = secao_circular(d_cm)
    env_args = (y_conc, a_conc, sigma_cd, fyd, materiais.fck_mpa)

    # Barras de referência: maior bitola disponível (menor braço, a favor da segurança).
    bitola_ref_mm = max(armaduras.bitolas_longitudinais_disponiveis_mm)
    raio_ref = _raio_barras_cm(geometria, materiais, bitola_ref_mm, bitola_estribo_mm)
    anel = Envoltoria(y_conc, a_conc, barras_circulares(48, raio_ref), sigma_cd, fyd, materiais.fck_mpa)
    as_max = 0.08 * area_secao_cm2  # NBR 6118, 17.3.5.3.2
    as_casos = []
    for c in casos:
        As = anel.as_necessaria(c["Nd"], c["md"] * 100, as_max)
        if As is None:
            raise ValueError(f"Hipótese {c['hipotese']} ({c['tipo']}): As > 8% da seção — aumentar o diâmetro.")
        as_casos.append(As)
    i_gov = int(np.argmax(as_casos))
    gov = casos[i_gov]

    compressao = [c for c in casos if c["tipo"] == "compressão"]
    tracao = [(c, a) for c, a in zip(casos, as_casos) if c["tipo"] == "tração"]
    caso_c = max(compressao, key=lambda c: c["md"]) if compressao else {"hipotese": "", "nd": 0, "md": 0}
    caso_t = max(tracao, key=lambda x: x[1])[0] if tracao else {"hipotese": "", "nd": 0, "md": 0}

    # ν e μ no padrão da planilha (referência para comparar com o ábaco)
    nd, md = caso_t["nd"], caso_t["md"]
    nu = (1 / (0.85 * materiais.fcd_mpa * 10)) * nd / d_cm ** 2
    mu = nu * (abs(md) / nd / geometria.diametro_m) if nd else 0.0
    tabela = ABACO_54 if geometria.diametro_m * 0.05 >= materiais.cobrimento_cm / 100 else ABACO_52
    try:
        omega_abaco = interpolar_abaco(nu, mu, tabela)
    except ValueError:
        omega_abaco = None

    as_calculada = arred_cima_excel(as_casos[i_gov], 2)
    omega = as_calculada * fyd / (area_secao_cm2 * sigma_cd)
    rho_percentual = arred_cima_excel(as_calculada / area_secao_cm2 * 100, 3)
    as_minima = arred_excel(armaduras.taxa_minima_longitudinal * area_secao_cm2, 2)
    as_requerida = max(as_calculada, as_minima)

    escolha, alternativas = selecionar_bitola_longitudinal(
        as_requerida, geometria, materiais, armaduras, bitola_estribo_mm
    )
    bitola_longitudinal_mm = escolha["bitola_mm"]
    n_barras = escolha["n_barras"]
    as_adotada = escolha["as_adotada_cm2"]
    espacamento = escolha["espacamento_cm"]

    raio = _raio_barras_cm(geometria, materiais, bitola_longitudinal_mm, bitola_estribo_mm)
    verif, i_pior, env_adotada, _ = _verificar_barras(env_args, casos, n_barras, raio, escolha["area_barra_cm2"])
    pior = casos[i_pior]
    mrd, utilizacao = verif[i_pior]["MRd_kgfm"], verif[i_pior]["utilizacao"]

    phi_cm = bitola_longitudinal_mm / 10
    lb = max(phi_cm / 4 * (materiais.fyd_mpa / materiais.fbd_mpa), phi_cm * 25)
    lb_min = max(0.3 * lb, 10 * phi_cm, 10)
    fator_momento = 1 if gov["md"] == 0 else 2
    transpasse_calculado = (
        fator_momento * (lb_min if as_calculada == 0 else
        armaduras.alfa_gancho * (as_calculada / as_adotada) * max(lb, lb_min))
    )
    transpasse = _arredondar_transpasse(transpasse_calculado, fator_momento)

    print(f"Solo {solo.nome} | N1 pela envoltória N×M (NBR 6118) | barras de referência Ø {bitola_ref_mm:g} mm no raio {raio_ref:.1f} cm")
    for c, a in zip(casos, as_casos):
        extra = ""
        if c["tipo"] == "compressão":
            extra = f"  [M1d = {abs(c['md1']):.0f}, M1d,mín = {c['m1d_min']:.0f}, λ = {c['lambda']:.1f} (λ1 = {c['lambda_lim']:.1f})" + (f", M2d = {c['m2d']:.0f}]" if c["m2d"] else ", sem 2ª ordem]")
        print(f"   {c['tipo']:<11} {c['hipotese']:<12} Nd = {c['nd']:>9.0f} kgf  Md = {abs(c['md']):>9.0f} kgf·m  ->  As = {a:6.2f} cm²{extra}")
    print(f"   Governa: {gov['tipo']} {gov['hipotese']} | As,calc = {as_calculada:.2f} cm² (ω = {omega:.3f}"
          + (f"; ábaco ω = {omega_abaco:.3f}" if omega_abaco is not None else "; fora do ábaco") + f") | As,mín = {as_minima:.2f} cm²")
    print(f"   Adotado: {n_barras} Ø {bitola_longitudinal_mm:g} mm = {as_adotada:.2f} cm² | mais solicitada: {pior['tipo']} {pior['hipotese']} — "
          f"Md = {abs(pior['md']):.0f} kgf·m, MRd = {mrd:.0f} kgf·m (Md/MRd = {utilizacao:.2f})")

    mxmy = _mxmy_tubulao(casos, as_casos, geometria, n_barras, raio, escolha["area_barra_cm2"], sigma_cd, fyd, materiais.fck_mpa, lancamento)
    alternativas_n1 = _alternativas_n1(env_args, casos, mxmy["contornos"], geometria, materiais, armaduras,
                                       bitola_estribo_mm, as_requerida, escolha)

    campos = {
        "mxmy_n1": mxmy,
        "hipotese_compressao_n1": caso_c["hipotese"], "Nd_compressao_kgf": caso_c["nd"], "Md_compressao_kgfm": caso_c["md"],
        "hipotese_tracao_n1": caso_t["hipotese"], "Nd_tracao_kgf": nd, "Md_tracao_kgfm": md,
        "nu": nu, "mu": mu, "omega": omega, "omega_abaco": omega_abaco, "rho_percentual": rho_percentual,
        "As_calculada_cm2": as_calculada, "As_minima_cm2": as_minima, "As_requerida_cm2": as_requerida,
        "As_adotada_cm2": as_adotada, "bitola_longitudinal_mm": bitola_longitudinal_mm,
        "quantidade_minima_por_area": escolha["n_por_area"], "quantidade_barras": n_barras,
        "espacamento_longitudinal_cm": espacamento, "faixa_espacamento_n1": escolha["faixa"],
        "transpasse_cm": transpasse,
        "metodo_n1": "Envoltória N×M — NBR 6118",
        "caso_governante_n1": f"{gov['tipo']} {gov['hipotese']}",
        "hipotese_verificacao_n1": f"{pior['tipo']} {pior['hipotese']}",
        "alternativas_n1": alternativas_n1,
        "MRd_n1_kgfm": mrd, "utilizacao_n1": utilizacao,
        "casos_n1": [{"tipo": c["tipo"], "hipotese": c["hipotese"], "Nd_kgf": c["Nd"], "Md_kgfm": abs(c["md"]), "M1d_kgfm": abs(c["md1"]),
                      "M1d_min_kgfm": c["m1d_min"], "M2d_kgfm": c["m2d"], "lambda": c["lambda"], "lambda_lim": c["lambda_lim"], "As_cm2": a,
                      "MRd_kgfm": v["MRd_kgfm"], "utilizacao": v["utilizacao"]}
                     for c, a, v in zip(casos, as_casos, verif)],
        "envoltoria_n1": envoltoria_pontos(env_adotada, n_barras * escolha["area_barra_cm2"]),
    }
    PASSOS = ["Casos N×M (compressão e tração) com 2ª ordem quando aplicável", "As por caso pela envoltória (NBR 6118), governa o maior", "As,req = máx(As, As,mín); bitola e quantidade pelo critério da planilha", "Verificação MRd na pior solicitação; transpasse"]

    # não atende com espaçamento fora da faixa (classificação REVER) ou Md/MRd > 1
    atende = "NÃO ATENDE" if campos["faixa_espacamento_n1"] == "REVER" or campos["utilizacao_n1"] > 1 else "ATENDE"
    return {"fs": None, "atende": atende, "hipotese": campos["hipotese_tracao_n1"],
            "hipoteses": [{"nome": campos["hipotese_tracao_n1"], "fs": None, "atende": atende}],
            "detalhe": campos,
            "passos": PASSOS,
            "campos": campos}

registrar({"id": "tub.armadura_fuste.envoltoria", "esforco": "armadura_fuste", "tipos": ["tubulao_sem_base", "tubulao_com_base"], "nome": "Envoltória (NBR 6118)",
           "fonte": "NBR 6118 — compatibilidade de deformações (17.2); planilha de referência do tubulão", "situacao": "validado (planilha)",
           "padrao": True, "relatorio": True, "ordem": 10, "precisa": ["bitola_estribo_mm"]}, calc_tub_armadura_fuste_envoltoria)
