"""Refaz as abas de caso da planilha 01-CCCC-SAPATA MASTRO - RXX.xlsx e gera JSON de exercícios.
Uso: py -3.13 -I mastro.py <xlsx> <pasta_saida>"""
import sys, json, math, os, openpyxl
from math import tan, radians as rad, atan, degrees, pi, sqrt
XL, OUT = sys.argv[1], sys.argv[2]
wv = openpyxl.load_workbook(XL, data_only=True)
COLS = 'BCDE'; HC = 'HIJK'

def nq_nc_ng(phi):
    nq = 2.7**(3.14*tan(rad(phi)))*tan(rad(45+phi/2))**2
    nc = (nq-1)/tan(rad(phi))
    ng = (2*(nq+1)*tan(rad(phi)) + (nq-1)*tan(rad(1.4*phi)) + 1.5*(nq-1)*tan(rad(phi)))/3
    return nq, nc, ng

def biarez(phi, c, gam, A, Lf_, Pf, Ps):
    """Seção 2 das abas: Biarez, 3 modelos. Lf_=L'f. Devolve Qft (a), (b), (c)."""
    r = 2*3.14*Lf_/(4*A)
    out = {}
    def fH(lam_deg):
        m = -45 + phi/2 + lam_deg
        om = degrees(math.asin(math.sin(rad(phi))*math.sin(rad(m))))
        return tan(rad(45)+rad(phi)/2)*((math.cos(rad(om)) - math.sin(rad(phi))*math.cos(rad(m)))/(math.cos(rad(om)) + math.sin(rad(phi))*math.cos(rad(m))))
    # a) submerso: lambda = atan(0,2) (rad)
    la = atan(0.2)
    fh = fH(degrees(la))
    mfg = (math.sin(rad(phi))*math.cos(rad(phi)+2*la))/(2*math.cos(la)**2)*(1-tan(la)*r/3)
    mc = (-(tan(la)/tan(rad(phi))) + fh*math.cos(rad(phi))*(1+tan(la)/tan(rad(phi))))*(1-0.5*tan(la)*r)
    out['Qft_a'] = round(4*A*Lf_*(c*mc + Lf_*gam*mfg) + Pf + Ps)
    # b) coesivo: lambda = -phi/4 (graus) -- note: Qft sem PfM (F55)
    lb = -phi/4; fh = fH(lb)
    mfg = (math.sin(rad(phi))*math.cos(rad(phi)+2*rad(lb)))/(2*math.cos(rad(lb))**2)*(1-tan(rad(lb))*r/3)
    mc = (-(tan(rad(lb))/tan(rad(phi))) + fh*math.cos(rad(phi))*(1+tan(rad(lb))/tan(rad(phi))))*(1-0.5*tan(rad(lb))*r)
    out['Qft_b_sem_PfM'] = round(4*A*Lf_*(c*mc + Lf_*gam*mfg) + Ps)
    out['Qft_b_com_PfM'] = out['Qft_b_sem_PfM'] + Pf
    # c) não coesivo: lambda = -phi
    lc = -phi
    mg = -(1/2)*(tan(rad(lc))*(1-(tan(rad(lc))*r)/3))
    out['Qft_c'] = 4*A*Lf_**2*gam*mg + Pf + Ps
    return out

