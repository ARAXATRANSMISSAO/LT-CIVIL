"""Reproducao independente da aba 'M5AH-VIb (0A)' de BLOCO ANCORADO.xlsx.
Unidades da planilha: kgf, m (geometria), cm (secoes), kgf/cm2 (tensoes).
Compara cada saida com o valor cacheado no xlsx (openpyxl data_only)."""
import math, json, sys
import openpyxl

XLSX = sys.argv[1]
EXCEL_QUIRK = len(sys.argv) < 4 or sys.argv[3] != 'corrigido'
wb = openpyxl.load_workbook(XLSX, data_only=True)
ws = wb['M5AH-VIb (0A)']
v = lambda c: ws[c].value

def rup(x, d=0):
    f = 10 ** d; return math.ceil(x * f - 1e-12) / f
def rdn(x, d=0):
    f = 10 ** d; return math.floor(x * f + 1e-12) / f

# ---------------- ENTRADAS ----------------
E = dict(
    rocha='VIb',
    # PARAMETROS (coluna VIb)
    gamma_r=2000.0,       # kgf/m3  (usado como 'gsolo' C4)
    sigma_r=8.0,          # kgf/cm2 tensao admissivel na rocha
    tau_ar=18000.0,       # kgf/m2  aderencia graute(argamassa) x rocha
    tau_br=3000.0,        # kgf/m2  cisalhamento rocha (cone)
    gamma_c=2500.0, fck=250.0, fck_nata=150.0, fyk=5000.0, cob=0.05,
    FS_carreg=1.1, gs=1.15, gc=1.4, FS_chumb=1.75,
    A=2.4, a=0.8, Gmin=0.3, Gmax=1.8, Lfmin=1.2, Lfmax=2.3, La=0.8,
    Lb=4.55, D_furo=0.10, phi_ch=0.025, n_furos=8, barras_por_furo=2,
    sec_beta=1.061,
    phi_fuste=16, phi_estribo=8, s_estribo=15, phi_bloco=16, barras_extra_sup=11,
    phi_cis_bloco=10, s_cis_bloco=15,
    hip_C=['C3 1I', 'A4 1', 'A4 11I', 'A4 11II'],
    C=[78156, 68776, 63246, 38807], HCT=[4247, 7147, 7304, 12193], HCL=[2813, 5818, 10131, 10093],
    hip_T=['C5 1R', 'A5 1R', 'A5 11HR', 'A5 11HRI'],
    T=[66960, 61834, 51033, 24021], HTT=[3013, 5036, 7149, 9767], HTL=[3583, 7335, 11517, 9749],
)
e = E; k = e['FS_carreg']
A, a, La, Lb = e['A'], e['a'], e['La'], e['Lb']
Hmax = e['Gmax'] + e['Lfmax'] + La                     # L19
L17 = e['Gmax'] + e['Lfmax']                           # h do fuste (max)
L1 = A - 0.30                                          # L13: lado do quadrado dos furos
HCR = [math.hypot(x, y) for x, y in zip(e['HCT'], e['HCL'])]
HTR = [math.hypot(x, y) for x, y in zip(e['HTT'], e['HTL'])]
fyd_ch = e['fyk'] / e['FS_chumb'] * 0.9                # C10
fyd = e['fyk'] / e['gs']; fcd = e['fck'] / e['gc']
alpha_inc = math.degrees(math.acos(1 / e['sec_beta']))  # O15

S = {}  # saidas calculadas  {celula: valor}
# ---- pesos ----
PfM = (a**2 * L17 + A**2 * La) * e['gamma_c']                       # L29/C40
PP = (a**2 * (e['Gmin'] + e['Lfmin']) + A**2 * La) * e['gamma_c']   # L28/C42
PS = (A**2 * e['Lfmax'] - a**2 * e['Lfmax']) * e['gamma_r']         # L30/C103
S.update(L29=PfM, L28=PP, L30=PS)

# ---- reacoes nos chumbadores (tracao) ----
x0 = L1 / 2 * 100
pos = [(-x0, x0), (0, x0), (x0, x0), (x0, 0), (x0, -x0), (0, -x0), (-x0, -x0), (-x0, 0)]
Sx2 = sum(p[0]**2 for p in pos) * 1e-4; Sy2 = sum(p[1]**2 for p in pos) * 1e-4
S['C66'] = Sx2
Nt = []
for i in range(4):
    Td = e['T'][i] * k
    Ml = e['HTL'][i] * k * Hmax; Mt = e['HTT'][i] * k * Hmax
    R = [(Td - PP) / e['n_furos'] + Mt * x * 0.01 / Sx2 + Ml * y * 0.01 / Sy2 for x, y in pos]
    Nt.append(max(0, max(R)))
    S[f'{"CDEF"[i]}41'] = Td; S[f'{"CDEF"[i]}38'] = Ml; S[f'{"CDEF"[i]}39'] = Mt
for i, c in enumerate('CDEF'): S[f'{c}90'] = Nt[i]

