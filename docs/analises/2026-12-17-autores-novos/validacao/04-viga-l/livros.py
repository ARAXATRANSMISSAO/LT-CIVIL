import math, json, sys
sys.path.insert(0,'.')
from viga_l import coefs, t, s, c
pi=math.pi
ex=[]; log=[]
def add(id_,fonte,ent,esp,calc,tol):
    def okk(k):
        lim=tol.get(k,tol.get('abs_padrao',0)); rr=tol.get('rel',0)
        return abs(calc[k]-esp[k])<=max(lim,rr*abs(esp[k]))
    ok=all(okk(k) for k in esp if isinstance(esp[k],(int,float)))
    ex.append({"id":id_,"fonte":fonte,"entrada":ent,"esperado":esp,"tolerancia":tol,"calculado_python":{k:round(v,4) for k,v in calc.items()},"confere":ok})
    log.append((id_,ok,{k:(round(calc[k],4),esp[k]) for k in esp}))

# B1 grelha categoria 1 (Fund. p/ LT - Dimens. e Execução, p.85-88)
B=2.40; D=2.20; g=16; coh=20; phi=10; P=3.5
pb=4*B; Re=pb/8; Dc=5*Re; DR=D/Re; k=coefs(phi,180/16,DR)
Q=pb*D*(coh*k['Mc']+g*D*k['Mfg'])+P+B*B*g*D
add("LIVRO-LT-p85-grelha-cat1","Fundações para LT – Dimensionamento e Execução, PDF p.85–88 (grelha 2,40×2,40, solo cat. 1)",
    {"B_m":B,"D_m":D,"gamma_kN_m3":g,"c_kN_m2":coh,"phi_graus":phi,"P_kN":P,"q0":0,"alfa_graus":11.25,"Re":"pb/8"},
    {"Re_m":1.20,"Dc_m":6.00,"D_R":1.83,"f_H":0.87,"Mc":0.56,"Mphi_gamma":0.067,"Mq":0.26,"Qft_kN":492.6},
    {"Re_m":Re,"Dc_m":Dc,"D_R":DR,"f_H":k['fH'],"Mc":k['Mc'],"Mphi_gamma":k['Mfg'],"Mq":k['Mq'],"Qft_kN":Q},
    {"abs_padrao":0.011,"rel":0.035,"obs":"o livro arredonda f/H=0,876 para 0,87 e Mco para 0,69; com isso Mc cai de 0,579 para 0,56 e Qft de 500,3 para 492,6 kN (−1,5 %)"})

# B2 grelha categoria 2 (p.88-91)
B=2.50; D=2.30; g=16; coh=15; phi=25; P=3.8
pb=4*B; Re=pb/(2*pi); Dc=5*Re; DR=D/Re; k=coefs(phi,-phi/4,DR)
Q=pb*D*(coh*k['Mc']+g*D*k['Mfg'])+P+B*B*g*D
add("LIVRO-LT-p88-grelha-cat2","Fundações para LT – Dimensionamento e Execução, PDF p.88–91 (grelha 2,50×2,50, solo cat. 2, α=−φ/4)",
    {"B_m":B,"D_m":D,"gamma_kN_m3":g,"c_kN_m2":coh,"phi_graus":phi,"P_kN":P,"q0":0,"alfa_graus":-6.25,"Re":"pb/(2π) (o livro escreve pb/8, mas o número 1,59 é pb/2π)"},
    {"Re_m":1.59,"Dc_m":7.95,"D_R":1.45,"f_H":0.77,"Mc":0.83,"Mphi_gamma":0.22,"Mq":0.27,"Qft_kN":706.4},
    {"Re_m":Re,"Dc_m":Dc,"D_R":DR,"f_H":k['fH'],"Mc":k['Mc'],"Mphi_gamma":k['Mfg'],"Mq":k['Mq'],"Qft_kN":Q},
    {"abs_padrao":0.011,"Qft_kN":3.0,"Dc_m":0.02})

