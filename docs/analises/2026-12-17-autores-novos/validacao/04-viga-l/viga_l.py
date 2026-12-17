# Refaz em Python as fórmulas das abas de caso da planilha VIGA L (M2EL*) e confere com os valores gravados.
import math, json, sys, warnings; warnings.filterwarnings("ignore")
import openpyxl
SRC=r"C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/2.0/referencia/VIGA L.xlsm"
r=math.radians; t=lambda g: math.tan(r(g)); s=lambda g: math.sin(r(g)); c=lambda g: math.cos(r(g))

def fh(phi,mu):
    sn=s(phi)*s(mu); cn=math.cos(math.asin(sn))
    return math.tan(math.pi/4+r(phi)/2)*(cn-s(phi)*c(mu))/(cn+s(phi)*c(mu))
def coefs(phi,alfa,DR):
    mu=-45+phi/2+alfa; f=fh(phi,mu)
    Mc=(-t(alfa)/t(phi)+f*c(phi)*(1+t(alfa)/t(phi)))*(1-t(alfa)*DR/2)
    Mq=Mc*t(phi)+(1-t(alfa)*DR/2)*t(alfa)
    Mfg=s(phi)*c(phi+2*alfa)/(2*c(alfa)**2)*(1-t(alfa)*DR/3)
    return dict(mu=mu,fH=f,Mc=Mc,Mq=Mq,Mfg=Mfg)

def solo_calc(g,sl,mat,cg,ce,cargas):
    """g: geometria comum; sl: dados do solo e dimensões por solo."""
    a,b,l,cc,dm=g['a'],g['b'],g['l'],g['c'],g['d']
    H,sc=sl['H'],sl['sc']
    A=a+sc; B=b+sc; L=l+2*sc
    Vc=(cc*a+(b-cc)*cc)*l+((a-cc)*(b-cc)/2)*dm
    Vsc=0 if sc==0 else A*B*L-Vc
    Vs=H*L*B-(Vsc+Vc)
    Pf=Vc*(mat['gc']-(1000 if sl['NA']=='sim' else 0)); Psc=Vsc*mat['gsc']; PS=Vs*sl['gamma']
    D=H-cc if sc==0 else H-A/2
    per=2*(B+L)
    Dc=5*per/(8 if sl['cat']==1 else 2*math.pi)
    cond='D > Dc' if D>Dc else ('D = Dc' if D==Dc else 'D < Dc')
    phi,coh,gam,q0=sl['phi'],sl['c'],sl['gamma'],0.0
    V,HTT,HLT=cargas
    Td=V*cg
    out=dict(A=A,B=B,L=L,Vconc=Vc,Vsc=Vsc,Vsolo=Vs,Pf=Pf,Psc=Psc,PS=PS,D=D,Dc=Dc,condicao=cond)
    # categoria 1 (alfa = pi/16 = 11,25°; R = per/8)
    DR1=D/(per/8); k1=coefs(phi,11.25,DR1)
    Q1a=per*D*(coh*k1['Mc']+gam*D*k1['Mfg']+q0*k1['Mq'])+Pf+Psc+PS                   # B52 (D<=Dc)
    # I52 (D>Dc): mesma D/R (não Dc/R), profundidade Dc, sobrecarga γ(D-Dc)
    Q1b=per*Dc*(coh*k1['Mc']+gam*Dc*k1['Mfg']+(q0+gam*max(D-Dc,0))*k1['Mq'])+Pf+Psc+PS
    # categoria 2
    DR2=D/(per/(2*math.pi))
    k2=coefs(phi,-phi/4,DR2)
    Q2arg=per*D*(coh*k2['Mc']+gam*D*k2['Mfg']+q0*k2['Mq'])+Pf+Psc+PS                 # B68
    al=-phi; Mg=s(phi)*c(phi+2*al)/(2*c(al)**2)*(1-t(al)*DR2/3)
    Q2are=per*D*(gam*D*Mg)+Pf+Psc+PS                                               # B83
    Mphi=12*math.pi/(1+6*t(phi)*(math.pi/4-2/math.pi))-1.6                         # I59 (circular, Rf/R=0)
    Q2loc=(B*L)*Mphi*(gam*D*t(phi)+coh)+Pf                                         # I61
    ramos={'cat1_D<=Dc':Q1a/Td,'cat1_D>Dc':Q1b/Td,'cat2_arg_D<Dc':Q2arg/Td,'cat2_are_D<Dc':Q2are/Td,'cat2_D>Dc':Q2loc/Td}
    if sl['cat']==1 and cond in('D < Dc','D = Dc'): ramo='cat1_D<=Dc'
    elif sl['cat']==1: ramo='cat1_D>Dc'
    elif cond=='D < Dc' and sl['tipo']=='argiloso': ramo='cat2_arg_D<Dc'
    elif cond=='D < Dc': ramo='cat2_are_D<Dc'
    elif cond=='D > Dc': ramo='cat2_D>Dc'
    else: ramo=None   # cat 2 com D = Dc: a planilha não cobre (#N/D)
    out.update(Td=Td,ramo=ramo,FS_arrancamento=ramos.get(ramo),FS_ramos=ramos,Mphi_loc=Mphi,
               Q={'cat1_D<=Dc':Q1a,'cat1_D>Dc':Q1b,'cat2_arg_D<Dc':Q2arg,'cat2_are_D<Dc':Q2are,'cat2_D>Dc':Q2loc})
    # empuxo (Rankine) e tensão admissível
    HRT=math.hypot(HTT,HLT)*cg; Kp=t(45+phi/2)**2
    sp1=gam*D*Kp+2*coh*math.sqrt(Kp); sp2=gam*H*Kp+2*coh*math.sqrt(Kp)
    Fp=(sp1+sp2)/2*L*A
    out.update(HRT_d=HRT,Kp=Kp,sp1=sp1,sp2=sp2,Fp=Fp,FS_lateral_rankine=Fp/HRT,
               sigma_lat=HRT/(A*100*L*100),FS_lateral_tensao=sl['sadm']/(HRT/(A*100*L*100)))
    return out