# ---- secao dos chumbadores ----
As_furo = (e['phi_ch'] * 100)**2 / 4 * math.pi * e['barras_por_furo']   # C97
n_nec = [(Nt[i] / fyd_ch) / (math.pi * (e['phi_ch'] * 1000 / 20)**2) for i in range(4)]
S['C94'] = rup(max(n_nec))
for i, c in enumerate('CDEF'):
    S[f'{c}91'] = Nt[i] / fyd_ch
    S[f'{c}98'] = As_furo / (Nt[i] / fyd_ch)                     # FS fchumb
# ---- tensao maxima na rocha (compressao) ----
for i, c in enumerate('CDEF'):
    N = e['C'][i] * k + PfM + PS
    Ml = Hmax * e['HCL'][i] * k; Mt = Hmax * e['HCT'][i] * k
    smax = (N / A**2 + 6 * (Mt + Ml) / A**3) / 1e4
    S[f'{c}105'] = N; S[f'{c}108'] = smax; S[f'{c}109'] = e['sigma_r'] / smax
    S[f'{"HIJK"[i]}109'] = 7.8 / smax
# ---- aderencia graute x rocha ----
for i, c in enumerate('CDEF'):
    ll = Nt[i] / (math.pi * e['D_furo'] * 100 * e['tau_ar'] * 1e-4)   # = C117
    S[f'{c}117'] = ll; S[f'{c}119'] = Lb * 100 / ll
# ---- cone de rocha individual (30 graus) ----
for i, c in enumerate('CDEF'):
    lc = math.sqrt(Nt[i] / (2.1 * e['tau_br'] * 1e-4))
    S[f'{c}124'] = lc; S[f'{c}125'] = Lb * 100 / lc
# ---- grupo de chumbadores ----
SL = (4 * (1.15 * Lb * (L1 + 0.25 * Lb)) + 2.1 * Lb**2) * 1e4
Fr = SL * e['tau_br'] / 1e4; Fru = Fr / e['n_furos']
S['C130'] = SL; S['C131'] = Fr; S['C132'] = Fru
for i, c in enumerate('CDEF'): S[f'{c}133'] = Fru / Nt[i]
# ---- tensao combinada no aco do chumbador ----
for i, c in enumerate('CDEF'):
    s = e['T'][i] * k / (e['n_furos'] * As_furo)
    t = max(HTR[i], HCR[i]) * k / (e['n_furos'] * As_furo)
    s1 = (s + math.sqrt(s**2 + 4 * t**2)) / 2
    S[f'{c}138'] = s; S[f'{c}139'] = t; S[f'{c}140'] = s1; S[f'{c}141'] = fyd_ch / s1
# ---- ancoragem do chumbador no bloco (NBR 6118, fck bloco) e na nata ----
def fbd_(fck): return 2.25 * 1 * 1 * (0.3 * (fck / 10)**(2/3) * 10 * 0.7 / e['gc'])
phi_cm = e['phi_ch'] * 100
for nm, fck, alpha, cel in [('bloco', e['fck'], 0.7, 'N99'), ('nata', e['fck_nata'], 1.0, 'R99')]:
    lb = max(phi_cm / 4 * fyd / fbd_(fck), 25 * phi_cm)
    ascalc = max(Nt) / fyd_ch
    S[cel] = math.ceil(lb * alpha * ascalc / As_furo / 5 - 1e-12) * 5
    S[cel.replace('99', '95')] = lb
# ---- fuste: cisalhamento ----
d_f = (a - e['cob']) * 100
VRd2 = 0.27 * (1 - e['fck'] / 2500) * e['fck'] * a * 100 * d_f / e['gc']
Vsw = rup(2 * (e['phi_estribo'] / 10)**2 * math.pi / 4, 3) / e['s_estribo'] * 0.9 * d_f * e['fyk'] / e['gs']
Vc = 0.6 * 0.7 * 0.3 * 10 * (e['fck'] / 10)**(2/3) / e['gc'] * a * 100 * d_f
S['C189'] = VRd2; S['C192'] = Vsw; S['C193'] = Vc
for i, c in enumerate('CDEF'):
    Vd = max(HTR[i], HCR[i]) * k
    S[f'{c}185'] = Vd; S[f'{c}190'] = VRd2 / Vd; S[f'{c}195'] = (Vc + Vsw) / Vd
# ---- fuste: flexo (esforcos; w do abaco lido com a mesma logica da planilha) ----
lam = 2 * L17 / math.sqrt((a**4 / 12) / a**2)
S['C146'] = lam
def Md_(H, N):
    return H * k * L17 + (a**2 * L17 * e['gamma_c']) * math.tan(math.radians(alpha_inc)) * L17 / 2 + \
        (0 if lam <= 35 else N * k * max(a / 30, 0.02))
tab = {}
for nome, r0, r1 in [('tracao', 269, 294), ('compressao', 311, 336)]:
    us = [ws.cell(r, 3).value for r in range(r0, r1 + 1)]
    ms = [ws.cell(r0 - 2, c).value for c in range(4, 20)]
    rows = [[ws.cell(r, c).value for c in range(4, 20)] for r in range(r0, r1 + 1)]
    tab[nome] = (us, ms, rows)
