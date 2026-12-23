# -*- coding: utf-8 -*-
"""Leitura da planilha de tipificação da LT (aba "Tipif.") para o programa de fundações.

Motor auxiliar (como o do DXF): na tela roda no Pyodide, com openpyxl, e recebe o arquivo em base64.
As colunas são achadas pelo texto do cabeçalho (linhas 1-2), não pela posição; coluna ausente vira
campo vazio e um aviso. A aba "Parâmetros" não é lida. Interface com o app: rodar(entrada_json) -> JSON.
"""
import base64
import io
import json
import math
import re
import unicodedata

import openpyxl

ABA = "Tipif."
GRUPOS = ("mastro", "estai", "autoportante")
FT = {"T": "tsb", "TB": "tcb", "TE": "tsb", "TBE": "tcb", "S": "sap"}   # TE/TBE: tubulão do estai (mesmos motores, só tração)


def _norm(v):
    if v is None:
        return ""
    s = str(v).replace("\u00ba", "\u00b0").replace("\u00aa", "a")  # "Nº" (ordinal) vale como "N°" (grau)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s).strip().lower()


def _texto(v):
    if v is None:
        return None
    s = str(v).strip()
    return s or None


def _num(v):
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(v) else None
    s = str(v).strip().replace(",", ".")
    try:
        x = float(s)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def _num_ou_texto(v):
    n = _num(v)
    if n is not None:
        return n
    t = _texto(v)
    return None if t in (None, "-") else t


def _fmt_numero(v):
    t = _texto(v)
    if t is None:
        return None
    n = _num(v)
    if n is not None and n == int(n) and not isinstance(v, str):
        return str(int(n))
    return t


def decompor_codigo(codigo):
    t = _texto(codigo)
    if t is None or t == "-":
        return None
    partes = [p.strip() for p in t.split("-")]
    estrutura = partes[0]
    solo = partes[-1] if len(partes) > 1 else None
    tipo = "-".join(partes[1:-1]) if len(partes) > 2 else None
    return {"codigo": t, "estrutura": estrutura, "tipo": tipo, "solo": solo,
            "ft": FT.get(tipo.upper()) if tipo else None}


def _achar_aba(wb, nome):
    alvo = _norm(nome)
    for n in wb.sheetnames:
        if _norm(n) == alvo:
            return wb[n]
    return None


def _linhas(ws):
    return [list(r) for r in ws.iter_rows(values_only=True)]


def _mapear(cab1, cab2, avisos):
    """Devolve dict campo -> índice de coluna, nspt [(prof, col)], fundações {grupo: {papel: (col_cod, col_prof)}}."""
    n = max(len(cab1), len(cab2))
    c1 = list(cab1) + [None] * (n - len(cab1))
    c2 = list(cab2) + [None] * (n - len(cab2))
    h = [_norm(x) for x in c2]
    col = {}

    def primeiro(pred, depois=-1):
        for i in range(depois + 1, n):
            if h[i] and pred(h[i]):
                return i
        return None

    col["numero"] = primeiro(lambda s: s == "n° da estrutura")
    col["seq"] = primeiro(lambda s: s in ("n°", "no"))
    col["e"] = primeiro(lambda s: re.fullmatch(r"e( \(m\))?", s) is not None)
    col["n"] = primeiro(lambda s: re.fullmatch(r"n( \(m\))?", s) is not None)
    col["estrutura"] = primeiro(lambda s: s == "estrutura")
    col["extensao"] = primeiro(lambda s: s == "extensao")
    col["boletim"] = primeiro(lambda s: s == "n° boletim")
    col["dist"] = primeiro(lambda s: s == "distancia")
    col["solo"] = primeiro(lambda s: s == "solo")
    col["solo_car"] = primeiro(lambda s: s.startswith("solo caracter"))
    col["na"] = primeiro(lambda s: s == "na")
    # NSPT: cabeçalhos numéricos
    nspt = []
    for i in range(n):
        p = _num(c2[i]) if not isinstance(c2[i], bool) else None
        if p is not None and h[i] and re.fullmatch(r"\d+([.,]\d+)?", h[i]):
            nspt.append((p, i))
    primeira_nspt = nspt[0][1] if nspt else n
    # profundidade da sondagem: "Prof. (m)" antes do bloco de NSPT
    col["prof"] = None
    primeiro_grupo = next((i for i in range(n) if _norm(c1[i]) in GRUPOS), n)
    for i in range(min(primeira_nspt, primeiro_grupo)):
        if h[i].startswith("prof"):
            col["prof"] = i
            break
    # fundações com profundidade: grupo (linha 1) seguido de coluna "Prof." logo depois do código
    fund = {}
    for i in range(n):
        g = _norm(c1[i])
        if g not in GRUPOS or not (i + 1 < n and h[i + 1].startswith("prof")):
            continue  # só o bloco com profundidade (o curto não tem "Prof." ao lado)
        fim = next((j for j in range(i + 1, n) if _norm(c1[j])), n)
        papeis = {}
        for r, papel in enumerate(("principal", "alt1", "alt2")):
            cc = i + 2 * r
            if cc + 1 < min(fim, n) and h[cc + 1].startswith("prof"):
                papeis[papel] = (cc, cc + 1)
        if papeis and g not in fund:
            fund[g] = papeis
    esperados = {"numero": "N° Da estrutura", "e": "E", "n": "N", "estrutura": "Estrutura", "extensao": "Extensão",
                 "boletim": "N° Boletim", "dist": "Distância", "solo": "Solo", "solo_car": "Solo Característico",
                 "na": "NA", "prof": "Prof. (m)", "seq": "N°"}
    for k, nome in esperados.items():
        if col[k] is None:
            avisos.append(f"Coluna '{nome}' não encontrada na aba '{ABA}': campo ficará vazio.")
    if not nspt:
        avisos.append("Colunas de NSPT (profundidades) não encontradas: sem golpes.")
    if not fund:
        avisos.append("Bloco de fundações com profundidade (Mastro/Estai/Autoportante) não encontrado.")
    return col, nspt, fund


