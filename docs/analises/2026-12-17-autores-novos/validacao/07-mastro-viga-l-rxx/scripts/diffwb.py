import sys, openpyxl
from openpyxl.worksheet.formula import ArrayFormula
p1,p2=sys.argv[1],sys.argv[2]; pares=[x.split('|') for x in sys.argv[3:]]
w1=openpyxl.load_workbook(p1); w2=openpyxl.load_workbook(p2); v2=openpyxl.load_workbook(p2,data_only=True); v1=openpyxl.load_workbook(p1,data_only=True)
print('abas antigas:',w1.sheetnames); print('abas novas:',w2.sheetnames)
def cells(ws):
    d={}
    for row in ws.iter_rows():
        for c in row:
            v=c.value
            if v is None: continue
            if isinstance(v,ArrayFormula): v='{'+(v.text or '')+'}'
            d[c.coordinate]=v
    return d
import re
for a,b in pares:
    A=cells(w1[a]);B=cells(w2[b]); print(f"\n######## antigo '{a}'  vs  novo '{b}'  ({len(A)} x {len(B)} células)")
    keys=sorted(set(A)|set(B), key=lambda k:(int(re.sub(r'\D','',k)), len(k), k))
    nd=0
    for k in keys:
        x,y=A.get(k),B.get(k)
        if x!=y:
            nd+=1
            print(f"{k}\tANT: {str(x)[:300]!r} => {v1[a][k].value!r}\n{'':6}\tNOV: {str(y)[:300]!r} => {v2[b][k].value!r}")
    print('total diferenças:',nd)
