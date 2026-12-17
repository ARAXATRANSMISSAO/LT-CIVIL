import math
r=math.radians
def coefs(phi,lam,DR):
    # mesmas expressoes de motor/autores/tubulao_sem_base/arrancamento_biarez/calculo.py (sem arredondamentos)
    p=r(phi); a=r(lam); m=-45+phi/2+lam
    aux=math.cos(math.asin(math.sin(p)*math.sin(r(m))))
    fh=math.tan(r(45+phi/2))*(aux-math.sin(p)*math.cos(r(m)))/(aux+math.sin(p)*math.cos(r(m)))
    mc=(-math.tan(a)/math.tan(p)+fh*math.cos(p)*(1+math.tan(a)/math.tan(p)))*(1-math.tan(a)/2*DR)
    mq=mc*math.tan(p)+(1-math.tan(a)/2*DR)*math.tan(a)
    mg=math.sin(p)*math.cos(p+2*a)/(2*math.cos(a)**2)*(1-math.tan(a)/3*DR)
    return mc,mg,mq
print("V01 geral  (phi25, lam=-phi/4, D/R=6.11):", [round(x,3) for x in coefs(25,-25/4,5.5/0.9)], "pub 1.03 0.26 0.33")
print("V01 fuste  (phi25, lam=-phi/8, D/R=13.75):", [round(x,3) for x in coefs(25,-25/8,5.5/0.4)], "pub 0.99 0.25 0.39")
# V01: ruptura generalizada, valores publicados dos coeficientes
g,c,phi,D,R,Rf,P=17,20,25,5.5,0.9,0.4,97.8
Q_ger=2*math.pi*R*D*(c*1.03+g*D*0.26)+P+math.pi*(R**2-Rf**2)*g*D
mc,mg,mq=coefs(25,-25/4,D/R)
Q_ger_prog=2*math.pi*R*D*(c*mc+g*D*mg)+P+math.pi*(R**2-Rf**2)*g*D
print("V01 Qft geral pub 1685.5 ->", round(Q_ger,1), "| com coef. do programa:", round(Q_ger_prog,1))
# V02: ruptura localizada na base
t=math.tan(r(phi)); razao=Rf/R
M=12*math.pi/(1+6*t*(math.pi/4-2/math.pi)+2*razao*(1+6/math.pi*t))-1.6*(1-1.9*razao+.9*razao**2)
print("V02 M (prog) =",round(M,3),"pub 11.7")
Qb=math.pi*(R**2-Rf**2)*0.75*11.7*(g*D*t+c)
Qb_prog=math.pi*(R**2-Rf**2)*0.75*M*(g*D*t+c)
Qf=2*math.pi*Rf*D*(c*0.99+g*D*0.25)
mc2,mg2,mq2=coefs(25,-25/8,D/Rf)
Qf_prog=2*math.pi*Rf*D*(c*mc2+g*D*mg2)
print("V02 Qbase pub 1139.6 ->",round(Qb,1),"prog",round(Qb_prog,1))
print("V02 Qfuste pub 596.8 ->",round(Qf,1),"prog",round(Qf_prog,1))
print("V02 Qft pub 1834.2 ->",round(Qb+Qf+P,1),"prog",round(Qb_prog+Qf_prog+P,1))
# Controle C1: decomposicao do estai
T=10000; th=30
print("C1 V,H =",round(T*math.cos(r(th)),1),round(T*math.sin(r(th)),1))
# Controle C2: Meyerhof-Adams (2004 eq 7.64-7.66) dados ficticios
c,Dd,B5,L5,g,phi,W,G3=10,2.5,0.8,1.5,16,25,30,30  # kN/m2, m, m, m, kN/m3, graus, kN, graus
S,K1=1.30,0.90
Q=2*c*Dd*(B5+L5)+g*Dd**2*(2*S*B5+L5-B5)*K1*math.tan(r(phi))+W
Pu=Q/math.cos(r(G3)); print("C2 Q=",round(Q,2),"P=",round(Pu,2),"Pk=",round(Pu/2.5,2))
# Controle C3: chumbador em rocha (2004 eq 7.59-7.63)
phi_b=25; fyd=435; As=math.pi*phi_b**2/4; Nu=As*fyd/1000  # kN
gf=1.4; Nk=Nu/gf; Nat=100
tbu=2.25*1*1*0.7*0.3*25**(2/3)/1.4  # fbd NBR6118 (eta1=2.25, fck=25) MPa
lb1=phi_b*fyd/(4*tbu); lb=lb1*Nat/Nk
phiB=75; tRA=0.38; lbB=phi_b**2*fyd/(4*phiB*tRA)*Nat/Nk
print("C3 Nu=",round(Nu,1),"kN Nk=",round(Nk,1),"fbd=",round(tbu,3),"lb1=",round(lb1),"mm lb=",round(lb),"mm lbB=",round(lbB),"mm")
# cone 30 graus, vertice na ponta, tau=0.1 MPa, l=lbB
l=lbB/1000; tau=100 # kPa
Rc=tau*math.pi*(l*math.tan(r(30)))*(l/math.cos(r(30)))
print("C3 cone: l=",round(l,3),"m Rcone=",round(Rc,1),"kN")
