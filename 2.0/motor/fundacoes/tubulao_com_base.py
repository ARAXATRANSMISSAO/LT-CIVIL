# =====================================================================
# TUBULÃO COM BASE — motor de cálculo
# Gerado a partir de T_COM_BASE.ipynb (células de preparação e cálculo).
# A interface chama rodar(entrada_json). Para atualizar, substitua as
# funções abaixo pelas novas versões do notebook, mantendo rodar().
# =====================================================================
PROFUNDIDADE_TENSAO_ADMISSIVEL = {}
ACRESCIMO_NIVELAMENTO_N1_M = 0.0


from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING, ROUND_FLOOR
import math
import numpy as np
from .comum import *  # noqa: F401,F403
from .comum import _quantidade  # noqa: F401
from .tubulao_comum import *  # noqa: F401,F403
from .tubulao_comum import (_casos_n1, _raio_barras_cm, _verificar_barras, _alternativas_n1,  # noqa: F401
                            _componentes_mxmy, _mxmy_tubulao, _afl, _padronizar_transpasse, _arredondar_transpasse)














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
            raise ValueError("A base deve ser maior que o fuste, ambos positivos.")
        if self.altura_rodape_m <= 0 or not 0 < self.angulo_base_graus < 90:
            raise ValueError("Revise rodapé e ângulo da base.")
        if self.altura_alargamento_m < 0 or self.comprimento_fuste_m <= 0:
            raise ValueError("Geometria da base incompatível com o comprimento enterrado.")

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

# Método do N1: "envoltoria" (compatibilidade de deformações) ou "abaco" (planilha).
METODO_N1 = "envoltoria"




def pesos_tubulao(geometria, materiais):
    vmin = geometria.volume_concreto_m3(geometria.afloramento_min_m)
    vmax = geometria.volume_concreto_m3(geometria.afloramento_max_m)
    return dict(volume_escavacao_m3=geometria.volume_concreto_m3(0),
        volume_concreto_min_m3=vmin, volume_concreto_max_m3=vmax,
        peso_proprio_min_kgf=vmin*materiais.peso_especifico_concreto_kgf_m3,
        peso_proprio_max_kgf=vmax*materiais.peso_especifico_concreto_kgf_m3)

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





















# Lançamento dos momentos no plano Mx × My:
#   "eixo"       → momento resultante no eixo Mx (My = 0), como no P-Calc;
#   "componentes" → decomposto pelas cargas transversal (Mx) e longitudinal (My).
# Na seção circular a direção não altera o MRd; só muda a posição do ponto.
LANCAMENTO_MXMY = "eixo"
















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



def _quantitativos(nome_solo, r, afloramentos_cm, tipo):
    geometria = GEOMETRIAS[nome_solo]
    n1_q = int(r["quantidade_barras"]); n1_b = float(r["bitola_longitudinal_mm"])
    n2_b = float(r["bitola_estribo_adotada_mm"]); n2_s = float(r["espacamento_estribo_adotado_cm"])
    n2_c = comprimento_estribo_cm(geometria, MATERIAIS, ARMADURAS, n2_b)
    a1 = math.pi * (n1_b / 2000) ** 2
    a2 = math.pi * (n2_b / 2000) ** 2
    linhas = []
    for g in afloramentos_cm:
        h = geometria.comprimento_enterrado_m + g / 100
        n1_u = h - 2 * MATERIAIS.cobrimento_cm / 100 + ACRESCIMO_NIVELAMENTO_N1_M
        n1_t = n1_u * n1_q
        n1_p = n1_t * a1 * MATERIAIS.peso_especifico_aco_kgf_m3
        n2_q = calcular_quantidade_estribos(n1_u, n2_s, tipo)
        n2_t = n2_q / 100 * n2_c
        n2_p = n2_t * a2 * MATERIAIS.peso_especifico_aco_kgf_m3
        linhas.append({"G_cm": g, "H_m": h, "P_fuste_m": geometria.comprimento_fuste_m + g / 100,
                       "concreto_m3": geometria.volume_concreto_m3(g / 100), "escavacao_m3": geometria.volume_concreto_m3(0),
                       "n1_comp_unit_m": n1_u, "n1_comp_total_m": n1_t, "n1_peso_kgf": n1_p,
                       "n2_quantidade": n2_q, "n2_comp_total_m": n2_t, "n2_peso_kgf": n2_p, "peso_total_kgf": n1_p + n2_p})
    return {"n1": f"N1 — {n1_q} Ø {n1_b:g} mm",
            "n2": f"N2 — Ø {n2_b:g} mm c/{n2_s:g} cm — comp. {n2_c:g} cm",
            "linhas": linhas}