# ---------------------------------------------------------------- abas "(2)": PLACA / SOLO-CIMENTO, 4 hipóteses
def caso_2(ws):
    v = lambda c: ws[c].value
    e = dict(gamma=v('B6'), phi=v('B7'), c=v('B8'), sigma_adm=v('B9'), tau_cs=v('B10'), fck=v('B11'), fyk=v('B12'),
             gamma_conc=v('B13'), gamma_aco=v('B14'), gamma_s=v('B15'), gamma_c=v('B16'), cob_cm=v('B17'),
             La=v('E6'), Lb=v('E7'), Lf=v('E9'), Gmax=v('E12'), Gmin=v('E19'), A=v('E13'), B=v('E14'), A_linha=v('E15'), B_linha=v('E16'),
             a=v('E17'), b=v('E18'), h_placa=v('N6'), coef_geo=v('H11'), coef_estr=v('H12'),
             hipoteses=[dict(nome=v(h+'6'), C=v(h+'7'), HT=v(h+'8'), HL=v(h+'9')) for h in HC],
             omega_abaco=[v(c+'76') for c in COLS], q_sup_base=[v(c+'88') for c in COLS],
             placa_momento_x_coef_geo=('*H11' in (openpyxl.load_workbook(XL)[ws.title]['B123'].value)))
    g = e; La, Lb, Lf, Gx, Gn = g['La'], g['Lb'], g['Lf'], g['Gmax'], g['Gmin']
    A, B, A_, B_, a, b = g['A'], g['B'], g['A_linha'], g['B_linha'], g['a'], g['b']
    h = La+Lb; L = Lf+Lb+La; Lf_ = Lf+La/2
    V = a*b*Lf + La/6*((2*A+a)*B+(2*a+A)*b) + A*B*Lb + b*a*Gn   # E23 (usa Gmin)
    PfM = V*g['gamma_conc']; N7 = A_/2; N9 = g['h_placa']*N7*A_*g['gamma_conc']; Pplacas = 2*N9
    PS = (L*A*B - V)*g['gamma']; PfM_PS = PS+PfM
    SC = 0 if g['h_placa'] > 0 else ((B_-B)/2 if A < A_ else 0)
    nq, nc, ng = nq_nc_ng(g['phi'])
    cg, ce = g['coef_geo'], g['coef_estr']
    r = {'V_conc_m3': V, 'PfM_kgf': PfM, 'PS_kgf': PS, 'Pplacas_kgf': Pplacas, 'SC_m': SC, 'Nq': nq, 'Nc': nc, 'Ngamma': ng, 'hip': []}
    fcd = 0.85*g['fck']/g['gamma_c']; fyd = g['fyk']/g['gamma_s']
    for i, hp in enumerate(g['hipoteses']):
        C, HT, HL = hp['C'], hp['HT'], hp['HL']; HR = math.hypot(HT, HL)
        Cd = round(cg*C)
        sc = (PfM+PS+Pplacas+Cd)/(A_*B_*10000)
        smt = cg*6*HT*(L+Gx)*100/(A_**2*B_*1e6); sml = cg*6*HL*(L+Gx)*100/(A_**2*B_*1e6)
        smax = sc+smt+sml
        smin = (PfM_PS+Cd)/(A_*100)**2 - 6*cg*(HT+HL)*(L*100+Gx*100)/(A_*100)**3
        Bterz = B_ if i == 3 else B          # E38 usa E16 (B') na 4ª coluna
        sadm = ((g['c']*nc + g['gamma']*L*nq + 0.5*g['gamma']*Bterz*ng*0.8)/10000)/3
        fs_t = sadm/smax; fs_e = 1.3*g['sigma_adm']/smax
        Mt = cg*HR*(L+Gx); Aeq = A_ if i == 3 else A   # E61 usa E15 (A') na 4ª coluna
        Meq = PfM*Aeq/2 + C*Aeq/2; fs_tomb = Meq/Mt
        # fuste
        Cd2 = C*ce; Md = ce*HR*(Lf+Gx); ecc = Md/Cd2; nu = Cd2/(fcd*a*100*b*100); mu = nu*ecc/(b if i == 0 else a)
        As_f = (g['omega_abaco'][0 if i == 1 else i])*(fcd/fyd)*(a*100)**2   # C78 usa B77
        As_f_min = a*100*b*100*0.004
        # base, armadura superior (q digitado = 0)
        q = g['q_sup_base'][i]; Md_s = ce*((q*A/2*B)*(A/4) + HR*(Lf+Gx)/2)
        d = h*100-g['cob_cm']; bb = B*100
        x = 1.25*d*(1-sqrt(1-(Md_s*100)/(0.425*fcd*bb*d*d))); As_s = Md_s*100/(fyd*(d-0.4*x))
        # base, armadura inferior
        AA, BB = (A_, B_) if i == 3 else (A, B)     # E102 usa E15/E16
        Fd = (3*smax/4+smin/4)*AA*100/2*BB*100
        xl = (((smin+(smax-smin)/2)*A*100/2)*(A/4)+((smax-(smax-smin)/2)/2*A*100/2)*(2*A/6))/(((smin+(smax-smin)/2)*A*100/2)+((smax-(smax-smin)/2)/2*A*100/2))
        Md_i = xl*Fd
        x2 = 1.25*d*(1-sqrt(1-(Md_i*100)/(0.425*fcd*bb*d*d))); As_i = Md_i*100/(fyd*(d-0.4*x2))
        As_i_min = 0.0015*h*100*A*100
        # placa
        hp_cm = g['h_placa']*100; l = (A_/2-A/2)*100
        Mp = (l*N7*100)*smax*(l/2)*(cg if g['placa_momento_x_coef_geo'] else 1)
        As_p = Mp/(0.8*(hp_cm-5)*fyd) if hp_cm else None
        r['hip'].append(dict(nome=hp['nome'], Cd=Cd, sigma_c=sc, sigma_Mtrans=smt, sigma_Mlong=sml, sigma_max=smax, sigma_min=smin,
                             sigma_adm_teorico=sadm, FS_comp_teorico=fs_t, FS_comp_empirico=fs_e,
                             Mtomb=Mt, Meq=Meq, FS_tomb=fs_tomb, Md_fuste=Md, nu=nu, mu=mu, As_fuste=As_f, As_fuste_min=As_f_min,
                             Md_base_sup=Md_s, As_base_sup=As_s, Fd_base_inf=Fd, x_braco=xl, Md_base_inf=Md_i, As_base_inf=As_i, As_base_min=As_i_min,
                             l_placa_cm=l, M_placa=Mp, As_placa=As_p))
    # biarez (sem T: célula #REF!)
    r['biarez'] = biarez(g['phi'], g['c'], g['gamma'], A, Lf_, PfM, PS); r['biarez'].pop('Qft_b_com_PfM')
    # punção (só a 1ª hipótese)
    fcd_p = g['fck']/g['gamma_c']; alfa = 1-(g['fck']/10)/250; srd = 0.27*alfa*fcd_p
    C1 = g['hipoteses'][0]['C']
    r['puncao_sapata'] = dict(Sd=C1*ce/(4*a*100*h*100), Srd=srd)
    r['puncao_placa'] = dict(Sd=((C1+PS+PfM)*ce/(4*A*100*hp_cm)) if hp_cm else None, Srd=srd)
    r['placa_icamento_As'] = N9*ce/4*3/fyd
    return e, r

