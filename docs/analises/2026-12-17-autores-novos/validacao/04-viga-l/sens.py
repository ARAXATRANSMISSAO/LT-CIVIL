import math,sys; sys.path.insert(0,'.')
from viga_l import ler, solo_calc, t, s, c
pi=math.pi
S=[(5,1.00,0.70),(10,1.02,0.76),(15,1.05,0.80),(20,1.12,0.87),(25,1.30,0.90),(30,1.60,0.93),(35,2.25,0.95),(40,3.45,0.96)]
def interp(phi,i):
    for (p0,*a),(p1,*b) in zip(S,S[1:]):
        if p0<=phi<=p1: return a[i]+(b[i]-a[i])*(phi-p0)/(p1-p0)
for sh in ["M2EL (0Aa)","M2EL","M2EL (0Ab)"]:
    g,mat,cargas,cg,ce,pl,gc_,sls,bit,pv,plan,q=ler(sh)
    V,HTT,HLT=cargas; Tr=math.sqrt(V*V+HTT*HTT+HLT*HLT); beta_c=math.degrees(math.acos(V/Tr))
    print(f"== {sh}  beta(geom)={g['beta']:.2f}  beta(cargas)=acos(V/Tr)={beta_c:.2f}")
    for sl in sls:
        o=solo_calc(g,sl,mat,cg,ce,cargas); phi=sl['phi']; gam=sl['gamma']; A,B,L,D,H=o['A'],o['B'],o['L'],o['D'],sl['H']
        Mnc=4*pi/(1+pi/2*t(phi))
        Qloc_nc=B*L*Mnc*(gam*D*t(phi)+sl['c'])+o['Pf']
        fs_loc_nc=Qloc_nc/o['Td']
        fs_min=min(o['FS_ramos']['cat2_are_D<Dc'],o['FS_ramos']['cat2_D>Dc']) if sl['cat']==2 else None
        Kp=o['Kp']; Fp_int=L*A*(gam*Kp*(H-A/2)+2*sl['c']*math.sqrt(Kp)); fs_lat_int=Fp_int/o['HRT_d']
        # Meyerhof-Adams (livro 2004 eq.7.64-7.66): B5=B, L5=L, D=H, W=peso concreto (+ solo-cimento)
        Sf=interp(phi,0); K1=interp(phi,1)
        Qm=2*sl['c']*H*(B+L)+gam*H**2*(2*Sf*B+L-B)*K1*t(phi)+o['Pf']+o['Psc']
        Pm=Qm/c(g['beta'])
        print(f" solo {sl['nome']:3} cat{sl['cat']} {o['condicao']} FSarr={o['FS_arrancamento']:.3f} | cat2 D>Dc c/ M não-circ ({Mnc:.2f} vs {o['Mphi_loc']:.2f}) FS={fs_loc_nc:.3f} | menor dos 2 regimes (cat2)={fs_min if fs_min is None else round(fs_min,3)} | FSlat={o['FS_lateral_rankine']:.3f} integ={fs_lat_int:.3f} | M&A: S={Sf:.3f} K1={K1:.3f} P={Pm:.0f} P/(Tr)={Pm/Tr:.3f} P/(1.1Tr)={Pm/(1.1*Tr):.3f} | FS se cat2 arenoso={o['FS_ramos']['cat2_are_D<Dc']:.3f}")
