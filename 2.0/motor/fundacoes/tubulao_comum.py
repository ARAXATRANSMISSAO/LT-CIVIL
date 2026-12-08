"""Código comum aos dois motores de tubulão (idêntico nos motores da versão 1)."""
from dataclasses import dataclass, field
import math

import numpy as np

from . import autores
from .erros import NaoAtende

from .comum import (ES_KGF_CM2, EPS_SU, arred_excel, arred_cima_excel, arred_baixo_excel, parametros_concreto,
                    secao_circular, barras_circulares, caminho_ultimo, Envoltoria, envoltoria_pontos,
                    fibras_circulo, barras_circulares_xy, contorno_mxmy, alfa_c)


@dataclass(frozen=True)
class Materiais:
    fck_mpa: float
    fyk_mpa: float
    gamma_aco: float
    gamma_concreto: float
    peso_especifico_concreto_kgf_m3: float
    peso_especifico_aco_kgf_m3: float
    cobrimento_cm: float
    coef_geotecnico: float
    coef_estrutural: float

    @property
    def fyd_mpa(self) -> float:
        return arred_excel(self.fyk_mpa / self.gamma_aco, 2)

    @property
    def fcd_mpa(self) -> float:
        return arred_excel(self.fck_mpa / self.gamma_concreto, 3)

    @property
    def fctk_inf_mpa(self) -> float:
        return arred_excel(0.7 * 0.3 * self.fck_mpa ** (2 / 3), 3)

    @property
    def alfa_v2(self) -> float:
        return 1 - self.fck_mpa / 250

    @property
    def fbd_mpa(self) -> float:
        eta1, eta2, eta3 = 2.25, 1.0, 1.0
        fctm = 0.3 * self.fck_mpa ** (2 / 3) if self.fck_mpa <= 50 else 2.12 * math.log(1 + 0.11 * self.fck_mpa)
        return arred_excel(0.7 * fctm / self.gamma_concreto * eta1 * eta2 * eta3, 3)


@dataclass(frozen=True)
class Solo:
    nome: str
    gamma_kgf_m3: float
    phi_graus: float
    coesao_kgf_m2: float
    aderencia_kgf_cm2: float
    submerso: bool = False
    classe_solo: str = ""                      # tombamento (Winkler): areia_fofa, argila_rija… (vazio: pela coesão)
    coef_reacao_mn_m3: float | None = None     # nh ou kh digitado (MN/m³); vazio: tabela do livro


@dataclass(frozen=True)
class Carga:
    hipotese: str
    vertical_kgf: float
    transversal_kgf: float
    longitudinal_kgf: float
    tipo_carga: str = "vento"  # vento | construcao (usado na compressão da sapata; informativo no tubulão)
    descricao: str = ""  # texto da hipótese (memória da torre); não entra no cálculo

    @property
    def horizontal_kgf(self) -> float:
        return arred_cima_excel(math.hypot(self.transversal_kgf, self.longitudinal_kgf), 1)


@dataclass(frozen=True)
class Armaduras:
    bitolas_longitudinais_disponiveis_mm: list
    bitolas_estribos_disponiveis_mm: list
    espacamento_longitudinal_min_cm: float = 7.0
    espacamento_longitudinal_ideal_min_cm: float = 10.0
    espacamento_longitudinal_ideal_max_cm: float = 12.0
    espacamento_longitudinal_max_cm: float = 15.0
    taxa_minima_longitudinal: float = 0.004
    espacamentos_estribo_permitidos_cm: tuple = (10.0, 15.0)
    alfa_gancho: float = 1.0