celulas_2 = {  # (chave em r['hip'][i], linha)
    'Cd': 29, 'sigma_c': 30, 'sigma_Mtrans': 31, 'sigma_Mlong': 32, 'sigma_max': 33, 'sigma_min': 34, 'sigma_adm_teorico': 38,
    'FS_comp_teorico': 39, 'FS_comp_empirico': 41, 'Mtomb': 60, 'Meq': 62, 'FS_tomb': 63, 'Md_fuste': 70, 'nu': 74, 'mu': 75,
    'As_fuste': 78, 'As_fuste_min': 79, 'Md_base_sup': 89, 'Fd_base_inf': 102, 'x_braco': 103, 'Md_base_inf': 104, 'As_base_inf': 110,
    'As_base_min': 111, 'M_placa': 123, 'As_placa': 125}
celulas_2_B = {'As_base_sup': 'B95'}

def conferir_2(ws, r):
    erros = []; n = 0
    def cmp(calc, cel):
        nonlocal n
        ref = ws[cel].value
        if not isinstance(ref, (int, float)) or calc is None: return
        n += 1
        if abs(calc-ref) > 1e-6*max(1, abs(ref)): erros.append((cel, calc, ref))
    for k, row in celulas_2.items():
        for i, c in enumerate(COLS): cmp(r['hip'][i][k], f'{c}{row}')
    cmp(r['hip'][0]['As_base_sup'], 'B95')
    for k, c in [('V_conc_m3', 'E23'), ('PfM_kgf', 'B19'), ('PS_kgf', 'B21'), ('Pplacas_kgf', 'B20'), ('SC_m', 'E22'), ('Nq', 'B35'), ('Nc', 'B36'), ('Ngamma', 'B37')]:
        cmp(r[k], c)
    cmp(r['biarez']['Qft_a'], 'B55'); cmp(r['biarez']['Qft_b_sem_PfM'], 'F55'); cmp(r['biarez']['Qft_c'], 'J55')
    cmp(r['puncao_sapata']['Sd'], 'B139'); cmp(r['puncao_sapata']['Srd'], 'B142'); cmp(r['puncao_placa']['Sd'], 'B147')
    cmp(r['placa_icamento_As'], 'B133')
    return n, erros

