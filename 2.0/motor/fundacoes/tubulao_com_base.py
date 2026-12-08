# =====================================================================
# TUBULÃO COM BASE — motor de cálculo
# Gerado a partir de T_COM_BASE.ipynb (células de preparação e cálculo).
# A interface chama rodar(entrada_json). Para atualizar, substitua as
# funções abaixo pelas novas versões do notebook, mantendo rodar().
# =====================================================================


from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING, ROUND_FLOOR
import math
import numpy as np

from .erros import NaoAtende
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
    diametro_base_m: float
    altura_rodape_m: float
    angulo_base_graus: float = 60.0

    def __post_init__(self):
        if not (self.diametro_base_m > self.diametro_m > 0):
            raise NaoAtende("geometria_invalida", "A base deve ser maior que o fuste, ambos positivos.")
        if self.altura_rodape_m <= 0 or not 0 < self.angulo_base_graus < 90:
            raise NaoAtende("geometria_invalida", "Revise rodapé e ângulo da base.")
        if self.altura_alargamento_m < 0 or self.comprimento_fuste_m <= 0:
            raise NaoAtende("geometria_invalida", "Geometria da base incompatível com o comprimento enterrado.")

    @property
    def altura_alargamento_m(self):
        # Inputs!B71:F71, CEILING.MATH(...,0.05).
        valor = math.tan(math.radians(self.angulo_base_graus))*(self.diametro_base_m-self.diametro_m)/2-self.altura_rodape_m
        return math.ceil(round(valor/0.05, 10))*0.05

    @property
    def comprimento_fuste_m(self):
        return self.comprimento_enterrado_m-self.altura_rodape_m-self.altura_alargamento_m

    @property
    def comprimento_equivalente_m(self):
        return self.comprimento_fuste_m+self.altura_alargamento_m/2

    @property
    def area_base_m2(self):
        return math.pi*self.diametro_base_m**2/4

    def volume_concreto_m3(self, afloramento_m):
        # Fuste + tronco de cone + rodapé cilíndrico; Inputs!B78:B80.
        df, db = self.diametro_m, self.diametro_base_m
        return (self.area_m2*(self.comprimento_fuste_m+afloramento_m)
                + math.pi*self.altura_alargamento_m/12*(df**2+df*db+db**2)
                + self.area_base_m2*self.altura_rodape_m)

    @property
    def altura_min_m(self) -> float:
        return self.comprimento_enterrado_m + self.afloramento_min_m

    @property
    def altura_max_m(self) -> float:
        return self.comprimento_enterrado_m + self.afloramento_max_m

    @property
    def area_m2(self) -> float:
        return math.pi * self.diametro_m ** 2 / 4






# Matrizes originais: M5AM-TB.xlsm, Abaco!C5:R30 e C101:R126.





def pesos_tubulao(geometria, materiais):
    vmin = geometria.volume_concreto_m3(geometria.afloramento_min_m)
    vmax = geometria.volume_concreto_m3(geometria.afloramento_max_m)
    return dict(volume_escavacao_m3=geometria.volume_concreto_m3(0),
        volume_concreto_min_m3=vmin, volume_concreto_max_m3=vmax,
        peso_proprio_min_kgf=vmin*materiais.peso_especifico_concreto_kgf_m3,
        peso_proprio_max_kgf=vmax*materiais.peso_especifico_concreto_kgf_m3)

def verificar_compressao(solo, geometria, materiais, fatores, cargas_compressao, criterio="fuste"):
    # Inputs!B106:F107. A área resistente é a área da BASE.
    g = geometria
    trecho_atrito = g.comprimento_enterrado_m-1.5*g.diametro_base_m
    if trecho_atrito < 0:
        raise NaoAtende("metodo_nao_disponivel", "L < 1,5 Db: fórmula de atrito da referência fora do domínio adotado.")
    atrito = solo.aderencia_kgf_cm2*10000*math.pi*g.diametro_m*trecho_atrito
    pp = pesos_tubulao(g,materiais)["peso_proprio_max_kgf"]
    sig = arred_excel((materiais.coef_geotecnico*max(c.vertical_kgf for c in cargas_compressao)+pp-atrito)/g.area_base_m2/10000,2)
    if criterio not in {"total", "fuste"}: raise ValueError("Profundidade deve ser total ou fuste.")
    profundidade = g.comprimento_enterrado_m if criterio == "total" else g.comprimento_fuste_m
    adm = arred_excel((solo.coesao_kgf_m2*fatores['Nc']*fatores['Sc']
        +solo.gamma_kgf_m3*profundidade*fatores['Nq']*fatores['Sq']
        +.5*solo.gamma_kgf_m3*g.diametro_base_m*fatores['Ngamma']*fatores['Sgamma'])/3/10000,2)
    return dict(sigma_solicitante_kgf_cm2=sig,sigma_admissivel_kgf_cm2=adm,
        profundidade_admissivel_m=profundidade, comprimento_atrito_m=trecho_atrito,
        compressao="ATENDE" if adm>=sig else "REVER")




