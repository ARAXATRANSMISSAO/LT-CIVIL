"""Extrai casos de referência das planilhas validadas (2.0/referencia/*.xlsm) e compara com a 2.0.

    python 2.0/ferramentas/extrair_referencias.py

Grava, só localmente (a pasta 2.0/referencia/ está fora do git):
  - 2.0/referencia/fixtures/<planilha>__<tipo>.json  {"tipo", "entrada", "esperado": {solo: {campo: valor}}}
  - 2.0/referencia/comparacao.md                     planilha | solo | campo | planilha | 2.0 | ok?

As planilhas são abertas só para leitura (openpyxl, data_only=True): nenhuma macro é executada.
Cada planilha é reconhecida pelo conteúdo (abas e tipo de fundação), não pelo nome do arquivo.
Nas fixtures vão só números e os nomes dos solos — nada de nomes de pessoas, títulos ou códigos.
"""
import json
import sys
import warnings
from pathlib import Path

import openpyxl

RAIZ = Path(__file__).resolve().parents[2]
REF = RAIZ / "2.0" / "referencia"
FIX = REF / "fixtures"
sys.path.insert(0, str(RAIZ / "2.0" / "motor"))
warnings.filterwarnings("ignore")

COLS = "BCDEF"
ARMADURAS = {"bitolas_longitudinais_disponiveis_mm": [10, 12.5, 16, 20, 25], "bitolas_estribos_disponiveis_mm": [6.3, 8],
             "espacamento_longitudinal_min_cm": 7, "espacamento_longitudinal_ideal_min_cm": 10,
             "espacamento_longitudinal_ideal_max_cm": 12, "espacamento_longitudinal_max_cm": 15}


class Aba:
    def __init__(self, ws):
        self.v = {}
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    self.v[c.coordinate] = c.value

    def __call__(self, ref, padrao=None):
        return self.v.get(ref, padrao)

    def num(self, ref):
        x = self.v.get(ref)
        return float(x) if isinstance(x, (int, float)) else None


def _afl(gmin, gmax):
    mn, mx = round(gmin * 100), round(gmax * 100)
    l = list(range(mn, mx + 1, 10))
    if not l or l[-1] != mx:
        l.append(mx)
    return l


def _cargas(a, linha_hip, cols="MNOP"):
    out = []
    for c in cols:
        h = a(f"{c}{linha_hip}")
        v = a.num(f"{c}{linha_hip + 1}")
        if h is None or v is None:
            continue
        out.append({"hipotese": str(h), "vertical_kgf": v, "transversal_kgf": a.num(f"{c}{linha_hip + 2}") or 0.0,
                    "longitudinal_kgf": a.num(f"{c}{linha_hip + 3}") or 0.0})
    return out


# ------------------------------------------------------------------ tubulões (modelo com "Tabela 1")