# ---------------------------------------------------------------- abas SAPATA IIIa / IIIb (placa + solo-cimento, 1 carga)
def caso_III(ws):
    v = lambda c: ws[c].value
    e = dict(gamma=v('B6'), phi=v('B7'), c=v('B8'), sigma_adm=v('B9'), tau_cs=v('B10'), fck=v('B11'), fyk=v('B12'),
             gamma_conc=v('B13'), gamma_aco=v('B14'), gamma_s=v('B15'), gamma_c=v('B16'), cob_cm=v('B17'),
             La=v('E6'), Lb=v('E7'), Lf=v('E9'), Gmax=v('E12'), Gmin=v('E17'), A=v('E13'), B=v('E14'), A_placa=v('F13'),
             a=v('E15'), b=v('E16'), SC=v('E20'), h_placa=v('K6'), coef_geo=v('H14'), coef_estr=v('H15'),
             C=v('H6'), HT=v('H7'), HL=v('H8'), T=v('H10'), HTT=v('H11'), HLT=v('H12'),
             hipoteses_fuste=[dict(nome=v('J'+str(r)), V=v('K'+str(r)), HT=v('L'+str(r)), HL=v('M'+str(r))) for r in (14, 15, 16)],
             omega_abaco_T=v('B68'))
    g = e; La, Lb, Lf, Gx, Gn = g['La'], g['Lb'], g['Lf'], g['Gmax'], g['Gmin']
    A, B, Ap, a, b = g['A'], g['B'], g['A_placa'], g['a'], g['b']
    h = La+Lb; L = Lf+Lb+La; Lf_ = Lf+La/2
    cg, ce = g['coef_geo'], g['coef_estr']
    V = a*b*Lf + La/6*((2*A+a)*B+(2*a+A)*b) + A*B*Lb + b*a*Gn
    PfM = V*g['gamma_conc']; K7 = Ap/2; K8 = Ap; K9 = g['h_placa']*K7*K8*g['gamma_conc']; Pplacas = 2*K9
    PS = (L*A*B - V)*g['gamma']
    nq, nc, ng = nq_nc_ng(g['phi'])
    Cd = round(cg*g['C']); HR = math.hypot(g['HT'], g['HL'])
    sc = (PfM+PS+Pplacas+Cd)/(Ap*Ap*10000)
    smt = cg*6*g['HT']*(L+Gx)*100/(Ap**2*Ap*1e6); sml = cg*6*g['HL']*(L+Gx)*100/(Ap**2*Ap*1e6)
    smax = sc+smt+sml
    smin = (PfM+Cd)/(A*100)**2 - 6*cg*(g['HT']+g['HL'])*(L*100+Gx*100)/(A*100)**3
    sadm = ((g['c']*nc + g['gamma']*L*nq + 0.5*g['gamma']*B*ng*0.8)/10000)/3
    r = dict(V_conc_m3=V, PfM_kgf=PfM, PS_kgf=PS, Pplacas_kgf=Pplacas, Cd=Cd, sigma_c=sc, sigma_Mtrans=smt, sigma_Mlong=sml,
             sigma_max=smax, sigma_min=smin, Nq=nq, Nc=nc, Ngamma=ng, sigma_adm_teorico=sadm,
             FS_comp_teorico=sadm/smax, FS_comp_empirico_sem_1_3=g['sigma_adm']/smax)
    r['biarez'] = biarez(g['phi'], g['c'], g['gamma'], A, Lf_, PfM, PS); r['biarez'].pop('Qft_b_sem_PfM')
    h3 = g['hipoteses_fuste'][2]; HR3 = math.hypot(h3['HT'], h3['HL'])
    Mt = cg*HR3*(L+Gx); Meq = PfM*A/2 - h3['V']*A/2
    r.update(tomb_hipotese=h3['nome'], Mtomb=Mt, Meq=Meq, FS_tomb=Meq/Mt)
    fcd = 0.85*g['fck']/g['gamma_c']; fyd = g['fyk']/g['gamma_s']
    # base sup: q=(T+PfM)/(A·B), largura = a (!), As/m × A/a
    q = (g['T']+PfM)/(A*B); Md_s = ce*((q*A/2*a)*(A/4) + HR*(Lf+Gx)/2); d = h*100-g['cob_cm']; bb = a*100
    x = 1.25*d*(1-sqrt(1-(Md_s*100)/(0.425*fcd*bb*d*d))); As_m = Md_s*100/(fyd*(d-0.4*x))
    r.update(q_sup=q, Md_base_sup=Md_s, As_base_sup=As_m*(A/a))
    qi = (g['C']+PfM+PS)/(A*B); Md_i = ce*((qi*A/2*a)*(A/4) + g['HT']*(Lf+Gx)/2)
    x = 1.25*d*(1-sqrt(1-(Md_i*100)/(0.425*fcd*bb*d*d))); As_mi = Md_i*100/(fyd*(d-0.4*x))
    Tb = ((g['C']+PfM+PS)/2)*(A-b)/(2*h); 
    r.update(q_inf=qi, Md_base_inf=Md_i, As_base_inf=As_mi*(A/a), T_bielas=Tb, As_bielas=ce*Tb/fyd, As_base_min=0.0015*h*100*A*100)
    l = (Ap/2-A/2)*100; Mp = l*K7*100*smax*(l/2)*cg; Asp = Mp/(0.8*(g['h_placa']*100-5)*fyd)
    r.update(l_placa_cm=l, M_placa=Mp, As_placa=Asp, As_placa_min=K7*100*g['h_placa']*100*0.0015)
    fcd_p = g['fck']/g['gamma_c']; srd = 0.27*(1-(g['fck']/10)/250)*fcd_p
    r['puncao_sapata'] = dict(Sd=g['C']*ce/(4*a*100*h*100), Srd=srd)
    r['puncao_placa'] = dict(Sd=(g['C']+PS+PfM)*ce/(4*A*100*g['h_placa']*100), Srd=srd)
    return e, r

