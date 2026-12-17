"""Refaz a aba TEMPLATE-S-I (modelo novo, 4 hipóteses, solo por tipo I–IV, placa opcional)."""
import sys, json, math, os, openpyxl
from math import tan, radians as rad, atan, degrees, pi, sqrt
XL, OUT = sys.argv[1], sys.argv[2]
ws = openpyxl.load_workbook(XL, data_only=True)['TEMPLATE-S-I']
v = lambda c: ws[c].value
COLS = 'BCDE'; HC = 'HIJK'
e = dict(solo_tipo=v('B6'), submerso=v('B8'), gamma=v('B9'), phi=v('B10'), c=v('B11'), sigma_adm=v('B12'), tau_cs=v('B13'),
         fck=v('B14'), fyk=v('B15'), gamma_conc=v('B16'), gamma_conc_sub=v('B17'), gamma_aco=v('B18'), gamma_s=v('B19'), gamma_c=v('B20'), cob_cm=v('B21'),
         La=v('E6'), Lb=v('E7'), A=v('E10'), a=v('E14'), L=v('E17'), Gmin=v('E19'), Gmax=v('E20'),
         h_placa=v('N6'), n_placas=v('N11'), coef_geo=v('H11'), coef_estr=v('H12'),
         hipoteses=[dict(nome=v(h+'6'), C=v(h+'7'), HT=v(h+'8'), HL=v(h+'9')) for h in HC],
         fuste=dict(phi_N1_mm=v('I72'), phi_N2_mm=v('I89'), s_N2_cm=v('K89')), base=dict(phi_N4_mm=v('I107'), n_N4=v('G107')),
         fretagem=dict(D_calota_cm=v('B184'), phi_N3_mm=v('I185')))
g = e; A = B = A_ = B_ = g['A']; a = b = g['a']; La = g['La']; Lb = g['Lb']; L = g['L']; Gx = g['Gmax']; Gn = g['Gmin']
hp = g['h_placa']; cg = g['coef_geo']; ce = g['coef_estr']; cob = g['cob_cm']
h = La+Lb; Lf = L-h; Lent = L+hp
Vc = a*b*Lf + La/6*((2*A+a)*B+(2*a+A)*b) + A*B*Lb + b*a*Gx          # E24 (com Gmáx)
PfM = Vc*g['gamma_conc']
gc_pfm = g['gamma_conc_sub'] if g['submerso'] == 'Sim' else g['gamma_conc']
Pfm = (a*b*Lf + La/6*((2*A+a)*B+(2*a+A)*b) + A*B*Lb + b*a*Gn)*gc_pfm  # B23 (com Gmín)
N7 = A_/g['n_placas']; Pplacas = g['n_placas']*hp*N7*A_*g['gamma_conc']
PSs = (L*A*B-(Vc-a*b*Gx))*g['gamma']; PSp = (L*A_*B_-(Vc-a*b*Gx))*g['gamma']; Ptot = PSp+PfM+Pplacas
nq = 2.7**(3.14*tan(rad(g['phi'])))*tan(rad(45+g['phi']/2))**2; nc = (nq-1)/tan(rad(g['phi']))
ng = (2*(nq+1)*tan(rad(g['phi'])) + (nq-1)*tan(rad(1.4*g['phi'])) + 1.5*(nq-1)*tan(rad(g['phi'])))/3
sadm = ((g['c']*nc + g['gamma']*L*nq + 0.5*g['gamma']*B*ng*0.8)/10000)/3
fcd = 0.85*g['fck']/g['gamma_c']; fyd = g['fyk']/g['gamma_s']
r = dict(V_conc_m3=Vc, PfM_kgf=PfM, Pfm_kgf=Pfm, PS_sapata_kgf=PSs, PS_placa_kgf=PSp, Pplacas_kgf=Pplacas, Ptotal_kgf=Ptot,
         Nq=nq, Nc=nc, Ngamma=ng, sigma_adm_teorico=sadm, hip=[])