def vlook(us, rows, u):  # VLOOKUP aproximado
    j = max(i for i, x in enumerate(us) if x <= u + (0 if EXCEL_QUIRK else 1e-12)); return rows[j]
def w_planilha(nome, u, m):
    us, ms, rows = tab[nome]
    # Excel: ROUNDUP(x,2) chega como ROUNDDOWN(x,2)+0,01 em ponto flutuante
    # (0,06+0,01 = 0,06999999999999999), e o HLOOKUP aproximado entao cai na
    # mesma coluna -> sem interpolacao em m. Reproduzido de proposito (EXCEL_QUIRK).
    m0 = rdn(m, 2); m1 = m0 if m0 == m else (m0 + 0.01 if EXCEL_QUIRK else rup(m, 2))
    u0 = rdn(u, 2); u1 = u0 if u0 == u else (u0 + 0.01 if EXCEL_QUIRK else rup(u, 2))
    tol = 0 if EXCEL_QUIRK else 1e-12
    j0 = max(i for i, x in enumerate(ms) if x <= m0 + tol); j1 = max(i for i, x in enumerate(ms) if x <= m1 + tol)
    def lin_m(row):
        return (row[j1] - row[j0]) * (m - m0) / (m1 - m0) + row[j0] if m1 != m0 else row[j0]
    w0 = lin_m(vlook(us, rows, u0)); w1 = lin_m(vlook(us, rows, u1))
    return (w1 - w0) * (u - u0) / (u1 - u0) + w0 if u1 != u0 else w0
fc = 0.85 * fcd
for grupo, Ns, Hs, row in [('compressao', e['C'], HCR, 150), ('tracao', e['T'], HTR, 168)]:
    for i, c in enumerate('CDEF'):
        Nd = Ns[i] * k; Md = Md_(Hs[i], Nd)
        u = Nd / (fc * (a * 100)**2); m = (Md / Nd) * u / a
        w = w_planilha(grupo, u, m) * 1.15
        As = w * fc / fyd * (a * 100)**2
        S[f'{c}{row}'] = Md; S[f'{c}{row+6}'] = u; S[f'{c}{row+7}'] = m
        S[f'{c}{row+8}'] = w; S[f'{c}{row+10}'] = As
# ---- bloco: face superior (tracao) e inferior (compressao) ----
dB = La * 100 - (e['cob'] * 100 + e['phi_bloco'] / 10 + e['phi_bloco'] / 20)   # L22
Mmin = 0.8 * (A * La**3 / 6) * (1.3 * 0.3 * (e['fck'] / 10)**(2/3) * 101971.62129779)
S['L22'] = dB; S['C206'] = Mmin
Asmin_b = 0.15 / 100 * (A * 100 * La * 100)
for i, c in enumerate('CDEF'):
    Md = 3 * Nt[i] * x0 / 100 * k                                    # n=8
    S[f'{c}205'] = Md; S[f'{c}207'] = max(Md, Mmin) / (0.8 * dB / 100 * fyd)
    Fr_inf = round(S[f'{c}108'], 2) * (A * 100)**2 / 2
    Md_inf = Fr_inf * A / 4 * k
    S[f'{c}213'] = Fr_inf; S[f'{c}214'] = Md_inf; S[f'{c}216'] = max(Md_inf, Mmin) / (0.8 * dB / 100 * fyd)
area16 = (e['phi_bloco'] / 10)**2 * math.pi / 4
S['K206'] = rup(max([S[f'{c}207'] for c in 'CDEF'] + [Asmin_b]) / area16) + e['barras_extra_sup']
S['K214'] = rup(max([S[f'{c}216'] for c in 'CDEF'] + [Asmin_b]) / area16)
# ---- quantitativos ----
S['G24'] = A**2 * La + a**2 * (e['Lfmax'] + (e['Gmin'] + e['Gmax']) / 2)
S['G25'] = A**2 * ((e['Lfmin'] + La + e['Lfmax'] + La) / 2)
S['G27'] = S['G25'] - (A**2 * La + a**2 * (e['Lfmin'] + e['Lfmax']) / 2)
S['G28'] = e['n_furos'] * Lb
S['G29'] = 4 * (A * La + a * ((e['Lfmin'] + e['Gmin'] + e['Lfmax'] + e['Gmax']) / 2))
S['C258'] = (La - e['cob']) * 100 + Lb * 100 + 20
S['L11'] = (A - a) / 3

# ---------------- CONFERENCIA ----------------
bad = 0; out = []
for cel, val in S.items():
    ref = v(cel)
    if not isinstance(ref, (int, float)):
        out.append((cel, val, ref, 'SEM REF')); continue
    err = abs(val - ref) / max(1e-9, abs(ref))
    ok = err < 1e-6 or abs(val - ref) < 1e-6
    bad += not ok
    out.append((cel, val, ref, 'ok' if ok else f'DIF {err:.2e}'))
for o in out: print(f'{o[0]:6} calc={o[1]:<22.10g} xlsx={o[2]!s:<22.22} {o[3]}')
print('celulas conferidas:', len(out), 'divergentes:', bad)
json.dump({kk: vv for kk, vv in S.items()}, open(sys.argv[2], 'w'), indent=1)