ABACO_52 = {"u":[0,0.01,0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15,0.16,0.17,0.18,0.19,0.2,0.21,0.22,0.23,0.24,0.25],"m":[0,0.01,0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15],"omega":[[0,0.04,0.07,0.1,0.12,0.17,0.2,0.25,0.29,0.34,0.39,0.42,0.48,0.51,0.56,0.61],[0.01,0.05,0.08,0.11,0.14,0.18,0.21,0.26,0.3,0.35,0.4,0.43,0.49,0.52,0.57,0.620000000000002],[0.02,0.06,0.09,0.12,0.15,0.19,0.23,0.27,0.31,0.36,0.41,0.44,0.5,0.53,0.58,0.630000000000002],[0.04,0.07,0.1,0.13,0.16,0.2,0.24,0.28,0.33,0.37,0.42,0.45,0.51,0.54,0.59,0.640000000000002],[0.06,0.08,0.11,0.14,0.17,0.22,0.25,0.29,0.34,0.38,0.43,0.46,0.52,0.55,0.6,0.650000000000002],[0.07,0.09,0.12,0.15,0.19,0.23,0.26,0.3,0.35,0.39,0.44,0.47,0.53,0.56,0.61,0.660000000000002],[0.08,0.1,0.13,0.16,0.2,0.24,0.27,0.31,0.36,0.4,0.45,0.48,0.54,0.57,0.62,0.670000000000001],[0.09,0.11,0.14,0.17,0.21,0.25,0.28,0.32,0.37,0.41,0.46,0.49,0.55,0.58,0.63,0.680000000000001],[0.1,0.12,0.16,0.18,0.23,0.26,0.29,0.33,0.38,0.42,0.47,0.5,0.56,0.59,0.64,0.690000000000001],[0.11,0.13,0.18,0.2,0.24,0.27,0.3,0.35,0.39,0.43,0.48,0.51,0.57,0.6,0.65,0.700000000000001],[0.12,0.15,0.19,0.21,0.25,0.28,0.31,0.36,0.4,0.44,0.49,0.52,0.58,0.61,0.66,0.710000000000001],[0.13,0.16,0.2,0.22,0.26,0.29,0.32,0.37,0.41,0.45,0.5,0.53,0.59,0.62,0.67,0.720000000000001],[0.14,0.17,0.21,0.23,0.27,0.31,0.33,0.38,0.42,0.46,0.51,0.54,0.6,0.63,0.68,0.730000000000001],[0.15,0.18,0.22,0.24,0.28,0.32,0.35,0.39,0.43,0.47,0.52,0.55,0.61,0.64,0.69,0.740000000000001],[0.17,0.19,0.23,0.26,0.29,0.33,0.36,0.4,0.44,0.48,0.53,0.56,0.62,0.65,0.7,0.750000000000001],[0.18,0.21,0.24,0.27,0.3,0.34,0.38,0.41,0.45,0.5,0.54,0.57,0.63,0.66,0.71,0.760000000000001],[0.2,0.22,0.25,0.28,0.31,0.35,0.39,0.42,0.46,0.51,0.55,0.58,0.64,0.67,0.72,0.77],[0.21,0.23,0.27,0.29,0.33,0.36,0.4,0.43,0.47,0.52,0.56,0.59,0.65,0.68,0.73,0.78],[0.23,0.25,0.28,0.31,0.35,0.38,0.42,0.44,0.48,0.53,0.57,0.6,0.66,0.69,0.74,0.79],[0.24,0.27,0.29,0.32,0.36,0.39,0.43,0.45,0.49,0.54,0.58,0.61,0.67,0.7,0.75,0.8],[0.26,0.28,0.3,0.33,0.37,0.4,0.44,0.47,0.5,0.55,0.59,0.62,0.68,0.71,0.77,0.81],[0.27,0.29,0.31,0.34,0.38,0.41,0.45,0.48,0.51,0.56,0.6,0.64,0.69,0.72,0.78,0.82],[0.28,0.3,0.32,0.35,0.39,0.42,0.46,0.49,0.52,0.57,0.61,0.65,0.7,0.73,0.79,0.83],[0.29,0.31,0.33,0.36,0.4,0.43,0.47,0.5,0.53,0.58,0.63,0.66,0.71,0.74,0.8,0.84],[0.3,0.32,0.34,0.37,0.41,0.44,0.48,0.51,0.55,0.59,0.64,0.67,0.72,0.76,0.81,0.85],[0.31,0.33,0.35,0.39,0.42,0.45,0.49,0.52,0.56,0.6,0.65,0.68,0.73,0.77,0.82,0.86]]}


ABACO_54 = {"u":[0,0.01,0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15,0.16,0.17,0.18,0.19,0.2,0.21,0.22,0.23,0.24,0.25],"m":[0,0.01,0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15],"omega":[[0,0.04,0.05,0.09,0.12,0.16,0.19,0.23,0.26,0.3,0.34,0.38,0.41,0.45,0.5,0.54],[0.01,0.05,0.06,0.1,0.13,0.17,0.2,0.24,0.27,0.31,0.35,0.39,0.42,0.46,0.51,0.55],[0.02,0.06,0.08,0.11,0.14,0.18,0.21,0.25,0.28,0.32,0.36,0.4,0.43,0.47,0.52,0.56],[0.04,0.07,0.09,0.13,0.16,0.19,0.22,0.26,0.29,0.33,0.37,0.41,0.44,0.48,0.53,0.57],[0.05,0.08,0.11,0.14,0.17,0.2,0.23,0.27,0.3,0.34,0.38,0.42,0.45,0.49,0.54,0.58],[0.06,0.09,0.12,0.15,0.18,0.21,0.24,0.28,0.31,0.35,0.39,0.43,0.46,0.5,0.55,0.59],[0.07,0.1,0.13,0.16,0.19,0.22,0.25,0.29,0.32,0.36,0.4,0.44,0.47,0.51,0.56,0.6],[0.08,0.11,0.14,0.17,0.2,0.23,0.26,0.3,0.33,0.37,0.41,0.45,0.48,0.52,0.57,0.61],[0.09,0.13,0.15,0.18,0.21,0.24,0.27,0.31,0.34,0.38,0.42,0.46,0.49,0.53,0.58,0.62],[0.11,0.15,0.16,0.19,0.22,0.25,0.28,0.32,0.35,0.39,0.43,0.47,0.5,0.54,0.59,0.63],[0.12,0.16,0.17,0.2,0.23,0.26,0.29,0.33,0.36,0.4,0.44,0.48,0.51,0.55,0.6,0.64],[0.14,0.17,0.18,0.21,0.24,0.27,0.3,0.34,0.37,0.41,0.45,0.49,0.52,0.56,0.61,0.65],[0.15,0.18,0.19,0.22,0.25,0.28,0.31,0.35,0.38,0.42,0.46,0.5,0.53,0.57,0.62,0.66],[0.17,0.19,0.2,0.23,0.26,0.3,0.32,0.36,0.39,0.43,0.47,0.51,0.54,0.58,0.63,0.67],[0.19,0.2,0.22,0.24,0.28,0.31,0.33,0.37,0.4,0.44,0.48,0.52,0.55,0.59,0.64,0.68],[0.2,0.21,0.24,0.26,0.29,0.32,0.35,0.38,0.41,0.45,0.49,0.53,0.56,0.6,0.65,0.69],[0.21,0.22,0.25,0.27,0.3,0.33,0.355,0.39,0.42,0.46,0.5,0.54,0.57,0.61,0.66,0.695],[0.22,0.23,0.26,0.28,0.31,0.34,0.36,0.4,0.43,0.47,0.51,0.55,0.58,0.62,0.67,0.7],[0.23,0.25,0.27,0.29,0.32,0.35,0.365,0.41,0.44,0.48,0.52,0.56,0.59,0.63,0.68,0.71],[0.24,0.28,0.29,0.3,0.33,0.36,0.38,0.42,0.45,0.49,0.53,0.57,0.6,0.64,0.69,0.72],[0.25,0.29,0.3,0.31,0.34,0.37,0.39,0.43,0.46,0.5,0.54,0.58,0.61,0.65,0.7,0.73],[0.27,0.3,0.32,0.33,0.35,0.38,0.4,0.44,0.47,0.51,0.55,0.59,0.62,0.66,0.71,0.74],[0.28,0.31,0.33,0.34,0.36,0.39,0.41,0.45,0.48,0.52,0.56,0.6,0.63,0.67,0.715,0.75],[0.29,0.32,0.34,0.36,0.38,0.4,0.42,0.46,0.49,0.53,0.57,0.605,0.64,0.68,0.72,0.76],[0.31,0.33,0.35,0.37,0.39,0.41,0.44,0.47,0.5,0.54,0.58,0.61,0.65,0.685,0.73,0.765],[0.32,0.34,0.36,0.39,0.41,0.43,0.46,0.48,0.52,0.55,0.59,0.62,0.66,0.69,0.74,0.77]]}