d_b = h*100-cob-1.5*g['base']['phi_N4_mm']/10
for i, H in enumerate(g['hipoteses']):
    C, HT, HL = H['C'], H['HT'], H['HL']; HR = math.hypot(HT, HL); Cd = round(cg*C)
    sc = (PfM+PSp+Pplacas+Cd)/(A_*B_*10000)
    smt = cg*6*HT*(Lent+Gx)*100/(A_**2*B_*1e6); sml = cg*6*HL*(Lent+Gx)*100/(A_**2*B_*1e6); smax = sc+smt+sml
    P_min = Ptot if i == 0 else 0.0     # C39:E39 usam C27/D27/E27 (vazias): pesos somem nas hipóteses 2–4
    smin = (P_min+Cd)/(A_*100)**2 - 6*cg*(HT+HL)*(Lent*100+Gx*100)/(A_*100)**3
    fs_t = min(sadm/sc, 1.3*sadm/smax); fs_e = min(g['sigma_adm']/sc, 1.3*g['sigma_adm']/smax)
    Mt = cg*HR*(L+Gx); Meq = Pfm*A/2 + C*A/2
    Fest = (C+Pfm+Pplacas+PSp)*tan(rad(g['phi'])); Fh = HR*cg
    # base inferior (Kc/Ks, linha 116)
    q = (PfM+PSs+Cd)/(A*B) + cg*6*HR*(L+Gx)/(A**2*B)
    R = (A+a)/2*(A-a)/2*q; x = 1/3*((A-a)/2*(2*B+b)/(B+b)); Md = ce*R*x
    # punção
    Cd_p = C*ce; d = d_b
    rho = 2*(g['base']['n_N4']*pi*(g['base']['phi_N4_mm']/10)**2/4)/((A*Lb+a*La+2*(A-a)/2*La)*100**2)
    u = 2*d*pi+4*a*100; fcdp = g['fck']/g['gamma_c']; alfa = 1-(g['fck']/10)/250
    trd2 = 0.27*alfa*fcdp; trd1 = 0.13*(1+sqrt(20/d))*(100*rho*g['fck'])**(1/3)*10.1972
    tsd2 = Cd_p/(4*a*100*h*100); tsd1 = Cd_p/(u*h*100)
    # fuste: cisalhamento
    VRd2 = 0.27*(1-(g['fck']/10)/250)*fcd*(a*100)*(a*100-cob-g['fuste']['phi_N2_mm']/20)
    # fretagem
    Ac = (g['fretagem']['D_calota_cm']/100)**2*pi/4; Fr = 0.3*(1-Ac/(a*b))*ce*C
    r['hip'].append(dict(nome=H['nome'], Cd=Cd, sigma_c=sc, sigma_Mtrans=smt, sigma_Mlong=sml, sigma_max=smax, sigma_min=smin,
        FS_comp_teorico=fs_t, FS_comp_empirico=fs_e, Mtomb=Mt, Meq=Meq, FS_tomb=Meq/Mt, F_est=Fest, F_h=Fh, FS_desliz=Fest/Fh,
        q_base=q, Md_base_inf=Md, rho=rho, u_linha_cm=u, tau_rd1=trd1, tau_rd2=trd2, tau_sd1=tsd1, tau_sd2=tsd2,
        FS_puncao_sapata=min(trd2/tsd2, trd1/tsd1), VRd2_fuste=VRd2, FS_VRd2=VRd2/(ce*HR), Fr_fretagem=Fr, As_fretagem=Fr/fyd))
pares = {'Cd': 34, 'sigma_c': 35, 'sigma_Mtrans': 36, 'sigma_Mlong': 37, 'sigma_max': 38, 'sigma_min': 39, 'Mtomb': 56, 'Meq': 57, 'FS_tomb': 58,
         'F_est': 64, 'F_h': 65, 'FS_desliz': 66, 'q_base': 116, 'Md_base_inf': 119, 'rho': 246, 'u_linha_cm': 247, 'tau_rd1': 251, 'tau_rd2': 250,
         'tau_sd1': 253, 'tau_sd2': 252, 'FS_puncao_sapata': 254, 'VRd2_fuste': 90, 'FS_VRd2': 91, 'Fr_fretagem': 187, 'As_fretagem': 188}
outros = {'FS_comp_teorico': 'HIJK17', 'FS_comp_empirico': 'HIJK18'}
n = 0; err = []
def cmp(calc, cel):
    global n
    ref = ws[cel].value
    if not isinstance(ref, (int, float)): return
    n += 1
    if abs(calc-ref) > 1e-6*max(1, abs(ref)): err.append((cel, calc, ref))
for k, row in pares.items():
    for i, c in enumerate(COLS): cmp(r['hip'][i][k], f'{c}{row}')
for k, cs in outros.items():
    for i in range(4): cmp(r['hip'][i][k], cs[i]+cs[4:])
for k, c in [('V_conc_m3', 'E24'), ('PfM_kgf', 'B22'), ('Pfm_kgf', 'B23'), ('PS_sapata_kgf', 'B26'), ('PS_placa_kgf', 'B27'), ('Ptotal_kgf', 'B28'),
             ('Nq', 'B40'), ('Nc', 'B41'), ('Ngamma', 'B42'), ('sigma_adm_teorico', 'B43')]:
    cmp(r[k], c)
print(f'TEMPLATE-S-I: {n} células conferidas, {len(err)} divergências')
for x in err: print('   ', x)
def limpa(o):
    if isinstance(o, float): return round(o, 6)
    if isinstance(o, dict): return {k: limpa(v) for k, v in o.items()}
    if isinstance(o, list): return [limpa(x) for x in o]
    return o
js = dict(id='mastro-template-s-i', fonte=f'2.0/referencia/01-CCCC-SAPATA MASTRO - RXX.xlsx, aba "TEMPLATE-S-I" (cache do Excel; refeito em Python: {n} células, {len(err)} divergências)',
          entrada=limpa(e), esperado=limpa(r), tolerancia={'relativa': 1e-6, 'nota': 'cobrimento = 0 (Parâmetros!B16 vazio); σmín das hipóteses 2–4 sem pesos (defeito C39:E39)'})
json.dump(js, open(os.path.join(OUT, 'mastro-template-s-i.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
