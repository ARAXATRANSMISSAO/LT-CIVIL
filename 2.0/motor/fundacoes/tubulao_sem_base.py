# =====================================================================
# TUBULÃO SEM BASE — motor de cálculo
# Gerado a partir de T_SEM_BASE.ipynb (células de preparação e cálculo).
# A interface chama rodar(entrada_json). Para atualizar, substitua as
# funções abaixo pelas novas versões do notebook, mantendo rodar().
# =====================================================================


from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING, ROUND_FLOOR
import math
import numpy as np
from .comum import *  # noqa: F401,F403
from .comum import _quantidade  # noqa: F401
from .tubulao_comum import *  # noqa: F401,F403
from .tubulao_comum import (extras_tombamento, _casos_n1, _raio_barras_cm, _verificar_barras, _alternativas_n1,  # noqa: F401
                            _componentes_mxmy, _mxmy_tubulao, _afl, _padronizar_transpasse, _arredondar_transpasse,
                            ContextoTubulao, preparar_tubulao, afloramentos_do_solo, dimensionar_n1_ctx,
                            resultado_tubulao, verificar_tubulao, verificar_tubulao_json, rodar_tubulao)














@dataclass(frozen=True)
class Geometria:
    diametro_m: float
    comprimento_enterrado_m: float
    afloramento_min_m: float
    afloramento_max_m: float

    @property
    def altura_min_m(self) -> float:
        return self.comprimento_enterrado_m + self.afloramento_min_m

    @property
    def altura_max_m(self) -> float:
        return self.comprimento_enterrado_m + self.afloramento_max_m

    @property
    def area_m2(self) -> float:
        return math.pi * self.diametro_m ** 2 / 4












def pesos_tubulao(geometria: Geometria, materiais: Materiais) -> dict:
    v_esc = geometria.area_m2 * geometria.comprimento_enterrado_m
    v_min = geometria.area_m2 * geometria.altura_min_m
    v_max = geometria.area_m2 * geometria.altura_max_m
    return {
        "volume_escavacao_m3": v_esc,
        "volume_concreto_min_m3": v_min,
        "volume_concreto_max_m3": v_max,
        "peso_proprio_min_kgf": materiais.peso_especifico_concreto_kgf_m3 * v_min,
        "peso_proprio_max_kgf": materiais.peso_especifico_concreto_kgf_m3 * v_max,
    }


def verificar_compressao(solo, geometria, materiais, fatores, cargas_compressao):
    pesos = pesos_tubulao(geometria, materiais)
    vertical_max = max(c.vertical_kgf for c in cargas_compressao)
    atrito_lateral = solo.aderencia_kgf_cm2 * 100 ** 2 * math.pi * geometria.diametro_m * geometria.comprimento_enterrado_m
    sigma_sol = arred_excel(
        ((materiais.coef_geotecnico * vertical_max + pesos["peso_proprio_max_kgf"]) - atrito_lateral)
        / geometria.area_m2 / 100 ** 2,
        2,
    )
    sigma_adm = arred_excel(
        (
            solo.coesao_kgf_m2 * fatores["Nc"] * fatores["Sc"]
            + solo.gamma_kgf_m3 * geometria.comprimento_enterrado_m * fatores["Nq"] * fatores["Sq"]
            + 0.5 * solo.gamma_kgf_m3 * geometria.diametro_m * fatores["Ngamma"] * fatores["Sgamma"]
        ) / 3 / 100 ** 2,
        2,
    )
    return {"sigma_solicitante_kgf_cm2": sigma_sol, "sigma_admissivel_kgf_cm2": sigma_adm, "compressao": "ATENDE" if sigma_adm >= sigma_sol else "REVER"}