def interpolar_abaco(nu: float, mu: float, tabela: dict) -> float:
    # Interpolação bilinear usada nas planilhas dos ábacos 5.2 e 5.4.
    us = np.asarray(tabela["u"], dtype=float)
    ms = np.asarray(tabela["m"], dtype=float)
    z = np.asarray(tabela["omega"], dtype=float)
    if not (us.min() <= nu <= us.max() and ms.min() <= mu <= ms.max()):
        raise NaoAtende("fora_abaco", f"Ponto fora do ábaco: ν={nu:.5f}, μ={mu:.5f}", {"nu": nu, "mu": mu})

    iu = np.searchsorted(us, nu, side="right")
    im = np.searchsorted(ms, mu, side="right")
    u0i, u1i = max(0, iu - 1), min(len(us) - 1, iu)
    m0i, m1i = max(0, im - 1), min(len(ms) - 1, im)
    u0, u1, m0, m1 = us[u0i], us[u1i], ms[m0i], ms[m1i]

    if u0 == u1 and m0 == m1:
        return float(z[u0i, m0i])
    if u0 == u1:
        return float(np.interp(mu, [m0, m1], [z[u0i, m0i], z[u0i, m1i]]))
    if m0 == m1:
        return float(np.interp(nu, [u0, u1], [z[u0i, m0i], z[u1i, m0i]]))

    z_u0 = z[u0i, m0i] + (z[u0i, m1i] - z[u0i, m0i]) * (mu - m0) / (m1 - m0)
    z_u1 = z[u1i, m0i] + (z[u1i, m1i] - z[u1i, m0i]) * (mu - m0) / (m1 - m0)
    return float(z_u0 + (z_u1 - z_u0) * (nu - u0) / (u1 - u0))


def fatores_solo(solo: Solo) -> dict:
    # 2.0: tan φ com 6 casas para todos os solos (v1/planilha: 6 no 1º solo e 4 nos demais)
    tan_phi = arred_excel(math.tan(math.radians(solo.phi_graus)), 6)
    nq = arred_excel(math.exp(math.pi * tan_phi) * math.tan(math.radians(45 + solo.phi_graus / 2)) ** 2, 6)
    nc = arred_excel((nq - 1) / tan_phi, 6)
    ngamma = arred_excel(2 * (nq + 1) * tan_phi, 6)
    sq = arred_excel(1 + tan_phi, 6)
    sc = arred_excel(1 + nq / nc, 6)
    sgamma = 0.6
    kp = arred_excel(math.tan(math.radians(45 + solo.phi_graus / 2)) ** 2, 3)
    return {"tan_phi": tan_phi, "Nq": nq, "Nc": nc, "Ngamma": ngamma, "Sq": sq, "Sc": sc, "Sgamma": sgamma, "Kp": kp}


def verificar_tombamento(solo, geometria, materiais, fatores, todas_cargas):
    h_max = max(c.horizontal_kgf for c in todas_cargas)
    md = arred_excel(materiais.coef_geotecnico * h_max * geometria.altura_max_m, 1)
    mr = arred_excel(0.5 * geometria.diametro_m * solo.gamma_kgf_m3 * geometria.comprimento_enterrado_m ** 3 * fatores["Kp"], 1)
    fs = arred_excel(mr / md, 2)
    return {"momento_solicitante_kgfm": md, "momento_resistente_kgfm": mr, "fs_tombamento": fs, "tombamento": "ATENDE" if mr > md else "REVER"}


def momento_no_fuste(carga, solo, geometria, materiais, kp, excentricidade_vertical_mm, excentricidade_horizontal_mm):
    h = carga.horizontal_kgf
    braco = geometria.afloramento_max_m + excentricidade_horizontal_mm / 1000 + 0.545 * math.sqrt(h / (solo.gamma_kgf_m3 * geometria.diametro_m * kp))
    return arred_excel(materiais.coef_estrutural * h * braco - materiais.coef_estrutural * carga.vertical_kgf * excentricidade_vertical_mm / 1000, 0)


