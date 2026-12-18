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

# Cada autor (método) fica num arquivo próprio em motor/autores/ (fluxograma: "cada autor um código").
# No navegador, o programa junta esses arquivos antes deste motor; rodando direto em Python, são carregados aqui.
PARTES = ['autores/_base.py', 'autores/_maestro.py', 'autores/tubulao/estrutura_comum/calculo.py', 'autores/tubulao_com_base/compressao_terzaghi/calculo.py', 'autores/tubulao_com_base/tombamento_broms_planilha/calculo.py', 'autores/tubulao_com_base/arrancamento_biarez/calculo.py', 'autores/tubulao/estribos_n2/calculo.py', 'autores/tubulao/armadura_fuste_envoltoria/calculo.py', 'autores/tubulao_com_base/armadura_fuste_abaco/calculo.py', 'autores/tombamento_cap15/comum/calculo.py', 'autores/tombamento_cap15/broms_livro/calculo.py', 'autores/tubulao/tombamento_broms_modificado/calculo.py', 'autores/tubulao/compressao_alonso/calculo.py', 'autores/tombamento_cap15/winkler/calculo.py', 'busca/tubulao.py']
if 'PARTES_CARREGADAS' not in globals():
    import os as _os
    for _p in PARTES:
        exec(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), _p), encoding='utf-8').read(), globals())
import numpy as np
try:
    from IPython.display import display, Markdown
except ImportError:
    def display(obj):
        print(obj)

    def Markdown(texto):
        return texto


def _quantidade(casas: int) -> Decimal:
    return Decimal("1").scaleb(-casas)


def arred_excel(valor: float, casas: int = 0) -> float:
    # Equivalente ao ROUND do Excel: metade afastada de zero.
    return float(Decimal(str(valor)).quantize(_quantidade(casas), rounding=ROUND_HALF_UP))


def arred_cima_excel(valor: float, casas: int = 0) -> float:
    # Equivalente ao ROUNDUP do Excel: afasta de zero.
    d = Decimal(str(valor))
    modo = ROUND_CEILING if d >= 0 else ROUND_FLOOR
    return float(d.quantize(_quantidade(casas), rounding=modo))


def arred_baixo_excel(valor: float, casas: int = 0) -> float:
    # Equivalente ao ROUNDDOWN do Excel: aproxima de zero.
    d = Decimal(str(valor))
    modo = ROUND_FLOOR if d >= 0 else ROUND_CEILING
    return float(d.quantize(_quantidade(casas), rounding=modo))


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
        fctm = 0.3 * self.fck_mpa ** (2 / 3) if self.fck_mpa <= 500 else 2.12 * math.log(1 + 0.11 * self.fck_mpa)
        return arred_excel(0.7 * fctm / self.gamma_concreto * eta1 * eta2 * eta3, 3)


@dataclass(frozen=True)
class Solo:
    nome: str
    gamma_kgf_m3: float
    phi_graus: float
    coesao_kgf_m2: float
    aderencia_kgf_cm2: float
    submerso: bool = False
    nspt_inf: float | None = None   # NSPT inferior do solo típico (Alonso); opcional
    sigma_adm_kgf_cm2: float | None = None   # tensão admissível do solo na tipificação (Alonso); em branco = NSPT/5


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


@dataclass(frozen=True)
class Carga:
    hipotese: str
    vertical_kgf: float
    transversal_kgf: float
    longitudinal_kgf: float
    tipo_carga: str = "vento"  # vento | construcao: informativo no tubulão (usado na compressão da sapata)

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


# Método do N1: "envoltoria" (compatibilidade de deformações) ou "abaco" (planilha).
METODO_N1 = "envoltoria"

