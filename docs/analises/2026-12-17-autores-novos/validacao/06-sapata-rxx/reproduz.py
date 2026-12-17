"""Reproduz os valores da planilha RXX aplicando ao motor só as causas identificadas (prova das causas)."""
import json,math,io,contextlib,importlib.util
M="C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/motor/sapata.py"
spec=importlib.util.spec_from_file_location('m',M);m=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(m)
P=json.load(open('rxx_planilha_valores.json',encoding='utf-8'))
def rel(a,b): return abs(a-b)/max(abs(a),1e-9)
pior={}
def chk(nome,plan,rep):
    for a,b in zip(plan,rep):
        if a is None or isinstance(a,str): continue
        pior[nome]=max(pior.get(nome,0),rel(a,b))
for s in ['I','II','III','IV','V']:
    e=json.load(open(f'entrada_RXX_S-{s}.json',encoding='utf-8')); p=P[s]['planilha']
    m.MATERIAIS=e['materiais']; sl=e['solos'][0]; g=m.geometria(sl)
    A,a,La,Lb,Lf,Gmax=[sl[k] for k in ['A','a','La','Lb','Lf','gmax']]; L=g['L']; gam=sl['gamma']; phi=math.radians(sl['phi'])
    cg,ce=e['coef_geo'],e['coef_estr']; mat=e['materiais']; cob=mat['cob_cm']
    # 1) Terzaghi com Nq = 2,7^(3,14·tanφ)
    nq=2.7**(3.14*math.tan(phi))*math.tan(math.pi/4+phi/2)**2; nc=(nq-1)/math.tan(phi); ng=2*(nq+1)*math.tan(phi)
    sadm=(gam*L*nq*(1+math.tan(phi))+.5*gam*A*ng*.6)/30000
    chk('σadm Terzaghi (Nq≈2,7^3,14tanφ)',[p['sig_adm'][0]],[sadm])
    qrt=m.arrancamento(sl,g)
    tomb=[];pun=[];n1t=[];n1c=[];N3=[];N4=[]
    stub=m.calcular_stub(e['stub_sapata']); tb=math.tan(stub['beta_rad']); ell=Lf+Gmax
    exc=max(a/30,.02)
    for c,t in zip(e['cargas_compressao'],e['cargas_tracao']):
        V=t['vertical_kgf']; hr=math.hypot(t['transversal_kgf'],t['longitudinal_kgf'])
        Mt=(cg*V-g['Pmax'])*A/3+cg*hr*(L+Gmax); tomb.append((qrt*A/3)/Mt)
        # N1: Md + Nd·máx(a/30; 0,02)
        n1t.append(ce*hr*ell+a*a*ell*mat['gamma_concreto']*tb*ell/2+ce*V*exc)
        C=c['vertical_kgf']; hc=math.hypot(c['transversal_kgf'],c['longitudinal_kgf'])
        n1c.append(ce*hc*ell+a*a*ell*mat['gamma_concreto']*tb*ell/2+ce*C*exc)
        # base: h = La+Lb nas duas malhas; kc com a e máx(Md, Mdmín); N3 sem Ps
        h=La+Lb; d=h*100-cob-1.5*10/10
        mdmin=.8*(1.3*.3*(mat['fck_kgf_cm2']/10)**(2/3))*A*h**2/6*101971.62129779
        for tipo,q,hh,lst in [('N3',(V*ce-g['Pmin'])/A**2,max(t['transversal_kgf'],t['longitudinal_kgf']),N3),('N4',(C*ce+g['Pmax']+g['Ps'])/A**2,max(c['transversal_kgf'],c['longitudinal_kgf']),N4)]:
            md=q*A**3/8+hh*(Lf+Gmax); mm=max(md,mdmin); kc=a*100*d*d/(mm*.980665)
            try: ks=m.ks_por_kc(kc)
            except Exception: ks=None
            lst.append(m.arred(ks*mm/d,2) if ks else float('nan'))
    chk('FS tombamento (HRT resultante)',p['FS_tomb'],tomb)
    chk('N1 tração Md (+Td·máx(a/30;0,02))',p['N1t_Md'],n1t); chk('N1 compressão Md (+Cd·máx(a/30;0,02))',p['N1c_Md'],n1c)
    chk('Base N3 As (h=La+Lb, sem Ps, kc c/ a e máx(Md,Mdmín))',p['N3_As'],N3); chk('Base N4 As (kc c/ a, As c/ máx(Md,Mdmín))',p['N4_As'],N4)
    # punção: d de La+Lb, Msd = B275 (com excentricidade acidental), k = 0,6/0,6/0,6/1,6
    d=((La+Lb)*100-cob-1.5*10/10)/100; wp=1.5*a*a+4*a*d+16*d*d+2*math.pi*d*a
    res=.27*(1-mat['fck_kgf_cm2']/2500)*mat['fck_kgf_cm2']/mat['gamma_c']*10000
    fs=[res/(cg*c['vertical_kgf']/(4*a*d)+k*md/(wp*d)) for c,k,md in zip(e['cargas_compressao'],[.6,.6,.6,1.6],n1c)]
    chk('Punção FS (d de La+Lb, Msd c/ exc. acidental, k=1,6 na 4ª)',p['FS_pun'],fs)
    n=math.ceil(max(max(p['N4_As']),p['N4_Asmin'][0])/m.area_barra(10)); chk('Base nº barras (só N4 e As,mín da N4)',[p['arm']['N4_n']],[n])
for k,v in pior.items(): print(f'{v*100:8.4f}%  {k}')