def tubulao_novo(a, f, tipo):
    """Inputs do modelo novo: solos nas colunas B..F; TSB e TCB calculados lado a lado.
    `f` = mesma aba com fórmulas (para saber se σadm do TCB usa a profundidade total ou a do fuste)."""
    tb = tipo == "tubulao_com_base"
    solos, geos, esperado, conhecidas = [], {}, {}, {}
    for i, c in enumerate(COLS):
        nome = a(f"{c}34")
        if nome is None:
            continue
        nome = str(nome)
        solos.append({"ordem": i, "nome": nome, "gamma_kgf_m3": a.num(f"{c}37"), "phi_graus": a.num(f"{c}38"),
                      "coesao_kgf_m2": a.num(f"{c}39"), "aderencia_kgf_cm2": a.num(f"{c}41"),
                      "submerso": str(a(f"{c}33", "")).strip().lower().startswith("s")})
        if tb:
            prof = "total" if f"${69}" in str(f(f"{c}107", "")) else "fuste"
            g = {"profundidade_tensao_admissivel": prof, "diametro_m": a.num(f"{c}67"), "diametro_base_m": a.num(f"{c}68"),
                 "comprimento_enterrado_m": a.num(f"{c}69"), "altura_rodape_m": a.num(f"{c}70"), "angulo_base_graus": 60.0,
                 "afloramento_min_m": a.num(f"{c}65"), "afloramento_max_m": a.num(f"{c}66")}
            esperado[nome] = {"sigma_solicitante_kgf_cm2": a.num(f"{c}106"), "sigma_admissivel_kgf_cm2": a.num(f"{c}107"),
                              "fs_tombamento": a.num(f"{c}123"), "fs_arrancamento": a.num(f"{c}155"),
                              "bitola_longitudinal_mm": a.num(f"{c}192"), "quantidade_barras": a.num(f"{c}194"),
                              "As_adotada_cm2": a.num(f"{c}197"),
                              "bitola_estribo_adotada_mm": a.num(f"{'HIJKL'[i]}287"), "espacamento_estribo_adotado_cm": a.num(f"{'HIJKL'[i]}288")}
        else:
            g = {"diametro_m": a.num(f"{c}54"), "comprimento_enterrado_m": a.num(f"{c}55"),
                 "afloramento_min_m": a.num(f"{c}52"), "afloramento_max_m": a.num(f"{c}53")}
            esperado[nome] = {"sigma_solicitante_kgf_cm2": a.num(f"{c}96"), "sigma_admissivel_kgf_cm2": a.num(f"{c}97"),
                              "fs_tombamento": a.num(f"{c}117"), "fs_arrancamento": a.num(f"{c}136"),
                              "bitola_longitudinal_mm": a.num(f"{c}239"), "quantidade_barras": a.num(f"{c}241"),
                              "As_adotada_cm2": a.num(f"{c}244"),
                              "bitola_estribo_adotada_mm": a.num(f"{c}287"), "espacamento_estribo_adotado_cm": a.num(f"{c}288")}
        geos[nome] = g
    entrada = {
        "tipo": tipo, "nome_torre": "REF", "tipo_fundacao": "TB" if tb else "T",
        "stub": {"codigo": "", "altura_real_mm": a.num("F4"), "altura_vertical_mm": a.num("F5"), "altura_enterrada_mm": a.num("F6"),
                 "espessura_mm": a.num("F7"), "nivel_concreto_mm": a.num("F9") or 0.0, "secante_beta_real": a.num("F10"),
                 "secante_alfa_transversal": a.num("F11"), "secante_alfa_longitudinal": a.num("F12"),
                 "e_real_mm": a.num("F13"), "e_trans_mm": a.num("F14"), "e_long_mm": a.num("F15"), "e_horiz_mm": None},
        "materiais": {"fck_mpa": a.num("O5"), "fyk_mpa": a.num("O4"), "gamma_aco": a.num("O6"), "gamma_concreto": a.num("O7"),
                      "peso_especifico_concreto_kgf_m3": a.num("O8"), "peso_especifico_aco_kgf_m3": 7850.0,
                      "cobrimento_cm": a.num("O9"), "coef_geotecnico": a.num("O16"), "coef_estrutural": a.num("O17")},
        "solos": solos, "geometrias": geos,
        "cargas_compressao": _cargas(a, 36), "cargas_tracao": _cargas(a, 42),
        "armaduras": dict(ARMADURAS),
        "afloramentos_cm": {n: _afl(g["afloramento_min_m"], g["afloramento_max_m"]) for n, g in geos.items()},
        "excentricidade_horizontal_mm": a.num("F30") or 0.0, "acrescimo_nivelamento_n1_m": 0.0,
    }
    return entrada, esperado, conhecidas


# ------------------------------------------------------------------ sapata (uma aba de cálculo por solo)

def _hipoteses(a, linha_hip):
    out = []
    for c in "EFGH":
        h, v = a(f"{c}{linha_hip}"), a.num(f"{c}{linha_hip + 1}")
        if h is None or v is None:
            continue
        out.append({"hipotese": str(h).strip(), "vertical_kgf": v, "transversal_kgf": a.num(f"{c}{linha_hip + 2}") or 0.0,
                    "longitudinal_kgf": a.num(f"{c}{linha_hip + 3}") or 0.0})
    return out


def _min_linha(a, linha):
    xs = [a.num(f"{c}{linha}") for c in "EFGH"]
    xs = [x for x in xs if x is not None]
    return min(xs) if xs else None