def fatores_solo(solo: Solo, indice: int) -> dict:
    # A planilha usa 6 casas para o primeiro solo e 4 para os demais.
    casas_tan = 6 if indice == 0 else 4
    tan_phi = arred_excel(math.tan(math.radians(solo.phi_graus)), casas_tan)
    nq = arred_excel(math.exp(math.pi * tan_phi) * math.tan(math.radians(45 + solo.phi_graus / 2)) ** 2, 6)
    nc = arred_excel((nq - 1) / tan_phi, 6)
    ngamma = arred_excel(2 * (nq + 1) * tan_phi, 6)
    sq = arred_excel(1 + tan_phi, 6)
    sc = arred_excel(1 + nq / nc, 6)
    sgamma = 0.6
    kp = arred_excel(math.tan(math.radians(45 + solo.phi_graus / 2)) ** 2, 3)
    return {"tan_phi": tan_phi, "Nq": nq, "Nc": nc, "Ngamma": ngamma, "Sq": sq, "Sc": sc, "Sgamma": sgamma, "Kp": kp}


def pesos_tubulao(geometria, materiais):
    vmin = geometria.volume_concreto_m3(geometria.afloramento_min_m)
    vmax = geometria.volume_concreto_m3(geometria.afloramento_max_m)
    return dict(volume_escavacao_m3=geometria.volume_concreto_m3(0),
        volume_concreto_min_m3=vmin, volume_concreto_max_m3=vmax,
        peso_proprio_min_kgf=vmin*materiais.peso_especifico_concreto_kgf_m3,
        peso_proprio_max_kgf=vmax*materiais.peso_especifico_concreto_kgf_m3)


# Lançamento dos momentos no plano Mx × My:
#   "eixo"       → momento resultante no eixo Mx (My = 0), como no P-Calc;
#   "componentes" → decomposto pelas cargas transversal (Mx) e longitudinal (My).
# Na seção circular a direção não altera o MRd; só muda a posição do ponto.
LANCAMENTO_MXMY = "eixo"


def dimensionar_n1(*args, **kwargs):
    # METODO_N1 = "envoltoria" (padrão) ou "abaco" (planilha original).
    if METODO_N1 == "abaco":
        return dimensionar_n1_abaco(*args, **kwargs)
    return dimensionar_n1_envoltoria(*args, **kwargs)


def _pacote_n1(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, armaduras, bitola_estribo_mm,
               excentricidade_vertical_mm, excentricidade_horizontal_mm):
    opcoes = {"excentricidade_vertical_mm": excentricidade_vertical_mm, "excentricidade_horizontal_mm": excentricidade_horizontal_mm,
              "lancamento_mxmy": LANCAMENTO_MXMY, "metodo_n1": METODO_N1,
              "profundidade_tensao_admissivel": PROFUNDIDADE_TENSAO_ADMISSIVEL.get(solo.nome, "fuste"), "acrescimo_nivelamento_n1_m": ACRESCIMO_NIVELAMENTO_N1_M}
    return montar_pacote(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, armaduras, 0, opcoes,
                         {"bitola_estribo_mm": bitola_estribo_mm})


def dimensionar_n1_abaco(*args, **kwargs):
    # Invólucro do autor do ábaco (motor/autores/tubulao_com_base/armadura_fuste_abaco): devolve os campos de sempre.
    return calc_tcb_armadura_fuste_abaco(_pacote_n1(*args, **kwargs))["campos"]


def dimensionar_n1_envoltoria(*args, **kwargs):
    # Invólucro do autor da envoltória (motor/autores/tubulao/armadura_fuste_envoltoria).
    return calc_tub_armadura_fuste_envoltoria(_pacote_n1(*args, **kwargs))["campos"]


def dimensionar_n2(geometria, materiais, todas_cargas, armaduras):
    # Invólucro do autor de estribos (motor/autores/tubulao/estribos_n2): devolve os campos de sempre.
    pacote = {"geometria": _dados(geometria), "materiais": _dados(materiais), "cargas_compressao": [_dados(c) for c in todas_cargas],
              "cargas_tracao": [], "armaduras": _dados(armaduras)}
    return calc_tub_estribos_n2(pacote)["campos"]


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


def _afl(e, nome):
    a = e["afloramentos_cm"]
    return a.get(nome, []) if isinstance(a, dict) else a