def verificar_arrancamento_grenoble(solo, geometria, materiais, cargas_tracao, q0_kgf_m2=0.0):
    phi = solo.phi_graus
    d_sobre_r = arred_excel(geometria.comprimento_enterrado_m / (geometria.diametro_m / 2), 3)
    alfa = -phi / 8
    m = arred_excel(-180 / 4 + phi / 2 + alfa, 4)
    seno_aux = math.sin(math.radians(phi)) * math.sin(math.radians(m))
    cos_arcsin = math.cos(math.asin(seno_aux))
    f_sobre_h = arred_excel(
        math.tan(math.radians(45 + phi / 2))
        * ((cos_arcsin - math.sin(math.radians(phi)) * math.cos(math.radians(m)))
           / (cos_arcsin + math.sin(math.radians(phi)) * math.cos(math.radians(m)))),
        4,
    )
    mc = arred_excel(
        (-math.tan(math.radians(alfa)) / math.tan(math.radians(phi))
         + f_sobre_h * math.cos(math.radians(phi)) * (1 + math.tan(math.radians(alfa)) / math.tan(math.radians(phi))))
        * (1 - math.tan(math.radians(alfa)) / 2 * d_sobre_r),
        4,
    )
    mq = arred_excel(mc * math.tan(math.radians(phi)) + (1 - math.tan(math.radians(alfa)) / 2 * d_sobre_r) * math.tan(math.radians(alfa)), 4)
    m_phi_gamma = arred_excel(
        math.sin(math.radians(phi)) * math.cos(math.radians(phi + 2 * alfa))
        / (2 * math.cos(math.radians(alfa)) ** 2)
        * (1 - math.tan(math.radians(alfa)) / 3 * d_sobre_r),
        4,
    )
    td = arred_excel(materiais.coef_geotecnico * max(c.vertical_kgf for c in cargas_tracao), 1)
    peso_especifico_efetivo = materiais.peso_especifico_concreto_kgf_m3 - (1000 if solo.submerso else 0)
    pp_min = peso_especifico_efetivo * geometria.area_m2 * geometria.altura_min_m
    qrt = arred_excel(
        math.pi * geometria.diametro_m * geometria.comprimento_enterrado_m
        * (solo.coesao_kgf_m2 * mc + solo.gamma_kgf_m3 * geometria.comprimento_enterrado_m * m_phi_gamma + q0_kgf_m2 * mq)
        + pp_min,
        2,
    )
    fs = arred_excel(qrt / td, 2)
    return {"tracao_solicitante_kgf": td, "resistencia_arrancamento_kgf": qrt, "fs_arrancamento": fs, "arrancamento": "ATENDE" if qrt >= td else "REVER"}








def dimensionar_n1_abaco(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, armaduras, bitola_estribo_mm, excentricidade_vertical_mm, excentricidade_horizontal_mm):
    casos_c = []
    for carga in cargas_compressao:
        nd = arred_excel(carga.vertical_kgf * materiais.coef_estrutural, 0)
        md = momento_no_fuste(carga, solo, geometria, materiais, fatores["Kp"], excentricidade_vertical_mm, excentricidade_horizontal_mm)
        casos_c.append((carga.hipotese, nd, md))
    caso_c = max(casos_c, key=lambda x: x[2])
    print(f"Solo {solo.nome} | Hipótese {caso_c[0]} | Momento crítico de compressão = {caso_c[2]} kgf.m")
    casos_t = []
    for carga in cargas_tracao:
        nd = arred_excel(carga.vertical_kgf * materiais.coef_estrutural, 0)
        md = momento_no_fuste(carga, solo, geometria, materiais, fatores["Kp"], excentricidade_vertical_mm, excentricidade_horizontal_mm)
        e = arred_excel(md / nd, 3)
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
    transpasse = math.ceil(round(transpasse_calculado / 5, 10)) * 5

    return {
        "hipotese_compressao_n1": caso_c[0], "Nd_compressao_kgf": caso_c[1], "Md_compressao_kgfm": caso_c[2],
        "hipotese_tracao_n1": hipotese, "Nd_tracao_kgf": nd, "Md_tracao_kgfm": md,
        "nu": nu, "mu": mu, "omega": omega, "rho_percentual": rho_percentual,
        "As_calculada_cm2": as_calculada, "As_minima_cm2": as_minima, "As_requerida_cm2": as_requerida,
        "As_adotada_cm2": as_adotada, "bitola_longitudinal_mm": bitola_longitudinal_mm,
        "quantidade_minima_por_area": escolha["n_por_area"], "quantidade_barras": n_barras,
        "espacamento_longitudinal_cm": espacamento, "faixa_espacamento_n1": escolha["faixa"],
        "transpasse_cm": transpasse,
    }



# =====================================================================
# ENVOLTÓRIA RESISTENTE N × M (ELU) — substitui a leitura do ábaco
# Seção de concreto + barras discretas, por compatibilidade de
# deformações (ABNT NBR 6118:2023, itens 8.2.10.1, 8.3.6 e 17.2.2):
#   - concreto: diagrama parábola-retângulo, sem resistência à tração;
#   - aço: elastoplástico perfeito (Es = 210 GPa), εsu = 10 ‰;
#   - estados-limite últimos pelos polos A (ε aço = 10 ‰), B (εcu) e C (εc2).
# Convenção: compressão positiva; tensões em kgf/cm², forças em kgf,
# comprimentos em cm e momentos em kgf·cm dentro deste bloco.
# =====================================================================

















# ---------------------------------------------------------------------
# Flexão oblíqua: contorno resistente Mx × My para um Nd fixo.
# A linha neutra gira em torno da seção; para cada inclinação acha-se, no
# contorno último, o estado com N = Nd e calculam-se Mx = Σσ·y·A e
# My = Σσ·x·A (kgf·m). Seção discretizada em fibras (x, y, área).
# ---------------------------------------------------------------------





