def selecionar_bitola_longitudinal(as_requerida_cm2, geometria, materiais, armaduras, bitola_estribo_mm):
    alternativas = []

    for bitola_mm in sorted(armaduras.bitolas_longitudinais_disponiveis_mm):
        phi_cm = bitola_mm / 10
        area_barra_cm2 = math.pi * phi_cm ** 2 / 4
        perimetro_util_cm = math.pi * (
            geometria.diametro_m * 100
            - 2 * materiais.cobrimento_cm
            - phi_cm
            - 2 * bitola_estribo_mm / 10
        )

        n_por_area = int(arred_cima_excel(as_requerida_cm2 / area_barra_cm2, 0))
        # Acrescenta barras, quando necessário, para tentar atingir até 12 cm.
        n_para_faixa_ideal = math.ceil(
            perimetro_util_cm / armaduras.espacamento_longitudinal_ideal_max_cm
        )
        # NBR 6118, 18.4.2.2: no mínimo 6 barras em seção circular.
        n_barras = max(n_por_area, n_para_faixa_ideal, 6)
        espacamento_cm = arred_excel(perimetro_util_cm / n_barras, 1)
        as_adotada_cm2 = arred_excel(area_barra_cm2 * n_barras, 2)

        if armaduras.espacamento_longitudinal_ideal_min_cm <= espacamento_cm <= armaduras.espacamento_longitudinal_ideal_max_cm:
            faixa = "IDEAL"
            prioridade = 0
            distancia_ideal = abs(espacamento_cm - 11.0)
        elif armaduras.espacamento_longitudinal_min_cm <= espacamento_cm <= armaduras.espacamento_longitudinal_max_cm:
            faixa = "ACEITÁVEL"
            prioridade = 1
            distancia_ideal = min(
                abs(espacamento_cm - armaduras.espacamento_longitudinal_ideal_min_cm),
                abs(espacamento_cm - armaduras.espacamento_longitudinal_ideal_max_cm),
            )
        else:
            faixa = "REVER"
            prioridade = 2
            distancia_ideal = min(
                abs(espacamento_cm - armaduras.espacamento_longitudinal_min_cm),
                abs(espacamento_cm - armaduras.espacamento_longitudinal_max_cm),
            )

        alternativas.append({
            "bitola_mm": bitola_mm,
            "area_barra_cm2": area_barra_cm2,
            "n_por_area": n_por_area,
            "n_barras": n_barras,
            "as_adotada_cm2": as_adotada_cm2,
            "espacamento_cm": espacamento_cm,
            "faixa": faixa,
            "prioridade": prioridade,
            "distancia_ideal": distancia_ideal,
            "excesso_aco_cm2": as_adotada_cm2 - as_requerida_cm2,
        })

    if not alternativas:
        raise ValueError("Informe ao menos uma bitola longitudinal disponível.")

    escolhida = min(
        alternativas,
        key=lambda item: (
            item["prioridade"],
            item["excesso_aco_cm2"],
            item["distancia_ideal"],
            item["bitola_mm"],
        ),
    )
    return escolhida, alternativas


def _casos_n1(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, excentricidade_vertical_mm, excentricidade_horizontal_mm):
    # Esforços de cálculo de todas as hipóteses: Nd > 0 compressão, Nd < 0 tração.
    # Na compressão aplica M1d,mín (NBR 6118, 11.3.3.4.3) e o efeito local de
    # 2ª ordem pelo pilar-padrão com curvatura aproximada (15.8.3.3.2), com o
    # fuste tratado como balanço engastado na profundidade do momento máximo.
    d_m = geometria.diametro_m
    area_cm2 = math.pi * (d_m * 100) ** 2 / 4
    casos = []
    for tipo, sinal, cargas in (("compressão", 1, cargas_compressao), ("tração", -1, cargas_tracao)):
        for carga in cargas:
            nd = arred_excel(carga.vertical_kgf * materiais.coef_estrutural, 0)
            md = momento_no_fuste(carga, solo, geometria, materiais, fatores["Kp"], excentricidade_vertical_mm, excentricidade_horizontal_mm)
            c = {"tipo": tipo, "hipotese": carga.hipotese, "nd": nd, "Nd": sinal * nd, "md": md, "md1": md,
                 "ht": abs(carga.transversal_kgf), "hl": abs(carga.longitudinal_kgf),
                 "m1d_min": 0.0, "lambda": 0.0, "lambda_lim": 0.0, "m2d": 0.0, "m1d_min_2a": 0.0,
                 # momento no topo do fuste (sem o braço da carga horizontal)
                 "m_topo": materiais.coef_estrutural * (carga.horizontal_kgf * excentricidade_horizontal_mm - carga.vertical_kgf * excentricidade_vertical_mm) / 1000}
            if tipo == "compressão" and nd > 0:
                m1 = max(abs(md), nd * (0.015 + 0.03 * d_m))
                h = carga.horizontal_kgf
                ell = geometria.afloramento_max_m + (0.545 * math.sqrt(h / (solo.gamma_kgf_m3 * d_m * fatores["Kp"])) if h > 0 else 0.0)
                le = 2 * ell
                lam = le / (d_m / 4)
                lam_lim = min(90.0, max(35.0, (25 + 12.5 * (m1 / nd) / d_m) / 0.9))  # αb = 0,90 (balanço)
                if lam > 90:
                    raise NaoAtende("esbeltez_90", f"Hipótese {carga.hipotese}: esbeltez do fuste λ = {lam:.1f} > 90 — método de 2ª ordem não habilitado.", {"hipotese": carga.hipotese, "lambda": lam})
                m2 = 0.0
                md_tot = m1
                nu_nbr = nd / (area_cm2 * materiais.fcd_mpa * 10)
                curvatura = min(0.005 / (d_m * (nu_nbr + 0.5)), 0.005 / d_m)
                m2_curv = nd * le ** 2 / 10 * curvatura
                if lam > lam_lim:
                    m2 = m2_curv
                    md_tot = max(m1, 0.9 * m1 + m2)
                # Envoltória mínima com 2ª ordem (15.3.2): M1d,mín + M2d, com αb = 1,0
                # e λ1 calculado com a excentricidade mínima de 1ª ordem.
                m1d_min = nd * (0.015 + 0.03 * d_m)
                lam_lim_min = min(90.0, max(35.0, 25 + 12.5 * (0.015 + 0.03 * d_m) / d_m))
                c.update(md=md_tot, m1d_min=m1d_min, m1d_min_2a=m1d_min + (m2_curv if lam > lam_lim_min else 0.0),
                         **{"lambda": lam, "lambda_lim": lam_lim, "m2d": m2, "lambda_lim_min": lam_lim_min})
            casos.append(c)
    return casos