def montar_pacote(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, armaduras, ordem, opcoes,
                  estrutural=None) -> dict:
    # Entrada única (JSON-able) de todos os autores de um solo.
    return {
        "tipo_fundacao": "tubulao_com_base",
        "solo": dict(_dados(solo), ordem=ordem),
        "fatores": dict(fatores),
        "geometria": _dados(geometria),
        "materiais": _dados(materiais),
        "cargas_compressao": [_dados(c) for c in cargas_compressao],
        "cargas_tracao": [_dados(c) for c in cargas_tracao],
        "armaduras": _dados(armaduras),
        "pesos": pesos_tubulao(geometria, materiais),
        "opcoes": {k: opcoes[k] for k in ("excentricidade_vertical_mm", "excentricidade_horizontal_mm", "lancamento_mxmy", "metodo_n1",
                                          "profundidade_tensao_admissivel", "acrescimo_nivelamento_n1_m")},
        "estrutural": dict(estrutural or {}),
    }


def _pacote_geotecnico(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao):
    # Pacote enxuto (só o que os autores de compressão/tombamento/arrancamento leem) para os invólucros abaixo,
    # usados pela busca de dimensão ótima; a profundidade da tensão admissível vem da tabela do motor.
    return {"tipo_fundacao": "tubulao_com_base", "solo": _dados(solo), "fatores": dict(fatores),
            "geometria": _dados(geometria), "materiais": _dados(materiais),
            "cargas_compressao": [_dados(c) for c in cargas_compressao], "cargas_tracao": [_dados(c) for c in cargas_tracao],
            "pesos": pesos_tubulao(geometria, materiais),
            "opcoes": {"profundidade_tensao_admissivel": PROFUNDIDADE_TENSAO_ADMISSIVEL[solo.nome]}}


def verificar_compressao(solo, geometria, materiais, fatores, cargas_compressao):
    return calc_tcb_compressao_terzaghi(_pacote_geotecnico(solo, geometria, materiais, fatores, cargas_compressao, []))["campos"]


def verificar_tombamento(solo, geometria, materiais, fatores, todas_cargas):
    return calc_tcb_tombamento_broms_planilha(_pacote_geotecnico(solo, geometria, materiais, fatores, todas_cargas, []))["campos"]


def verificar_arrancamento_grenoble(solo, geometria, materiais, cargas_tracao):
    return calc_tcb_arrancamento_biarez(_pacote_geotecnico(solo, geometria, materiais, {}, [], cargas_tracao))["campos"]