def verificar_arrancamento_grenoble(solo, geometria, materiais, cargas_tracao):
    # Modelo TB: resistência da base (B143), fuste (B152) e peso (B82).
    g=geometria; p=math.radians(solo.phi_graus); t=math.tan(p)
    razao=g.diametro_m/g.diametro_base_m
    z=(g.altura_rodape_m+g.altura_alargamento_m)/2
    raio=(g.diametro_base_m-g.diametro_m)/2
    fator_base=arred_excel(.75 if z>=raio else 1-math.asin(z/raio)/(2*math.pi),4)
    coef_base=arred_excel(12*math.pi/(1+6*t*(math.pi/4-2/math.pi)+2*razao*(1+6/math.pi*t))
                          -1.6*(1-1.9*razao+.9*razao**2),4)
    le=g.comprimento_equivalente_m
    qb=arred_excel((g.area_base_m2-g.area_m2)*fator_base*coef_base*(solo.gamma_kgf_m3*le*t+solo.coesao_kgf_m2),1)
    dr=arred_excel(le/(g.diametro_m/2),3)
    alfa=arred_excel(-solo.phi_graus/8,2)
    m=arred_excel(-45+solo.phi_graus/2+alfa,2)
    a=math.radians(alfa)
    aux=math.cos(math.asin(math.sin(p)*math.sin(math.radians(m))))
    fh=arred_excel(math.tan(math.pi/4+p/2)*(aux-math.sin(p)*math.cos(math.radians(m)))/(aux+math.sin(p)*math.cos(math.radians(m))),4)
    mc=arred_excel((-math.tan(a)/t+fh*math.cos(p)*(1+math.tan(a)/t))*(1-math.tan(a)/2*dr),4)
    mg=arred_excel(math.sin(p)*math.cos(p+2*a)/(2*math.cos(a)**2)*(1-math.tan(a)/3*dr),4)
    # B145:F145 = 0. Não há termo de sobrecarga nesta adaptação.
    qf=arred_excel(math.pi*g.diametro_m*le*(solo.coesao_kgf_m2*mc+solo.gamma_kgf_m3*le*mg),1)
    # TB B154:F154 usa peso integral, inclusive no solo V; não herdar redução da versão T.
    pp=pesos_tubulao(g,materiais)['peso_proprio_min_kgf']
    qr=arred_excel(qb+qf+pp,1)
    td=arred_excel(materiais.coef_geotecnico*max(c.vertical_kgf for c in cargas_tracao),1)
    return dict(tracao_solicitante_kgf=td,resistencia_arrancamento_kgf=qr,
        resistencia_base_kgf=qb,resistencia_fuste_kgf=qf,peso_proprio_min_kgf=pp,
        fs_arrancamento=arred_excel(qr/td,2),arrancamento="ATENDE" if qr>=td else "REVER")