def _z_terreno(wb, avisos):
    ws = _achar_aba(wb, "Ensaios")
    if ws is None:
        return {}
    it = ws.iter_rows(values_only=True)
    ih = ie = iz = None
    for k, lin in enumerate(it):
        h = [_norm(x) for x in lin]
        if "n° da estrutura" in h:
            ie = h.index("n° da estrutura")
            iz = next((i for i, x in enumerate(h) if x.startswith("zterreno")), None)
            break
        if k >= 5:
            break
    if ie is None:
        return {}
    if iz is None:
        avisos.append("Aba 'Ensaios' sem coluna 'Zterreno (m)': cota do terreno vazia.")
        return {}
    out = {}
    achou = False
    for r in it:
        if all(x is None for x in r):
            if achou:
                break  # fim dos dados (linhas vazias logo abaixo do cabeçalho são puladas)
            continue
        achou = True
        if ie < len(r) and iz < len(r):
            k = _fmt_numero(r[ie])
            z = _num(r[iz])
            if k and z is not None:
                out[k] = z
    return out


def ler_tipificacao(conteudo):
    avisos = []
    try:
        wb = openpyxl.load_workbook(io.BytesIO(conteudo), read_only=True, data_only=True)
    except Exception as e:
        raise ValueError("Não foi possível abrir o arquivo como planilha .xlsx/.xlsm: %s" % e)
    try:
        ws = _achar_aba(wb, ABA)
        if ws is None:
            raise ValueError("A planilha não tem a aba 'Tipif.'")
        linhas = _linhas(ws)
        if len(linhas) < 3:
            raise ValueError("A aba 'Tipif.' não tem dados")
        col, nspt, fund = _mapear(linhas[0], linhas[1], avisos)
        zmap = _z_terreno(wb, avisos)
    finally:
        wb.close()

    def cel(r, k):
        i = col.get(k)
        return r[i] if i is not None and i < len(r) else None

    def cel_i(r, i):
        return r[i] if i is not None and i < len(r) else None

    torres = []
    for r in linhas[2:]:
        numero = _fmt_numero(cel(r, "numero"))
        estrutura = _texto(cel(r, "estrutura"))
        if not numero or not estrutura:
            continue
        e, n = _num(cel(r, "e")), _num(cel(r, "n"))
        seq = _num(cel(r, "seq"))
        golpes = []
        for p, i in nspt:
            v = cel_i(r, i)
            g = _num(v)
            if g is not None:
                golpes.append({"prof_m": p, "golpes": int(g) if g == int(g) else g})
            else:
                t = _texto(v)
                if t and t != "-":
                    golpes.append({"prof_m": p, "golpes": t})
        fundacoes = {}
        for g, papeis in fund.items():
            d = {}
            for papel in ("principal", "alt1", "alt2"):
                if papel in papeis:
                    cc, cp = papeis[papel]
                    cod = _texto(cel_i(r, cc))
                    d[papel] = None if cod in (None, "-") else {"codigo": cod, "prof_m": _num(cel_i(r, cp))}
                else:
                    d[papel] = None
            fundacoes[g] = d
        torres.append({
            "seq": int(seq) if seq is not None else len(torres) + 1,
            "numero": numero,
            "e": e, "n": n,
            "estrutura": estrutura,
            "extensao": _fmt_numero(cel(r, "extensao")),
            "boletim": _fmt_numero(cel(r, "boletim")),
            "dist_sondagem_m": _num(cel(r, "dist")),
            "solo": _texto(cel(r, "solo")),
            "solo_caracteristico": _texto(cel(r, "solo_car")),
            "na": _num_ou_texto(cel(r, "na")),
            "prof_m": _num(cel(r, "prof")),
            "nspt": golpes,
            "fundacoes": fundacoes,
            "progressiva_m": 0.0,
            "z_terreno_m": zmap.get(numero),
        })
    # progressiva: soma das distâncias entre coordenadas consecutivas
    acum, ant = 0.0, None
    for t in torres:
        if t["e"] is not None and t["n"] is not None:
            if ant is not None:
                acum += math.hypot(t["e"] - ant[0], t["n"] - ant[1])
            ant = (t["e"], t["n"])
        t["progressiva_m"] = round(acum, 3)
    if not torres:
        avisos.append("Nenhuma torre encontrada (linhas com 'N° Da estrutura' e 'Estrutura').")
    return {"torres": torres, "avisos": avisos, "aba": ABA}


def rodar(entrada_json):
    try:
        dados = json.loads(entrada_json)
        conteudo = base64.b64decode(dados["arquivo_b64"])
        return json.dumps(ler_tipificacao(conteudo), ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erro": str(e)}, ensure_ascii=False)
