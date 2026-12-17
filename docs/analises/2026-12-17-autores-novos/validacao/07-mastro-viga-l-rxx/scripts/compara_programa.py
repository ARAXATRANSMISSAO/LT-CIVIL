import math, sys
src=sys.argv[1]; ns={}; exec(open(src,encoding='utf-8').read(), ns)
from math import tan, radians as rad
def mastro(phi,c,g,L,B):
    nq=2.7**(3.14*tan(rad(phi)))*tan(rad(45+phi/2))**2; nc=(nq-1)/tan(rad(phi))
    ng=(2*(nq+1)*tan(rad(phi))+(nq-1)*tan(rad(1.4*phi))+1.5*(nq-1)*tan(rad(phi)))/3
    return ((c*nc+g*L*nq+0.5*g*B*ng*0.8)/10000)/3, nq, nc, ng
for nome,phi,c,g,L,B in [('II-(2)',27,500,1600,1.4,1.6),('III-(2)',15,0,1000,1.4,1.6),('IIIa',15,900,1000,1.5,1.6),('IIIb',19,700,1000,1.5,1.6),('TEMPLATE solo I',29,2000,1700,1.2,1.1)]:
    sm,nq,nc,ng=mastro(phi,c,g,L,B)
    sp=ns['sapata_sigma_adm_terzaghi'](math.radians(phi),c,g,L,B); f=ns['sapata_fatores_terzaghi'](math.radians(phi))
    print(f"{nome:16} planilha σadm={sm:.4f} (Nq {nq:.2f} Nc {nc:.2f} Nγ {ng:.2f}) | programa σadm={sp:.4f} (Nq {f['Nq']:.2f} Nc {f['Nc']:.2f} Nγ {f['Ngamma']:.2f}) | razão prog/plan={sp/sm:.2f}")