def _raio_barras_cm(geometria, materiais, bitola_mm, bitola_estribo_mm):
    return geometria.diametro_m * 100 / 2 - materiais.cobrimento_cm - bitola_estribo_mm / 10 - bitola_mm / 20


def _verificar_barras(env_args, casos, n_barras, raio_cm, area_barra_cm2):
    # MRd (kgf·m) e Md/MRd de todas as hipóteses com as barras reais, na pior
    # posição do arranjo (barra no eixo de flexão ou entre duas barras).
    y_conc, a_conc, sigma_cd, fyd, fck_mpa = env_args
    As = n_barras * area_barra_cm2
    envs = [Envoltoria(y_conc, a_conc, barras_circulares(n_barras, raio_cm, g), sigma_cd, fyd, fck_mpa)
            for g in (0.0, math.pi / n_barras)]
    linhas = []
    for c in casos:
        mrd = min(e.momento_resistente(c["Nd"], As) for e in envs) / 100
        linhas.append({"MRd_kgfm": mrd, "utilizacao": math.inf if mrd <= 0 else abs(c["md"]) / mrd})
    i_pior = max(range(len(casos)), key=lambda i: linhas[i]["utilizacao"])
    env_pior = min(envs, key=lambda e: e.momento_resistente(casos[i_pior]["Nd"], As))
    return linhas, i_pior, env_pior, envs


def _alternativas_n1(env_args, casos, contornos, geometria, materiais, armaduras, bitola_estribo_mm, as_requerida, escolhida):
    # Para a troca de bitola na interface: com cada bitola disponível, o número de
    # barras sai da mesma As requerida (mín. 6) e as barras são verificadas de novo.
    saida = {}
    for b in sorted(armaduras.bitolas_longitudinais_disponiveis_mm):
        ab = math.pi * (b / 10) ** 2 / 4
        n = escolhida["n_barras"] if b == escolhida["bitola_mm"] else max(math.ceil(as_requerida / ab - 1e-9), 6)
        raio = _raio_barras_cm(geometria, materiais, b, bitola_estribo_mm)
        linhas, ip, env, envs = _verificar_barras(env_args, casos, n, raio, ab)
        As = n * ab
        ang = np.linspace(0, 2 * math.pi, 41)
        circ = []
        for c in contornos:
            # seção circular: o contorno Mx × My é um círculo de raio MRd(Nd)
            r = min(e.momento_resistente(c["Nd_kgf"], As) for e in envs) / 100
            circ.append([[float(r * math.cos(t)), float(r * math.sin(t))] for t in ang[:-1]] if r > 0 else None)
        saida[f"{b:g}"] = {
            "n_barras": n, "MRd_n1_kgfm": linhas[ip]["MRd_kgfm"], "utilizacao_n1": linhas[ip]["utilizacao"],
            "hipotese_verificacao_n1": f"{casos[ip]['tipo']} {casos[ip]['hipotese']}",
            "casos": linhas, "envoltoria_n1": envoltoria_pontos(env, As), "contornos": circ,
        }
    return saida


def _componentes_mxmy(md, ht, hl, tipo="compressão", lancamento="eixo"):
    if lancamento == "eixo":
        # compressão em +Mx e tração em −Mx, para os pontos não se sobreporem
        return (abs(md) if tipo == "compressão" else -abs(md)), 0.0
    h = math.hypot(ht, hl)
    return (abs(md), 0.0) if h == 0 else (abs(md) * ht / h, abs(md) * hl / h)


def _mxmy_tubulao(casos, as_casos, geometria, n_barras, raio, area_barra_cm2, sigma_cd, fyd, fck_mpa, lancamento="eixo"):
    # Plano Mx × My: contornos resistentes das barras adotadas no Nd da hipótese
    # crítica de compressão e de tração, elipse de M1d,mín e pontos solicitantes.
    d_m = geometria.diametro_m
    grupos = {}
    for c, a in zip(casos, as_casos):
        if c["tipo"] not in grupos or a > grupos[c["tipo"]][1]:
            grupos[c["tipo"]] = (c, a)
    tipos = list(grupos)
    fib, borda = fibras_circulo(d_m * 100)
    contornos = contorno_mxmy(fib, borda, barras_circulares_xy(n_barras, raio), area_barra_cm2,
                              [grupos[t][0]["Nd"] for t in tipos], sigma_cd, fyd, fck_mpa)
    saida = {"casos": [], "contornos": []}
    for t, pts in zip(tipos, contornos):
        c = grupos[t][0]
        item = {"tipo": t, "hipotese": c["hipotese"], "Nd_kgf": c["Nd"], "pontos": pts, "secoes": []}
        # Seções do fuste: topo, intermediária (média linear) e base = seção crítica
        # (profundidade do momento máximo), esta já com a 2ª ordem quando houver.
        # diagrama linear de 1ª ordem entre topo (−V·e_v + H·e_h) e base: média com sinal
        for nome, m in (("topo", abs(c["m_topo"])), ("intermediária", abs(c["m_topo"] + c["md1"]) / 2), ("base", abs(c["md"]))):
            mx, my = _componentes_mxmy(m, c["ht"], c["hl"], t, lancamento)
            item["secoes"].append({"secao": nome, "M_kgfm": m, "Mx_kgfm": mx, "My_kgfm": my})
        if t == "compressão":
            item["m1d_min_xx"] = item["m1d_min_yy"] = c["m1d_min"]
            item["m1d_min_2a_xx"] = item["m1d_min_2a_yy"] = c["m1d_min_2a"]
        saida["contornos"].append(item)
    for c in casos:
        mx, my = _componentes_mxmy(c["md"], c["ht"], c["hl"], c["tipo"], lancamento)
        saida["casos"].append({"tipo": c["tipo"], "hipotese": c["hipotese"], "Nd_kgf": c["Nd"], "Mx_kgfm": mx, "My_kgfm": my})
    return saida