def flex(M,bw,d,fcd,fyd):
    x=1.25*d*(1-math.sqrt(1-M/(0.425*bw*d**2*fcd/100)))
    return x, M/((d-0.4*x)*(fyd/100))

def estrutura(g,mat,cg,ce,cargas,pl,sls,bit):
    V,HTT,HLT=cargas; Tr=math.sqrt(V**2+HTT**2+HLT**2); HRT=math.hypot(HTT,HLT)
    fck,fyk,gc,gs,cob=mat['fck'],mat['fyk'],mat['gamma_c'],mat['gamma_s'],mat['cob']
    Trd=Tr*ce; trd2=(1-(fck/10)/250)*(fck/gc)*0.27; u=4*pl['L']; hnec=Trd/(trd2*u)
    sig=ce*Tr/pl['L']**2; fcd=fck/gc
    Matu=sig*(pl['L']/2)*(pl['L']/4); W=pl['L']*pl['e']**2/6; satu=Matu/W; sres=fyk/gs*0.9
    o=dict(Tr=Tr,Tr_d=Trd,tau_rd2=trd2,h_nec_cm=hnec,FSemb=pl['h_adot']/hnec,sigma_conc=sig,fcd=fcd,FScp_c=fcd/sig,
           M_placa=Matu,W_placa=W,sigma_placa=satu,sigma_resist=sres,FSplaca=sres/satu,
           FSplaca_por_cm=sres/(Matu/(pl['e']**2/6)))
    a,b,l,cc,dm=g['a'],g['b'],g['l'],g['c'],g['d']; fcdr=round(fck/gc); fyd=fyk/gs
    h=cc*100
    As=[]
    for sl in sls:
        p1=ce*V/(l*a)-0.9*(mat['gconc']*cc+sl['gamma']*(sl['H']-cc)); M1=a*((l/2-dm/2)**2/2)*p1
        d1=h-(cob+0.5*bit['N1']/10+bit['N3']/10); x1,As1=flex(M1,b*100,d1,fcdr,fyd)
        p2=ce*HRT/(l*a); M2=b*((l/2-dm/2)**2/2)*p2
        d2=h-(cob+0.5*bit['N1v']/10+bit['N4']/10); x2,As2=flex(M2,a*100,d2,fcdr,fyd)
        As.append(dict(p_aba_h=p1,M_aba_h=M1,As_aba_h=As1,p_aba_v=p2,M_aba_v=M2,As_aba_v=As2))
    p3=ce*V/(l*b); M3=p3*(b-cc)**2/2; d3=h-cob-0.5*bit['N3']/10; x3,As3=flex(M3,l*100,d3,fcdr,fyd)
    p4=ce*HRT/(l*a); M4=p4*(a-cc)**2/2; d4=h-(cob+0.5*bit['N1']/10); x4,As4=flex(M4,l*100,d4,fcdr,fyd)
    Fr=0.3*Tr*ce*(1-pl['L']/(dm*100))
    o.update(As_long=As,As_min_long=b*100*h*0.0015,As_transv_aba_h=As3,As_transv_aba_v=As4,
             As_t_min=0.6*((fck/10)**(2/3))*10/(fyk/10),Fr=Fr,As_fretagem=Fr/fyd)
    return o

