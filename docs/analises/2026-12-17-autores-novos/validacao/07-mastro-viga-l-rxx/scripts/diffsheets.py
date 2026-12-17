import sys, openpyxl
from openpyxl.worksheet.formula import ArrayFormula
path=sys.argv[1]; a=sys.argv[2]; bs=sys.argv[3:]
wb=openpyxl.load_workbook(path)
wv=openpyxl.load_workbook(path,data_only=True)
def cells(ws):
    d={}
    for row in ws.iter_rows():
        for c in row:
            v=c.value
            if v is None: continue
            if isinstance(v,ArrayFormula): v='{'+(v.text or '')+'}'
            d[c.coordinate]=v
    return d
A=cells(wb[a])
for b in bs:
    B=cells(wb[b]); print(f"\n######## {a}  vs  {b}")
    keys=sorted(set(A)|set(B), key=lambda k:(int(''.join(ch for ch in k if ch.isdigit())), len(k), k))
    for k in keys:
        x,y=A.get(k),B.get(k)
        if x!=y:
            print(f"{k}\tA: {x!r}\n{'':6}\tB: {y!r}  => {wv[b][k].value!r}")