def rodar(entrada_json):
    global NOME_TORRE, TIPO_DE_FUNDACAO, STUB_CALCULADO, EXCENTRICIDADE_VERTICAL_MM, EXCENTRICIDADE_HORIZONTAL_MM
    global MATERIAIS, SOLOS, GEOMETRIAS, CARGAS_COMPRESSAO, CARGAS_TRACAO, ARMADURAS, METODO_N1
    global PROFUNDIDADE_TENSAO_ADMISSIVEL, ACRESCIMO_NIVELAMENTO_N1_M
    e = json.loads(entrada_json)
    METODO_N1 = e.get("metodo_n1", "envoltoria")
    global LANCAMENTO_MXMY
    LANCAMENTO_MXMY = e.get("lancamento_mxmy", "eixo")
    NOME_TORRE = e["nome_torre"]
    TIPO_DE_FUNDACAO = e.get("tipo_fundacao", "TB")
    STUB_CALCULADO = calcular_stub(e["stub"])
    EXCENTRICIDADE_VERTICAL_MM = STUB_CALCULADO["x_real_mm"]
    EXCENTRICIDADE_HORIZONTAL_MM = float(e.get("excentricidade_horizontal_mm", 0.0))
    ACRESCIMO_NIVELAMENTO_N1_M = float(e.get("acrescimo_nivelamento_n1_m", 0.0))
    MATERIAIS = Materiais(**e["materiais"])
    solos_in = [dict(x) for x in e["solos"]]
    # posição original do solo na tipificação (a precisão de tan φ depende dela, mesmo com solos desmarcados)
    ORDEM_SOLOS = {d["nome"]: d.pop("ordem", i) for i, d in enumerate(solos_in)}
    SOLOS = [Solo(**d) for d in solos_in]
    geos = {}
    PROFUNDIDADE_TENSAO_ADMISSIVEL = {}
    for k, v in e["geometrias"].items():
        v = dict(v)
        PROFUNDIDADE_TENSAO_ADMISSIVEL[k] = v.pop("profundidade_tensao_admissivel", "fuste")
        geos[k] = v
    CARGAS_COMPRESSAO = [Carga(**c) for c in e["cargas_compressao"]]
    CARGAS_TRACAO = [Carga(**c) for c in e["cargas_tracao"]]
    ARMADURAS = Armaduras(**e["armaduras"])
    todas_cargas = CARGAS_COMPRESSAO + CARGAS_TRACAO
    GEOMETRIAS = {}
    resultados, quantitativos, erros = {}, {}, {}
    for indice, solo in enumerate(SOLOS):
        try:
            geometria = Geometria(**geos[solo.nome])
            GEOMETRIAS[solo.nome] = geometria
            fatores = fatores_solo(solo, ORDEM_SOLOS[solo.nome])
            linha = {"solo": solo.nome, "D_m": geometria.diametro_m, "Db_m": geometria.diametro_base_m,
                     "La_m": geometria.altura_alargamento_m, "Lb_m": geometria.altura_rodape_m,
                     "Lf_m": geometria.comprimento_fuste_m, "L_enterrado_m": geometria.comprimento_enterrado_m}
            linha.update(verificar_compressao(solo, geometria, MATERIAIS, fatores, CARGAS_COMPRESSAO))
            linha.update(verificar_tombamento(solo, geometria, MATERIAIS, fatores, todas_cargas))
            linha.update(verificar_arrancamento_grenoble(solo, geometria, MATERIAIS, CARGAS_TRACAO))
            r2 = dimensionar_n2(geometria, MATERIAIS, todas_cargas, ARMADURAS)
            r1 = (dimensionar_n1_abaco if METODO_N1 == "abaco" else dimensionar_n1_envoltoria)(solo, geometria, MATERIAIS, fatores, CARGAS_COMPRESSAO, CARGAS_TRACAO, ARMADURAS,
                                r2["bitola_estribo_adotada_mm"], EXCENTRICIDADE_VERTICAL_MM, EXCENTRICIDADE_HORIZONTAL_MM,
                **({} if METODO_N1 == "abaco" else {"lancamento": LANCAMENTO_MXMY}))
            linha.update(r1)
            linha.update(r2)
            linha.update(pesos_tubulao(geometria, MATERIAIS))
            linha["fatores"] = fatores
            resultados[solo.nome] = linha
            quantitativos[solo.nome] = _quantitativos(solo.nome, linha, _afl(e, solo.nome), TIPO_DE_FUNDACAO)
        except Exception as ex:
            erros[solo.nome] = f"{type(ex).__name__}: {ex}"
    _padronizar_transpasse(resultados)
    return json.dumps({"solos": [s.nome for s in SOLOS], "stub": STUB_CALCULADO,
                       "excentricidade_vertical_mm": EXCENTRICIDADE_VERTICAL_MM,
                       "resultados": resultados, "quantitativos": quantitativos, "erros": erros}, default=float)