def quant(g,sl,pl,X):
    a,b=g['a'],g['b']; beta=g['beta']; y=pl['y']; xinf=pl['xinf']; G=g['G']; can=g['canaleta']
    P19=100*a/2-xinf; Hm=sl['H']; A=a+sl['sc']; B=b+sl['sc']; L=g['l']+2*sl['sc']
    z=Hm-y/100-b/2*t(X)
    LH=(z*t(beta)+P19/100)*s(X)/s(90-beta-X)+z/c(beta)+G
    Gq=(LH-G)*s(beta)-xinf/100
    F=(LH-G+y/100/c(beta))*c(beta)-A
    Hq=Hm+(Gq+b/2)*s(X)
    Esc=Hm*B*L+((b/2)**2+(B-b/2)**2)*s(X)/2*L+((LH-(B-P19/100)/s(beta)-G)*(Hm-(B-P19/100)/t(beta)-y/100+(B-b/2)*t(X))*s(beta)/2)*can
    return dict(LHASTE=LH,G=Gq,F=F,H=Hq,Escavacao=Esc)

def ler(sh):
    wb=openpyxl.load_workbook(SRC,data_only=True); ws=wb[sh]; v=lambda k: ws[k].value
    g=dict(a=v('I7'),b=v('I8'),l=v('I9'),c=v('I10'),d=v('I11'),G=v('I25'),beta=v('I26'),canaleta=v('I27'))
    mat=dict(fck=v('B4'),fyk=v('B5'),gconc=v('B6'),gc=v('B6'),gaco=v('B7'),gamma_s=v('B8'),gamma_c=v('B9'),cob=v('B10'),gsc=v('B21'))
    cargas=(v('E4'),v('E5'),v('E6')); cg,ce=v('E9'),v('E10')
    pl=dict(L=v('P16'),e=v('P17'),y=v('P18'),xinf=v('P20'),h_adot=v('B118'))
    geo_coord=dict(A=v('P6'),B=v('P7'),C=v('P8'),X=v('P9'))
    cols='BCDEF'; icol='IJKLM'; sls=[]
    for i in range(5):
        C,I=cols[i],icol[i]
        sls.append(dict(nome=v(C+'17'),cat=1 if v(C+'18')=='Categoria 1' else 2,tipo=v(C+'19').lower(),NA=('sim' if str(v(C+'20')).lower().startswith('s') else 'nao'),
                        gamma=v(C+'22'),phi=v(C+'23'),c=v(C+'24'),sadm=v(C+'25'),H=v(I+'12'),sc=v(I+'16')))
    bit=dict(N1=v('C159'),N3=v('C230'),N1v=v('C194'),N4=v('C269'))
    pl_vals={k:v(k) for k in ['B119','B125','B134','B116','B114','B123','B132','B291','B292','B225','B264','B226','P10']}
    plan=[]
    for i in range(5):
        C,I=cols[i],icol[i]
        plan.append(dict(Vconc=v(I+'17'),Vsc=v(I+'18'),Vsolo=v(I+'19'),Pf=v(I+'20'),Psc=v(I+'21'),PS=v(I+'22'),D=v(I+'23'),Dc=v(I+'24'),
            condicao=v(I+'28'),FS_arrancamento=v(C+'30'),FS_lateral=v(C+'31'),FS_lateral_rankine=v(C+'101'),FS_lateral_tensao=v(C+'109'),
            ramos={'cat1_D<=Dc':v(C+'53'),'cat1_D>Dc':v(I+'53'),'cat2_arg_D<Dc':v(C+'69'),'cat2_are_D<Dc':v(C+'84'),'cat2_D>Dc':v(I+'62')},
            As_aba_h=v(C+'154'),As_aba_v=v(C+'189')))
    # tabelas de quantitativos: solo -> (linha X=0, coluna inicial)
    pos={0:(30,18),1:(42,18),2:(18,29),3:(30,29),4:(42,29)}
    q=[]
    for i in range(5):
        r0,c0=pos[i]
        q.append({X:dict(LHASTE=ws.cell(r0+k,c0+1).value,G=ws.cell(r0+k,c0+2).value,F=ws.cell(r0+k,c0+4).value,H=ws.cell(r0+k,c0+5).value,
                  Escavacao=ws.cell(r0+k,c0+6).value,Reaterro=ws.cell(r0+k,c0+9).value) for k,X in enumerate([0,5,10,15,20,25])})
    return g,mat,cargas,cg,ce,pl,geo_coord,sls,bit,pl_vals,plan,q