def dimensionar_n1_envoltoria(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, armaduras, bitola_estribo_mm, excentricidade_vertical_mm, excentricidade_horizontal_mm, lancamento="eixo"):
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
            raise NaoAtende("as_maior_8", f"Hipótese {c['hipotese']} ({c['tipo']}): As > 8% da seção — aumentar o diâmetro.", {"hipotese": c["hipotese"]})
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

    return {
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


def comprimento_estribo_cm(geometria, materiais, armaduras, bitola_estribo_mm):
    # Fórmula da planilha: perímetro útil + comprimento de ancoragem adotado.
    phi_cm = bitola_estribo_mm / 10
    lb = max(phi_cm / 4 * (materiais.fyd_mpa / arred_excel(materiais.fbd_mpa, 2)), phi_cm * 25)
    lb_necessario = armaduras.alfa_gancho * lb
    lb_adotado = math.ceil(lb_necessario / 5) * 5
    return arred_excel(
        math.pi * (geometria.diametro_m * 100 - 2 * materiais.cobrimento_cm) + lb_adotado,
        0,
    )


def _arredondar_transpasse(transpasse_calculado, fator_momento):
    # Adota sempre o próximo múltiplo de 5 cm, sem reduzir o valor calculado.
    return math.ceil(round(transpasse_calculado / 5, 10)) * 5


def dimensionar_n2(geometria, materiais, todas_cargas, armaduras):
    vd = arred_excel(materiais.coef_estrutural * max(c.horizontal_kgf for c in todas_cargas), 1)
    d_cm = geometria.diametro_m * 100
    vrd2 = arred_excel(0.27 * materiais.alfa_v2 * (materiais.fcd_mpa * 10) * d_cm * (d_cm - materiais.cobrimento_cm), 0)
    vc = arred_excel(0.6 * (materiais.fctk_inf_mpa * 10 / materiais.gamma_concreto) * d_cm * (d_cm - materiais.cobrimento_cm), 0)

    def calcular_vsw(bitola_mm, espacamento_cm):
        area_ramo = math.pi * (bitola_mm / 10) ** 2 / 4
        return arred_excel(
            (area_ramo * 2 / espacamento_cm)
            * 0.9 * (d_cm - materiais.cobrimento_cm)
            * (materiais.fyd_mpa * 10),
            0,
        )

    # Otimização: menor massa de estribos por metro, incluindo ancoragem.
    # Compara todas as combinações disponíveis com Vsw > Vd.
    bitolas = sorted(armaduras.bitolas_estribos_disponiveis_mm)
    espacamentos = sorted(armaduras.espacamentos_estribo_permitidos_cm, reverse=True)
    alternativas = []
    for bitola in bitolas:
        phi_cm = bitola / 10
        lb = arred_excel(max(phi_cm / 4 * materiais.fyd_mpa / arred_excel(materiais.fbd_mpa, 2), 25 * phi_cm), 2)
        lb_adotado = math.ceil(arred_excel(armaduras.alfa_gancho * lb, 2) / 5) * 5
        comprimento_cm = arred_excel(math.pi * (d_cm - 2 * materiais.cobrimento_cm) + lb_adotado, 0)
        massa_unitaria = comprimento_cm / 100 * math.pi * (bitola / 2000)**2 * materiais.peso_especifico_aco_kgf_m3
        for esp in espacamentos:
            vsw_alternativa = calcular_vsw(bitola, esp)
            alternativas.append({"bitola_mm": bitola, "espacamento_cm": esp,
                                 "Vsw_kgf": vsw_alternativa,
                                 "consumo_kg_m": massa_unitaria * 100 / esp,
                                 "atende": vsw_alternativa > vd})
    viaveis = [item for item in alternativas if item["atende"]]
    if not viaveis:
        raise NaoAtende("estribo_nao_atende", "Nenhuma combinação Ø6,3/Ø8 com espaçamento 10/15 cm atende Vsw > Vd. Revise as entradas.")
    escolhida = min(viaveis, key=lambda item: (item["consumo_kg_m"], -item["espacamento_cm"], item["bitola_mm"]))
    bitola_adotada = escolhida["bitola_mm"]
    espacamento_adotado = escolhida["espacamento_cm"]
    vsw = escolhida["Vsw_kgf"]
    atende_vd = vsw > vd
    vrd3 = vc + vsw
    fs = arred_excel(min(vrd2 / vd, vrd3 / vd), 2)

    vsw_por_combinacao = {
        (item["bitola_mm"], item["espacamento_cm"]): item["Vsw_kgf"]
        for item in alternativas
    }
    return {
        "alternativas_n2": alternativas,
        "consumo_n2_kg_m": escolhida["consumo_kg_m"],
        "Vd_kgf": vd,
        "Vrd2_kgf": vrd2,
        "Vc_kgf": vc,
        "Vsw_phi6_3_15cm_kgf": vsw_por_combinacao.get((6.3, 15.0)),
        "Vsw_phi6_3_10cm_kgf": vsw_por_combinacao.get((6.3, 10.0)),
        "Vsw_phi8_15cm_kgf": vsw_por_combinacao.get((8.0, 15.0)),
        "Vsw_phi8_10cm_kgf": vsw_por_combinacao.get((8.0, 10.0)),
        "Vsw_15cm_kgf": vsw_por_combinacao.get((bitola_adotada, 15.0)),
        "Vsw_10cm_kgf": vsw_por_combinacao.get((bitola_adotada, 10.0)),
        "bitola_estribo_adotada_mm": bitola_adotada,
        "espacamento_estribo_adotado_cm": espacamento_adotado,
        "Vsw_kgf": vsw,
        "criterio_Vsw_maior_Vd": "ATENDE" if atende_vd else "REVER",
        "Vrd3_kgf": vrd3,
        "fs_cisalhamento": fs,
        "cisalhamento": "ATENDE" if vrd2 >= vd and vrd3 >= vd and atende_vd else "REVER",
    }


def _afl(e, nome):
    a = e["afloramentos_cm"]
    return a.get(nome, []) if isinstance(a, dict) else a


def _padronizar_transpasse(resultados):
    # Padroniza o transpasse de N1: adota o maior valor entre os solos calculados.
    # O valor de cada solo fica em transpasse_calculado_cm.
    validos = [r for r in resultados.values() if "transpasse_cm" in r]
    if not validos:
        return
    maior = max(r["transpasse_cm"] for r in validos)
    solo_maior = next(n for n, r in resultados.items() if r.get("transpasse_cm") == maior)
    for r in validos:
        r["transpasse_calculado_cm"] = r["transpasse_cm"]
        r["transpasse_cm"] = maior
        r["transpasse_definido_pelo_solo"] = solo_maior


def calcular_stub(stub_dados):
    calc = dict(stub_dados)
    for direcao, chave in [("real", "secante_beta_real"), ("transversal", "secante_alfa_transversal"), ("longitudinal", "secante_alfa_longitudinal")]:
        secante = stub_dados[chave]
        if secante < 1:
            raise ValueError(f"{chave} deve ser maior ou igual a 1.")
        angulo = math.acos(1 / secante)
        calc[f"angulo_{direcao}_graus"] = math.degrees(angulo)
        digitada = stub_dados.get({"real": "e_real_mm", "transversal": "e_trans_mm", "longitudinal": "e_long_mm"}[direcao])
        calc[f"projecao_{direcao}_mm"] = float(digitada) if digitada is not None else stub_dados["altura_vertical_mm"] * math.tan(angulo)
    inc = math.trunc(calc["projecao_real_mm"] / stub_dados["altura_vertical_mm"] * 100000) / 1000
    x = inc / 100 * (stub_dados["altura_enterrada_mm"] - stub_dados["nivel_concreto_mm"]) / 2
    calc["inclinacao_real_percentual"] = inc
    calc["x_real_mm"] = x
    calc["total_real_mm"] = x + calc["projecao_real_mm"]
    return calc


# =====================================================================
# Contexto do cálculo (substitui as variáveis globais da versão 1)
# =====================================================================
@dataclass
class ContextoTubulao:
    nome_torre: str
    tipo_fundacao: str
    stub: dict
    excentricidade_vertical_mm: float
    excentricidade_horizontal_mm: float
    materiais: "Materiais"
    nomes: list
    solos: dict
    ordem: dict
    cargas_compressao: list
    cargas_tracao: list
    armaduras: "Armaduras"
    metodo_n1: str
    lancamento: str
    afloramentos_cm: object
    acrescimo_nivelamento_n1_m: float = 0.0
    autores: dict = field(default_factory=dict)


def preparar_tubulao(e, tipo_padrao):
    stub = calcular_stub(e["stub"])
    solos_in = [dict(x) for x in e["solos"]]
    # posição original do solo na tipificação (a precisão de tan φ depende dela, mesmo com solos desmarcados)
    ordem = {d["nome"]: d.pop("ordem", i) for i, d in enumerate(solos_in)}
    return ContextoTubulao(
        nome_torre=e["nome_torre"], tipo_fundacao=e.get("tipo_fundacao", tipo_padrao), stub=stub,
        excentricidade_vertical_mm=stub["x_real_mm"],
        excentricidade_horizontal_mm=float(e.get("excentricidade_horizontal_mm", 0.0)),
        materiais=Materiais(**e["materiais"]), nomes=[d["nome"] for d in solos_in],
        solos={d["nome"]: Solo(**d) for d in solos_in}, ordem=ordem,
        cargas_compressao=[Carga(**c) for c in e["cargas_compressao"]],
        cargas_tracao=[Carga(**c) for c in e["cargas_tracao"]],
        armaduras=Armaduras(**e["armaduras"]), metodo_n1=e.get("metodo_n1", "envoltoria"),
        lancamento=e.get("lancamento_mxmy", "eixo"), afloramentos_cm=e.get("afloramentos_cm", {}),
        acrescimo_nivelamento_n1_m=float(e.get("acrescimo_nivelamento_n1_m", 0.0)),
        autores=dict(e.get("autores") or {}))


def extras_tombamento(s, g, mat, fatores, todas_cargas, linha, etapa):
    """Autores do cap. 15 de Velloso e Lopes para o tombamento: Broms (livro) e, no cálculo completo, Winkler."""
    from . import tombamento
    mu = linha.get("MRd_n1_kgfm") if etapa == "completa" else None
    ex = {"broms_livro": tombamento.broms_livro(s, g, mat, fatores, todas_cargas, Mu=mu)}
    if etapa == "completa":
        ex["winkler"] = tombamento.winkler(s, g, mat, todas_cargas)
    return {"tombamento": ex}


def afloramentos_do_solo(ctx, nome, geometria):
    """Afloramentos (cm) da tabela de quantitativos: os informados na entrada ou, se faltarem, de G mín a G máx a cada 10 cm."""
    a = _afl({"afloramentos_cm": ctx.afloramentos_cm}, nome)
    if a:
        return a
    mn, mx = round(geometria.afloramento_min_m * 100), round(geometria.afloramento_max_m * 100)
    lst = list(range(mn, mx + 1, 10))
    if not lst or lst[-1] != mx:
        lst.append(mx)
    return lst


def dimensionar_n1_ctx(ctx, solo, geometria, fatores, bitola_estribo_mm, abaco):
    args = (solo, geometria, ctx.materiais, fatores, ctx.cargas_compressao, ctx.cargas_tracao, ctx.armaduras,
            bitola_estribo_mm, ctx.excentricidade_vertical_mm, ctx.excentricidade_horizontal_mm)
    if ctx.metodo_n1 == "abaco":
        return abaco(*args)
    return dimensionar_n1_envoltoria(*args, lancamento=ctx.lancamento)


def _hip_max(cargas, chave):
    return max(cargas, key=chave).hipotese if cargas else None


def _fs(a, b):
    return a / b if b else None


def _verif(fs, atende, hipotese=None):
    return {"fs": fs, "hipotese": hipotese, "atende": bool(atende)}


def governa(verificacoes):
    reprovadas = {k: v for k, v in verificacoes.items() if not v["atende"]}
    grupo = reprovadas or {k: v for k, v in verificacoes.items() if v["fs"] is not None}
    if not grupo:
        return {"verificacao": None, "fs": None, "hipotese": None}
    k = min(grupo, key=lambda n: grupo[n]["fs"] if grupo[n]["fs"] is not None else -math.inf)
    return {"verificacao": k, "fs": grupo[k]["fs"], "hipotese": grupo[k]["hipotese"]}


def resultado_tubulao(ctx, linha, etapa, volume_m3, profundidade_m, quantitativos, solo=None, tipo_motor=None, extras=None):
    cc, ct = ctx.cargas_compressao, ctx.cargas_tracao
    v = {"compressao": _verif(_fs(linha["sigma_admissivel_kgf_cm2"], linha["sigma_solicitante_kgf_cm2"]) if linha["sigma_solicitante_kgf_cm2"] > 0 else None,
                              linha["compressao"] == "ATENDE", _hip_max(cc, lambda c: c.vertical_kgf)),
         "tombamento": _verif(linha["fs_tombamento"], linha["tombamento"] == "ATENDE", _hip_max(cc + ct, lambda c: c.horizontal_kgf))}
    if ct:
        v["arrancamento"] = _verif(linha["fs_arrancamento"], linha["arrancamento"] == "ATENDE", _hip_max(ct, lambda c: c.vertical_kgf))
    else:
        v["arrancamento"] = _verif(None, True)
    if etapa == "completa":
        u = linha.get("utilizacao_n1")
        v["n1"] = _verif(_fs(1.0, u) if u else None, True, linha.get("hipotese_verificacao_n1"))
        v["n2"] = _verif(linha.get("fs_cisalhamento"), linha.get("cisalhamento") == "ATENDE")
        v["vsw"] = _verif(_fs(linha.get("Vsw_kgf"), linha.get("Vd_kgf")), linha.get("criterio_Vsw_maior_Vd") == "ATENDE")
    if tipo_motor:
        autores.aplicar(tipo_motor, v, ctx.autores.get(solo), extras=extras)
    return {"atende": all(x["atende"] for x in v.values()), "verificacoes": v, "governa": governa(v),
            "volume_concreto_m3": volume_m3, "profundidade_m": profundidade_m,
            "linha": linha if etapa == "completa" else None,
            "quantitativos": quantitativos if etapa == "completa" else None}


def verificar_tubulao(modulo, entrada):
    """Modo "verificar geometria" (saída igual à da versão 1)."""
    from .erros import nome_do_erro
    ctx = modulo.preparar(entrada)
    resultados, quantitativos, erros = {}, {}, {}
    for nome in ctx.nomes:
        try:
            r = modulo.verificar_solo(ctx, nome, entrada["geometrias"][nome], "completa")
            resultados[nome], quantitativos[nome] = r["linha"], r["quantitativos"]
        except Exception as ex:
            erros[nome] = f"{nome_do_erro(ex)}: {ex}"
    _padronizar_transpasse(resultados)
    return {"solos": list(ctx.nomes), "stub": ctx.stub, "excentricidade_vertical_mm": ctx.excentricidade_vertical_mm,
            "resultados": resultados, "quantitativos": quantitativos, "erros": erros}


def verificar_tubulao_json(modulo, entrada):
    import json
    return json.loads(json.dumps(verificar_tubulao(modulo, entrada), default=float))


def rodar_tubulao(modulo, entrada_json):
    import json
    return json.dumps(verificar_tubulao_json(modulo, json.loads(entrada_json)), default=float)