def calcular_quantidade_estribos(comprimento_unitario_m, espacamento_cm, tipo_fundacao):
    tipo = tipo_fundacao.upper()
    parcela_fixa = 14
    desconto_extremidades_cm = 120
    comprimento_unitario_cm = arred_excel(comprimento_unitario_m * 100, 6)
    quantidade_calculada = parcela_fixa + (
        comprimento_unitario_cm - desconto_extremidades_cm
    ) / espacamento_cm
    return int(arred_cima_excel(quantidade_calculada, 0))





# =====================================================================
# INTERFACE COM O SOFTWARE — recebe as entradas em JSON e devolve JSON
# =====================================================================
import json
import sys
from functools import partial



def _quantitativos(ctx, geometria, r, afloramentos_cm):
    area = geometria.area_m2
    mat = ctx.materiais
    n1_q = int(r["quantidade_barras"]); n1_b = float(r["bitola_longitudinal_mm"])
    n2_b = float(r["bitola_estribo_adotada_mm"]); n2_s = float(r["espacamento_estribo_adotado_cm"])
    n2_c = comprimento_estribo_cm(geometria, mat, ctx.armaduras, n2_b)
    a1 = math.pi * (n1_b / 2000) ** 2
    a2 = math.pi * (n2_b / 2000) ** 2
    linhas = []
    for g in afloramentos_cm:
        h = geometria.comprimento_enterrado_m + g / 100
        n1_u = h - 2 * mat.cobrimento_cm / 100
        n1_t = n1_u * n1_q
        n1_p = n1_t * a1 * mat.peso_especifico_aco_kgf_m3
        n2_q = calcular_quantidade_estribos(n1_u, n2_s, ctx.tipo_fundacao)
        n2_t = n2_q / 100 * n2_c
        n2_p = n2_t * a2 * mat.peso_especifico_aco_kgf_m3
        linhas.append({"G_cm": g, "H_m": h, "concreto_m3": area * h, "escavacao_m3": area * geometria.comprimento_enterrado_m,
                       "n1_comp_unit_m": n1_u, "n1_comp_total_m": n1_t, "n1_peso_kgf": n1_p,
                       "n2_quantidade": n2_q, "n2_comp_total_m": n2_t, "n2_peso_kgf": n2_p, "peso_total_kgf": n1_p + n2_p})
    return {"n1": f"N1 — {n1_q} Ø {n1_b:g} mm",
            "n2": f"N2 — Ø {n2_b:g} mm c/{n2_s:g} cm — comp. {n2_c:g} cm",
            "linhas": linhas}


def preparar(entrada: dict) -> ContextoTubulao:
    return preparar_tubulao(entrada, "T")


def verificar_solo(ctx: ContextoTubulao, solo: str, geometria: dict, etapa: str = "completa") -> dict:
    s = ctx.solos[solo]
    g = Geometria(**geometria)
    mat = ctx.materiais
    fatores = fatores_solo(s)
    linha = {"solo": s.nome, "D_m": g.diametro_m, "L_enterrado_m": g.comprimento_enterrado_m}
    linha.update(verificar_compressao(s, g, mat, fatores, ctx.cargas_compressao))
    linha.update(verificar_tombamento(s, g, mat, fatores, ctx.cargas_compressao + ctx.cargas_tracao))
    if ctx.cargas_tracao:
        linha.update(verificar_arrancamento_grenoble(s, g, mat, ctx.cargas_tracao))
    quant = None
    if etapa == "completa":
        r2 = dimensionar_n2(g, mat, ctx.cargas_compressao + ctx.cargas_tracao, ctx.armaduras)
        r1 = dimensionar_n1_ctx(ctx, s, g, fatores, r2["bitola_estribo_adotada_mm"], dimensionar_n1_abaco)
        linha.update(r1)
        linha.update(r2)
        linha["fatores"] = fatores
        quant = _quantitativos(ctx, g, linha, afloramentos_do_solo(ctx, solo, g))
    return resultado_tubulao(ctx, linha, etapa, g.area_m2 * g.altura_max_m, g.comprimento_enterrado_m, quant,
                             solo=solo, tipo_motor="tubulao_sem_base",
                             extras=extras_tombamento(s, g, mat, fatores, ctx.cargas_compressao + ctx.cargas_tracao, linha, etapa))


# Modo "verificar geometria" (saída igual à da versão 1) e compatibilidade com rodar(entrada_json) da versão 1.
verificar = partial(verificar_tubulao_json, sys.modules[__name__])
rodar = partial(rodar_tubulao, sys.modules[__name__])
