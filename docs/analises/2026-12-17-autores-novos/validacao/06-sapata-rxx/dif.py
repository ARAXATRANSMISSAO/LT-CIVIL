import openpyxl,re,sys,warnings
warnings.filterwarnings('ignore')
from openpyxl.worksheet.formula import ArrayFormula
R="C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/2.0/referencia/"
def load(f,sh):
    ws=openpyxl.load_workbook(R+f)[sh]; d={}
    for row in ws.iter_rows(max_row=360,max_col=12):
        for c in row:
            v=c.value
            if isinstance(v,ArrayFormula): v=v.text
            if v is not None: d[c.coordinate]=str(v)
    return d
o=load('sapata.xlsm','M5SL-S-I'); n=load('01b-CCCC-SAPATA - RXX.xlsm','TEMPLATE-S-I')
def key(k):
    m=re.match(r'([A-Z]+)(\d+)',k);return int(m.group(2)),m.group(1)
for k in sorted(set(o)|set(n),key=key):
    a,b=o.get(k),n.get(k)
    if a!=b and not ((a or '').startswith('=') or (b or '').startswith('=')) and k[0] in 'ABCDEFGHIJKL':
        print(k,'\n  OLD:',(a or '')[:300],'\n  NEW:',(b or '')[:300])