def dimensionar_n1_abaco(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, armaduras, bitola_estribo_mm, excentricidade_vertical_mm, excentricidade_horizontal_mm):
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
    # Equivalente à fórmula do Excel. O arredondamento intermediário evita
    # que 6,00 m seja tratado como 6,000000000000001 m e gere um estribo extra.
    tipo = tipo_fundacao.upper()
    caso_estaca = tipo in {"TE", "TBE"}
    parcela_fixa = 5 if caso_estaca else 14
    desconto_extremidades_cm = 30 if caso_estaca else 120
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
    mat = ctx.materiais
    n1_q = int(r["quantidade_barras"]); n1_b = float(r["bitola_longitudinal_mm"])
    n2_b = float(r["bitola_estribo_adotada_mm"]); n2_s = float(r["espacamento_estribo_adotado_cm"])
    n2_c = comprimento_estribo_cm(geometria, mat, ctx.armaduras, n2_b)
    a1 = math.pi * (n1_b / 2000) ** 2
    a2 = math.pi * (n2_b / 2000) ** 2
    linhas = []
    for g in afloramentos_cm:
        h = geometria.comprimento_enterrado_m + g / 100
        n1_u = h - 2 * mat.cobrimento_cm / 100 + ctx.acrescimo_nivelamento_n1_m
        n1_t = n1_u * n1_q
        n1_p = n1_t * a1 * mat.peso_especifico_aco_kgf_m3
        n2_q = calcular_quantidade_estribos(n1_u, n2_s, ctx.tipo_fundacao)
        n2_t = n2_q / 100 * n2_c
        n2_p = n2_t * a2 * mat.peso_especifico_aco_kgf_m3
        linhas.append({"G_cm": g, "H_m": h, "P_fuste_m": geometria.comprimento_fuste_m + g / 100,
                       "concreto_m3": geometria.volume_concreto_m3(g / 100), "escavacao_m3": geometria.volume_concreto_m3(0),
                       "n1_comp_unit_m": n1_u, "n1_comp_total_m": n1_t, "n1_peso_kgf": n1_p,
                       "n2_quantidade": n2_q, "n2_comp_total_m": n2_t, "n2_peso_kgf": n2_p, "peso_total_kgf": n1_p + n2_p})
    return {"n1": f"N1 — {n1_q} Ø {n1_b:g} mm",
            "n2": f"N2 — Ø {n2_b:g} mm c/{n2_s:g} cm — comp. {n2_c:g} cm",
            "linhas": linhas}


def preparar(entrada: dict) -> ContextoTubulao:
    return preparar_tubulao(entrada, "TB")


def verificar_solo(ctx: ContextoTubulao, solo: str, geometria: dict, etapa: str = "completa") -> dict:
    s = ctx.solos[solo]
    geo = dict(geometria)
    criterio = geo.pop("profundidade_tensao_admissivel", "fuste")
    g = Geometria(**geo)
    mat = ctx.materiais
    fatores = fatores_solo(s)
    linha = {"solo": s.nome, "D_m": g.diametro_m, "Db_m": g.diametro_base_m,
             "La_m": g.altura_alargamento_m, "Lb_m": g.altura_rodape_m,
             "Lf_m": g.comprimento_fuste_m, "L_enterrado_m": g.comprimento_enterrado_m}
    linha.update(verificar_compressao(s, g, mat, fatores, ctx.cargas_compressao, criterio))
    linha.update(verificar_tombamento(s, g, mat, fatores, ctx.cargas_compressao + ctx.cargas_tracao))
    if ctx.cargas_tracao:
        linha.update(verificar_arrancamento_grenoble(s, g, mat, ctx.cargas_tracao))
    quant = None
    if etapa == "completa":
        r2 = dimensionar_n2(g, mat, ctx.cargas_compressao + ctx.cargas_tracao, ctx.armaduras)
        r1 = dimensionar_n1_ctx(ctx, s, g, fatores, r2["bitola_estribo_adotada_mm"], dimensionar_n1_abaco)
        linha.update(r1)
        linha.update(r2)
        linha.update(pesos_tubulao(g, mat))
        linha["fatores"] = fatores
        quant = _quantitativos(ctx, g, linha, afloramentos_do_solo(ctx, solo, g))
    return resultado_tubulao(ctx, linha, etapa, g.volume_concreto_m3(g.afloramento_max_m), g.comprimento_enterrado_m, quant,
                             solo=solo, tipo_motor="tubulao_com_base",
                             extras=extras_tombamento(s, g, mat, fatores, ctx.cargas_compressao + ctx.cargas_tracao, linha, etapa))


# Modo "verificar geometria" (saída igual à da versão 1) e compatibilidade com rodar(entrada_json) da versão 1.
verificar = partial(verificar_tubulao_json, sys.modules[__name__])
rodar = partial(rodar_tubulao, sys.modules[__name__])