# B3 sapata categoria 1, D > Dc (p.92-95)  — coeficientes do livro vêm de tabela
Bb=1.30; bf=0.50; D=2.30; g=16; gw=10; gs=g-gw; coh=15; phi=10; q0=20
Dc=5*(Bb/2-bf/2); P=(bf**2*2.30+Bb**2*0.25)*(25-10)
pb=4*Bb; Re=pb/8; k1=coefs(phi,180/16,Dc/Re)
Qb=pb*Dc*(coh*k1['Mc']+gs*Dc*k1['Mfg']+(q0+gs*(D-Dc))*k1['Mq'])+(Bb**2-bf**2)*gs*Dc
pf=4*bf; Rfe=pf/(2*pi); k2=coefs(phi,-phi/8,(D-Dc)/Rfe)
Qf=pf*(D-Dc)*(coh*k2['Mc']+gs*(D-Dc)*k2['Mfg']+q0*k2['Mq'])
add("LIVRO-LT-p92-sapata-cat1-D>Dc","Fundações para LT – Dimensionamento e Execução, PDF p.92–95 (sapata 1,30 / fuste 0,50, submersa, q0=20)",
    {"B_m":Bb,"b_fuste_m":bf,"D_m":D,"gamma_kN_m3":g,"gamma_sub":gs,"c_kN_m2":coh,"phi_graus":phi,"q0_kN_m2":q0,"alfa_base":11.25,"alfa_fuste":-1.25,"D/R da base":"Dc/Re","Re_fuste":"pf/(2π)"},
    {"Dc_m":2.00,"P_kN":15.0,"Dc_Re":3.08,"Mc1":0.50,"Mphi_gamma1":0.06,"Mq1":0.23,"Qbase_kN":154.9,"Mc2":0.92,"Mphi_gamma2":0.09,"Mq2":0.14,"Qfuste_kN":10.1,"Qft_kN":180.0},
    {"Dc_m":Dc,"P_kN":P,"Dc_Re":Dc/Re,"Mc1":k1['Mc'],"Mphi_gamma1":k1['Mfg'],"Mq1":k1['Mq'],"Qbase_kN":Qb,"Mc2":k2['Mc'],"Mphi_gamma2":k2['Mfg'],"Mq2":k2['Mq'],"Qfuste_kN":Qf,"Qft_kN":Qb+Qf+P},
    {"abs_padrao":0.015,"rel":0.02,"obs":"coeficientes do livro lidos das tabelas X.1–X.6; pelas fórmulas Mc1=0,491 (tab. 0,50)"})

# B4 tubulão com base alargada: ruptura localizada da base (p.96-98) — confere M(Rf/R), m
R=0.90; Rf=0.40; D=5.50; g=17; coh=20; phi=25
Mphi=12*pi/(1+6*t(phi)*(pi/4-2/pi)+2*Rf/R*(1+6/pi*t(phi)))-1.6*(1-1.9*Rf/R+0.9*(Rf/R)**2)
e=R-Rf; m=0.75
Qb=(pi*R**2-pi*Rf**2)*m*Mphi*(g*D*t(phi)+coh)
kg=coefs(phi,-phi/4,D/R); Qg=2*pi*R*D*(coh*kg['Mc']+g*D*kg['Mfg'])+97.8+(pi*R**2-pi*Rf**2)*g*D
kf=coefs(phi,-phi/8,D/Rf); Qf=2*pi*Rf*D*(coh*kf['Mc']+g*D*kf['Mfg'])
add("LIVRO-LT-p95-tubulao-base","Fundações para LT – Dimensionamento e Execução, PDF p.95–98 (tubulão Db=1,80, Df=0,80, D=5,50, cat. 2)",
    {"R_m":R,"Rf_m":Rf,"D_m":D,"gamma_kN_m3":g,"c_kN_m2":coh,"phi_graus":phi,"P_kN":97.8},
    {"Mphi_loc":11.7,"m":0.75,"Qbase_loc_kN":1139.6,"Mc_ger":1.03,"Mphi_gamma_ger":0.26,"Qft_generalizada_kN":1685.5,"Qfuste_kN":596.8,"Qft_localizada_kN":1834.2},
    {"Mphi_loc":Mphi,"m":m,"Qbase_loc_kN":Qb,"Mc_ger":kg['Mc'],"Mphi_gamma_ger":kg['Mfg'],"Qft_generalizada_kN":Qg,"Qfuste_kN":Qf,"Qft_localizada_kN":Qb+Qf+97.8},
    {"abs_padrao":0.02,"rel":0.012,"obs":"o livro usa coeficientes de tabela (Mc=1,03, Mφγ=0,26, M=11,7); pelas fórmulas, 1,026, 0,255 e 11,64"})

# B5 tabelas X.11 e X.12 (Mφ placas circulares Rf/R=0 e não circulares)
f0=lambda p: 12*pi/(1+6*t(p)*(pi/4-2/pi))-1.6
fn=lambda p: 4*pi/(1+pi/2*t(p))
add("LIVRO-LT-p362-tabelas-X11-X12","Fundações para LT – Dimensionamento e Execução, PDF p.362–363 (Tab. X.11 Rf/R=0 e Tab. X.12)",
    {"phi_graus":[20,25,30]},
    {"X11_phi20":26.9,"X11_phi25":25.0,"X11_phi30":23.3,"X12_phi20":8.0,"X12_phi25":7.3,"X12_phi30":6.6},
    {"X11_phi20":f0(20),"X11_phi25":f0(25),"X11_phi30":f0(30),"X12_phi20":fn(20),"X12_phi25":fn(25),"X12_phi30":fn(30)},
    {"abs_padrao":0.06})

# B6 Kp de Rankine (Alonso, Exercícios de fundações, Tab. 7.1, δ=0) e expressão 6.13–6.14 (Fund. Torres LT 2004 p.99)
kp=lambda p: t(45+p/2)**2
add("LIVRO-Alonso-p158-Kp","Alonso, Exercícios de Fundações (2ª ed.) PDF p.158, Tab. 7.1 (δ=0); Fundações de Torres de LT (2004) PDF p.99, eq. 6.13–6.14",
    {"phi_graus":[25,30,35]},{"Kp_25":2.46,"Kp_30":3.00,"Kp_35":3.70},{"Kp_25":kp(25),"Kp_30":kp(30),"Kp_35":kp(35)},{"abs_padrao":0.01})

for l in log: print(l)
json.dump(ex,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