def rel(a,b):
    if isinstance(a,str) or isinstance(b,str) or a is None or b is None: return 0 if a==b else 1
    return abs(a-b)/max(abs(b),1e-9)

if __name__=='__main__':
    exercicios=[]; maxerr=0
    for sh in ["M2EL (0Aa)","M2EL","M2EL (0Ab)"]:
        g,mat,cargas,cg,ce,pl,gc_,sls,bit,pv,plan,q=ler(sh)
        A_,B_,C_,X_=gc_['A'],gc_['B'],gc_['C'],gc_['X']
        beta=math.degrees(math.asin(math.sqrt(C_**2+(B_-X_)**2)/math.sqrt(A_**2+(B_-X_)**2+C_**2)))
        e=estrutura(g,mat,cg,ce,cargas,pl,sls,bit)
        chk=[('beta',beta,pv['P10']),('FSemb',e['FSemb'],pv['B119']),('FScp_c',e['FScp_c'],pv['B125']),('FSplaca',e['FSplaca'],pv['B134']),
             ('As_transv_aba_h',e['As_transv_aba_h'],pv['B225']),('As_transv_aba_v',e['As_transv_aba_v'],pv['B264']),('As_fretagem',e['As_fretagem'],pv['B292']),('As_t_min',e['As_t_min'],pv['B226'])]
        for k,a1,b1 in chk:
            er=rel(a1,b1); maxerr=max(maxerr,er); print(f"{sh:12} estrut {k:16} py={a1:.6g} xl={b1:.6g} err={er:.1e}")
        for i,sl in enumerate(sls):
            o=solo_calc(g,sl,mat,cg,ce,cargas); p=plan[i]
            for k in ['Vconc','Vsc','Vsolo','Pf','Psc','PS','D','Dc','condicao','FS_arrancamento','FS_lateral_rankine','FS_lateral_tensao']:
                er=rel(o[k],p[k]); maxerr=max(maxerr,er)
                if er>1e-9: print("DIF",sh,sl['nome'],k,o[k],p[k])
            for k in o['FS_ramos']:
                er=rel(o['FS_ramos'][k],p['ramos'][k]); maxerr=max(maxerr,er)
                if er>1e-9: print("DIF ramo",sh,sl['nome'],k,o['FS_ramos'][k],p['ramos'][k])
            for k in ['As_aba_h','As_aba_v']:
                er=rel(e['As_long'][i][k],p[k]); maxerr=max(maxerr,er)
                if er>1e-9: print("DIF As",sh,sl['nome'],k,e['As_long'][i][k],p[k])
            qq={}
            for X in (0,25):
                qm=quant(g,sl,pl,X); qm['Reaterro']=qm['Escavacao']-o['Vconc']-o['Vsc']
                for k in qm:
                    er=rel(qm[k],q[i][X][k]); maxerr=max(maxerr,er)
                    if er>1e-9: print("DIF quant",sh,sl['nome'],X,k,qm[k],q[i][X][k])
                qq[f"X={X}"]={k:round(q[i][X][k],4) for k in qm}
            print(f"{sh:12} solo {sl['nome']:3} cat{sl['cat']} {o['condicao']} ramo={o['ramo']:14} FSarr={o['FS_arrancamento']:.4f} (xl {p['FS_arrancamento']:.4f})  FSlat={o['FS_lateral_rankine']:.4f} (xl {p['FS_lateral']:.4f})")
            exercicios.append({"id":f"VL-{sh.replace(' ','').replace('(','-').replace(')','')}-solo{sl['nome']}",
              "fonte":f"VIGA L.xlsm, aba '{sh}', coluna do solo {sl['nome']}",
              "entrada":{"geometria_m":{k:g[k] for k in ['a','b','l','c','d']}|{"H":sl['H'],"solo_cimento":sl['sc'],"G_haste":g['G'],"canaleta":g['canaleta'],"beta_graus":round(g['beta'],4)},
                         "solo":{"categoria":sl['cat'],"tipo":sl['tipo'],"gamma_kgf_m3":sl['gamma'],"phi_graus":sl['phi'],"c_kgf_m2":sl['c'],"sadm_kgf_cm2":sl['sadm'],"NA":sl['NA']},
                         "cargas_kgf":{"V":cargas[0],"HTT":cargas[1],"HLT":cargas[2]},"coef_geotecnico":cg,"coef_estrutural":ce,
                         "materiais":{"gamma_concreto":mat['gc'],"gamma_solo_cimento":mat['gsc'],"fck_kgf_cm2":mat['fck'],"fyk_kgf_cm2":mat['fyk'],"gamma_c":mat['gamma_c'],"gamma_s":mat['gamma_s'],"cobrimento_cm":mat['cob']},
                         "placa_cm":{"L":pl['L'],"e":pl['e'],"y":pl['y'],"xinf":pl['xinf'],"h_adotada":pl['h_adot']}},
              "esperado":{"Vconc_m3":round(p['Vconc'],5),"Vsc_m3":round(p['Vsc'],5),"Vsolo_m3":round(p['Vsolo'],5),"Pf_kgf":round(p['Pf'],3),"Psc_kgf":round(p['Psc'],3),"PS_kgf":round(p['PS'],3),
                          "D_m":round(p['D'],5),"Dc_m":round(p['Dc'],5),"condicao":p['condicao'],"ramo_grenoble":o['ramo'],"Td_kgf":round(o['Td'],3),
                          "Qft_kgf":round(o['Q'][o['ramo']],2),"FS_arrancamento":round(p['FS_arrancamento'],5),
                          "FS_ramos":{k:round(v,5) for k,v in p['ramos'].items()},
                          "FS_lateral_rankine":round(p['FS_lateral_rankine'],5),"FS_lateral_tensao_adm":round(p['FS_lateral_tensao'],5),
                          "As_long_aba_horizontal_cm2":round(p['As_aba_h'],5),"As_long_aba_vertical_cm2":round(p['As_aba_v'],5),
                          "quantitativos":qq,
                          "estrutural_por_aba":{"FSemb":round(pv['B119'],5),"FScp_c":round(pv['B125'],5),"FSplaca":round(pv['B134'],5),
                                                "As_transv_aba_h_cm2":round(pv['B225'],5),"As_transv_aba_v_cm2":round(pv['B264'],5),"As_fretagem_cm2":round(pv['B292'],5)}},
              "tolerancia":{"relativa":1e-6,"observacao":("refeito em Python (viga_l.py); confere com a planilha em todas as grandezas" if not (sh=="M2EL (0Ab)" and i==0) else "refeito em Python; confere, EXCETO quantitativos do solo I nesta aba: a tabela usa a fórmula antiga de LHASTE/G (ver relatório), valores esperados = os da planilha")}})
    print("ERRO RELATIVO MAXIMO",maxerr)
    json.dump(exercicios,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