def sapata(wb):
    abas = [n for n in wb.sheetnames if "-S-" in n and not n.upper().startswith("TEMPLATE")]
    solos, esperado, conhecidas, base = [], {}, {}, None
    for n in abas:
        a = Aba(wb[n])
        if base is None:
            base = a
        nome = str(a("B6"))
        solos.append({"nome": nome, "gamma": a.num("B10"), "phi": a.num("B11"), "coesao": a.num("B12") or 0.0,
                      "solo_cimento": "Sim" if str(a("C6", "")).strip().lower().startswith("s") else "Não",
                      "sigma_adm": a.num("B13"), "gamma_sc": a.num("C10") or 1800.0,
                      "A": a.num("K10"), "a": a.num("K11"), "La": a.num("K6"), "Lb": a.num("K7"), "Lf": a.num("K9"),
                      "gmin": a.num("K16"), "gmax": a.num("K17"),
                      "barra_base_mm": a.num("I217"), "barra_fuste_mm": a.num("I258"), "barras_extra_base": 0})
        # linha 19 = FS de borda (σadm·1,3/σborda) e linha 20 = FS empírico: comparar com o menor dos dois na 2.0
        esperado[nome] = {"FS_compressao_geral_min": min(x for x in (_min_linha(a, 19), _min_linha(a, 20)) if x is not None),
                          "FS_arrancamento_min": _min_linha(a, 21), "FS_tombamento_min": _min_linha(a, 23),
                          "FS_deslizamento_min": _min_linha(a, 25), "FS_puncao_min": _min_linha(a, 26),
                          "N1_n": a.num("G258"), "N1_phi_mm": a.num("I258"), "N1_esp_cm": a.num("K258"),
                          "base_n": a.num("G217"), "base_phi_mm": a.num("I217"), "base_esp_cm": a.num("K217"),
                          "N2_phi_mm": a.num("I320"), "N2_esp_cm": a.num("K320")}
    a = base
    entrada = {
        "tipo": "sapata", "nome_torre": "REF", "tipo_fundacao": "S",
        "stub_sapata": {"h_mm": a.num("N6"), "H_mm": a.num("N7"), "enterrado_vertical_mm": a.num("N8"),
                        "nivel_concreto_mm": a.num("N10") or 0.0, "sec_beta": a.num("N11"),
                        "sec_alfa_long": a.num("N12"), "sec_alfa_trans": a.num("N13")},
        "materiais": {"fck_mpa": a.num("B15") / 10, "fck_kgf_cm2": a.num("B15"), "fyk_kgf_cm2": a.num("B16"),
                      "gamma_c": a.num("B21"), "gamma_s": a.num("B20"), "gamma_concreto": a.num("B17"),
                      "gamma_aco": a.num("B19"), "cob_cm": a.num("B22")},
        "coef_geo": a.num("E16"), "coef_estr": a.num("E17"), "solos": solos, "geometrias": {},
        "cargas_compressao": _hipoteses(a, 6), "cargas_tracao": _hipoteses(a, 11),
    }
    # tipo de carga de cada hipótese de compressão, lido do fator que a própria planilha aplicou na borda:
    # FS_borda (linha 19) × σborda (linha 35) / σadm (linha 42) = 1,3 (vento) ou 1,0 (construção)
    for i, c in enumerate(entrada["cargas_compressao"]):
        fs, sb, sadm = a.num(f"{'EFGH'[i]}19"), a.num(f"{'BCDE'[i]}35"), a.num(f"{'BCDE'[i]}42")
        fator = fs * sb / sadm if fs and sb and sadm else 1.3
        c["tipo_carga"] = "construcao" if abs(fator - 1.0) < 0.05 else "vento"
    return entrada, esperado, conhecidas


def identificar(wb):
    nomes = wb.sheetnames
    if "Tabela 1" in nomes:
        return "tubulao_novo"
    if any(n.endswith("-T-I") for n in nomes):
        return "tubulao_antigo"
    if "Parâmetros" in nomes:
        return "sapata"
    return None


def _v1(tipo):
    import contextlib, importlib.util, io
    spec = importlib.util.spec_from_file_location(f"v1_{tipo}", RAIZ / "motor" / f"{tipo}.py")
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def _rodar_v1(entrada):
    import contextlib, io
    e = dict(entrada)
    mod = _v1(e.pop("tipo"))
    with contextlib.redirect_stdout(io.StringIO()):
        return json.loads(mod.rodar(json.dumps(e)))