def conferir_III(ws, r):
    erros = []; n = 0
    pares = [('V_conc_m3', 'E21'), ('PfM_kgf', 'B19'), ('PS_kgf', 'B21'), ('Pplacas_kgf', 'B20'), ('Cd', 'B25'), ('sigma_c', 'B26'),
             ('sigma_Mtrans', 'B27'), ('sigma_Mlong', 'B28'), ('sigma_max', 'B29'), ('sigma_min', 'B30'), ('Nq', 'B31'), ('Nc', 'B32'),
             ('Ngamma', 'B33'), ('sigma_adm_teorico', 'B34'), ('FS_comp_teorico', 'B35'), ('FS_comp_empirico_sem_1_3', 'D29'),
             ('Mtomb', 'B51'), ('Meq', 'B54'), ('FS_tomb', 'B55'), ('q_sup', 'B78'), ('Md_base_sup', 'B79'), ('As_base_sup', 'B86'),
             ('q_inf', 'B91'), ('Md_base_inf', 'B92'), ('As_base_inf', 'B99'), ('T_bielas', 'B104'), ('As_bielas', 'B106'), ('As_base_min', 'B100'),
             ('l_placa_cm', 'B114'), ('M_placa', 'B116'), ('As_placa', 'B118'), ('As_placa_min', 'B119')]
    for k, c in pares:
        ref = ws[c].value
        if not isinstance(ref, (int, float)): continue
        n += 1
        if abs(r[k]-ref) > 1e-6*max(1, abs(ref)): erros.append((c, r[k], ref))
    for k, c in [('Qft_a', 'B47'), ('Qft_b_com_PfM', 'F47'), ('Qft_c', 'J47')]:
        n += 1; ref = ws[c].value
        if abs(r['biarez'][k]-ref) > 1e-6*max(1, abs(ref)): erros.append((c, r['biarez'][k], ref))
    for k, c in [(('puncao_sapata', 'Sd'), 'B132'), (('puncao_placa', 'Sd'), 'B140'), (('puncao_sapata', 'Srd'), 'B135')]:
        n += 1; ref = ws[c].value; val = r[k[0]][k[1]]
        if abs(val-ref) > 1e-6*max(1, abs(ref)): erros.append((c, val, ref))
    return n, erros

def limpa(o):
    if isinstance(o, float): return round(o, 6)
    if isinstance(o, dict): return {k: limpa(v) for k, v in o.items() if not k.startswith('_')}
    if isinstance(o, list): return [limpa(x) for x in o]
    return o

os.makedirs(OUT, exist_ok=True)
for nome in ['II-PLACA  (2)', 'III-PLACA  (2)', 'II-SOLO-CIMENTO  (2)', 'III-SOLO-CIMENTO  (2)', 'SAPATA IIIa', 'SAPATA IIIb']:
    ws = wv[nome]
    if '(2)' in nome:
        e, r = caso_2(ws); n, err = conferir_2(ws, r)
    else:
        e, r = caso_III(ws); n, err = conferir_III(ws, r)
    print(f'{nome}: {n} células conferidas, {len(err)} divergências')
    for x in err: print('   ', x)
    ident = 'mastro-' + nome.replace('  (2)', '').replace(' ', '-').lower()
    js = dict(id=ident, fonte=f'2.0/referencia/01-CCCC-SAPATA MASTRO - RXX.xlsx, aba "{nome}" (valores em cache do Excel; refeito em Python: {n} células, {len(err)} divergências)',
              entrada=limpa(e), esperado=limpa(r), tolerancia={'relativa': 1e-6, 'nota': 'Excel reproduzido literalmente, inclusive os defeitos de referência (ver relatório)'})
    with open(os.path.join(OUT, ident + '.json'), 'w', encoding='utf-8') as f: json.dump(js, f, ensure_ascii=False, indent=1)