def rodar(entrada_json):
    global NOME_TORRE, TIPO_DE_FUNDACAO, STUB_CALCULADO, EXCENTRICIDADE_VERTICAL_MM, EXCENTRICIDADE_HORIZONTAL_MM
    global MATERIAIS, SOLOS, GEOMETRIAS, CARGAS_COMPRESSAO, CARGAS_TRACAO, ARMADURAS, METODO_N1
    global PROFUNDIDADE_TENSAO_ADMISSIVEL, ACRESCIMO_NIVELAMENTO_N1_M
    e = json.loads(entrada_json)
    if e.get("modo") == "busca":   # dimensão ótima (motor/busca/tubulao.py)
        return json.dumps(buscar_dimensao_otima(e), default=float)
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
    if e.get("modo") == "pacotes":   # só monta o pacote de cada solo (gera os pacote.json), sem calcular
        pacs = {}
        for s in SOLOS:
            g = Geometria(**geos[s.nome])
            opcoes = {"excentricidade_vertical_mm": EXCENTRICIDADE_VERTICAL_MM, "excentricidade_horizontal_mm": EXCENTRICIDADE_HORIZONTAL_MM,
                      "lancamento_mxmy": LANCAMENTO_MXMY, "metodo_n1": METODO_N1,
                      "profundidade_tensao_admissivel": PROFUNDIDADE_TENSAO_ADMISSIVEL[s.nome],
                      "acrescimo_nivelamento_n1_m": ACRESCIMO_NIVELAMENTO_N1_M}
            pacs[s.nome] = montar_pacote(s, g, MATERIAIS, fatores_solo(s, ORDEM_SOLOS[s.nome]), CARGAS_COMPRESSAO, CARGAS_TRACAO, ARMADURAS,
                                         ORDEM_SOLOS[s.nome], opcoes)
        return json.dumps(pacs, default=float)
    resultados, quantitativos, erros = {}, {}, {}
    for indice, solo in enumerate(SOLOS):
        try:
            geometria = Geometria(**geos[solo.nome])
            GEOMETRIAS[solo.nome] = geometria
            fatores = fatores_solo(solo, ORDEM_SOLOS[solo.nome])
            linha = {"solo": solo.nome, "D_m": geometria.diametro_m, "Db_m": geometria.diametro_base_m,
                     "La_m": geometria.altura_alargamento_m, "Lb_m": geometria.altura_rodape_m,
                     "Lf_m": geometria.comprimento_fuste_m, "L_enterrado_m": geometria.comprimento_enterrado_m}
            opcoes = {"excentricidade_vertical_mm": EXCENTRICIDADE_VERTICAL_MM, "excentricidade_horizontal_mm": EXCENTRICIDADE_HORIZONTAL_MM,
                      "lancamento_mxmy": LANCAMENTO_MXMY, "metodo_n1": METODO_N1,
                      "profundidade_tensao_admissivel": PROFUNDIDADE_TENSAO_ADMISSIVEL[solo.nome],
                      "acrescimo_nivelamento_n1_m": ACRESCIMO_NIVELAMENTO_N1_M}
            pacote = montar_pacote(solo, geometria, MATERIAIS, fatores, CARGAS_COMPRESSAO, CARGAS_TRACAO, ARMADURAS, ORDEM_SOLOS[solo.nome], opcoes)
            linha["autores"] = {esf: rodar_autores("tubulao_com_base", esf, pacote, pos_n1=False) for esf in ("compressao", "tombamento", "arrancamento")}
            for esf in ("compressao", "tombamento", "arrancamento"):
                linha.update(padrao(linha["autores"][esf], opcoes)["campos"])
            linha["autores"]["estribos"] = rodar_autores("tubulao_com_base", "estribos", pacote, pos_n1=False)
            r2 = padrao(linha["autores"]["estribos"])["campos"]
            # N1 (armadura do fuste): os dois autores rodam; o campo da linha vem do que padrao() escolhe (metodo_n1)
            pacote_n1 = dict(pacote, estrutural={"bitola_estribo_mm": r2["bitola_estribo_adotada_mm"]})
            linha["autores"]["armadura_fuste"] = rodar_autores("tubulao_com_base", "armadura_fuste", pacote_n1)
            linha.update(padrao(linha["autores"]["armadura_fuste"], opcoes)["campos"])
            linha.update(r2)
            linha.update(pesos_tubulao(geometria, MATERIAIS))
            linha["fatores"] = fatores
            # autores que dependem da N1 (Broms do livro precisa do Mu do fuste) rodam depois dela
            pacote_n1 = dict(pacote, estrutural={"bitola_estribo_mm": r2["bitola_estribo_adotada_mm"], "Mu_n1_kgfm": linha.get("MRd_n1_kgfm")})
            for esf in ("compressao", "tombamento", "arrancamento"):
                linha["autores"][esf].update(rodar_autores("tubulao_com_base", esf, pacote_n1, pos_n1=True))
                linha["autores"][esf] = dict(sorted(linha["autores"][esf].items(), key=lambda kv: kv[1]["autor"]["ordem"]))
            # a tela remonta o formato antigo do tombamento (autores_tombamento) a partir de autores.tombamento (linhaTb)
            _guardar_autores(linha["autores"])
            resultados[solo.nome] = linha
            quantitativos[solo.nome] = _quantitativos(solo.nome, linha, _afl(e, solo.nome), TIPO_DE_FUNDACAO)
        except ErroAutor as ex:
            erros[solo.nome] = str(ex)
        except Exception as ex:
            erros[solo.nome] = f"{type(ex).__name__}: {ex}"
    _padronizar_transpasse(resultados)
    return json.dumps({"solos": [s.nome for s in SOLOS], "stub": STUB_CALCULADO,
                       "excentricidade_vertical_mm": EXCENTRICIDADE_VERTICAL_MM,
                       "resultados": resultados, "quantitativos": quantitativos, "erros": erros}, default=float)