def igual(a, b):
    """Mesma tolerância do teste: FS arredondados a 2 casas na planilha → 0,011 ou 0,5 %."""
    if a is None or b is None:
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= max(0.011, 0.005 * abs(a))
    return a == b


def classificar(entrada, esperado):
    """Diferenças planilha × 2.0 que já existiam na v1 (2.0 = v1) ou vêm das mudanças intencionais (MUDANCAS.md)."""
    from fundacoes import api
    r20 = api.verificar(entrada)
    r1 = _rodar_v1(entrada)
    conhecidas, linhas, falhas = {}, [], 0
    for solo, campos in esperado.items():
        l20, l1 = dict(r20["resultados"].get(solo, {})), dict(r1["resultados"].get(solo, {}))
        for lin in (l20, l1):
            fs = [lin.get(k) for k in ("FS_compressao_min", "FS_empirico_min") if lin.get(k) is not None]
            if fs:
                lin["FS_compressao_geral_min"] = min(fs)
        for campo, vp in campos.items():
            v20, v1 = l20.get(campo), l1.get(campo)
            if vp is None or igual(vp, v20):
                st = "ok"
            elif igual(v20, v1):
                st = "já existia na v1"
                conhecidas.setdefault(solo, {})[campo] = {"motivo": st, "valor_20": v20}
            elif igual(vp, v1):
                st = "FALHA: a 2.0 se afastou da planilha e da v1"
                falhas += 1
            else:
                st = "mudança intencional da 2.0 (ver MUDANCAS.md)"
                conhecidas.setdefault(solo, {})[campo] = {"motivo": st, "valor_20": v20}
            linhas.append((solo, campo, vp, v1, v20, st))
    return conhecidas, linhas, falhas, r20["erros"]


def _f(v):
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def main():
    FIX.mkdir(parents=True, exist_ok=True)
    gerados, nao_extraidas = [], []
    for arq in sorted(REF.glob("*.xlsm")):
        wb = openpyxl.load_workbook(arq, data_only=True, read_only=True)
        modelo = identificar(wb)
        if modelo == "tubulao_novo":
            a = Aba(wb["Inputs"])
            f = Aba(openpyxl.load_workbook(arq, data_only=False, read_only=True)["Inputs"])
            for tipo in ("tubulao_sem_base", "tubulao_com_base"):
                gerados.append((arq.stem, tipo) + tubulao_novo(a, f, tipo)[:2])
        elif modelo == "sapata":
            gerados.append((arq.stem, "sapata") + sapata(wb)[:2])
        else:
            nao_extraidas.append(arq.name)
    total_falhas = 0
    with (REF / "comparacao.md").open("w", encoding="utf-8") as rel:
        NL = chr(10)
        rel.write("# Comparação com as planilhas validadas" + NL + NL
                  + "N1 pelo método do ábaco (o da planilha). Tolerância: 0,011 ou 0,5 %." + NL + NL)
        for n in nao_extraidas:
            rel.write(f"- {n}: modelo antigo de planilha, não extraído." + NL)
        for stem, tipo, entrada, esperado in gerados:
            entrada["metodo_n1"] = "abaco"
            conhecidas, linhas, falhas, erros = classificar(entrada, esperado)
            total_falhas += falhas
            (FIX / f"{stem}__{tipo}.json").write_text(json.dumps({"tipo": tipo, "entrada": entrada, "esperado": esperado,
                                                                  "diferencas_conhecidas": conhecidas},
                                                                 ensure_ascii=False, indent=1), encoding="utf-8")
            rel.write(NL + f"## {stem} — {tipo}" + NL + NL)
            if erros:
                rel.write(f"Erros: {erros}" + NL + NL)
            rel.write("| Solo | Campo | Planilha | v1 | 2.0 | Situação |" + NL + "|---|---|---|---|---|---|" + NL)
            for solo, campo, vp, v1, v20, st in linhas:
                rel.write(f"| {solo} | {campo} | {_f(vp)} | {_f(v1)} | {_f(v20)} | {st} |" + NL)
            print(f"{stem} {tipo}: {len(linhas)} campos, {sum(len(c) for c in conhecidas.values())} diferenças conhecidas, {falhas} falhas")
    print("não extraídas:", nao_extraidas or "-")
    return 1 if total_falhas else 0


if __name__ == "__main__":
    sys.exit(main())
