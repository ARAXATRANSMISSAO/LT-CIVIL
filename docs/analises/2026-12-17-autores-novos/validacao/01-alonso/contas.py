import math
st=lambda v:sum(v)/len(v)
print("== E1 cap4 ex7")
spt={1:2,2:16,3:14,4:13,5:15,6:15,7:14,8:14,9:18,10:23}
P=12*10*4*4; print("P",P)
s=15/50; A=P/(s*1000); B=math.sqrt(A); print("sig",s,"A",A,"B",B,"2B",2*B,"fundo",2+2*B)
for nome,ks in [("3..7",range(3,8)),("2..7",range(2,8)),("3..7 (z<=2+2B)",[k for k in spt if 2<k<=2+2*B]),("2..9",range(2,10))]:
    m=st([spt[k] for k in ks]); print(nome,round(m,3),"sig MPa",round(m/50,4))
print("== E2 cap5 prop1b"); s=8*0.015+5/50; print(s, 2000/200, 8000/200, 2000/(s*1000),8000/(s*1000))
print("== E3 cap5 prop6b"); print(9*0.015+15/50)
print("== E4 cap5 prop6a tubulao")
spt2={1:2,2:3,3:3,4:4,5:6,6:3,7:4,8:6,9:5,10:13,11:12,12:18,13:16,14:14,15:15,16:16,17:17}
for sig in (0.4,0.5):
    Ab=3500/(sig*1000); D=math.sqrt(4*Ab/math.pi); f=10+2*D
    for lab,ks in [("11..",[k for k in spt2 if 10<k<=f]),("10..",[k for k in spt2 if 10<=k<=f])]:
        m=st([spt2[k] for k in ks]); print(sig,"D",round(D,3),"fundo",round(f,2),lab,ks,round(m,3),"N/30",round(m/30,3))
print("== E5 cap5 ex5", 15/50, 21/50, 2000/300)
print("== E6 cap1 ex18")
N,M,ss=1200,200,300
for a in (3.5,4.0):
    A=a*1; e=M/N; smax=N/A*(1+6*e/a); smin=N/A*(1-6*e/a); print(a,"e",e,"a/6",a/6,"smax",round(smax,1),"1.3ss",1.3*ss,"smin",round(smin,1),"med",round((smax+smin)/2,1))
    e=0.17; smax=N/A*(1+6*e/a); smin=N/A*(1-6*e/a); print("  e=0.17 smax",round(smax,1),"smin",round(smin,1))
print("== E7 cap2 ex1", math.sqrt(4*1700/(math.pi*600)), math.sqrt(4*1700/(math.pi*5000)))
print("== E8 cap5 ex1c", math.sqrt(4*1600/(math.pi*400)), math.sqrt(4*1700/(math.pi*400)))
print("kgf/cm2 por golpe: sapata",10.19716/50,"tubulao",10.19716/30)
