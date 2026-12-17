import sys, openpyxl
from openpyxl.worksheet.formula import ArrayFormula
P=r"C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/2.0/referencia/09-CCCC-TUBULÃO - RXXg.xlsm"
import pickle, os
cache=r"C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/tubulao-rxxg/wb.pkl"
if os.path.exists(cache):
    F,V=pickle.load(open(cache,'rb'))
else:
    wf=openpyxl.load_workbook(P,data_only=False,keep_vba=False); wv=openpyxl.load_workbook(P,data_only=True)
    F={};V={}
    for ws in wf.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.value is None: continue
                v=c.value
                if isinstance(v,ArrayFormula): v='{ARRAY '+str(v.ref)+'} '+str(v.text)
                F[(ws.title,c.coordinate)]=v
    for ws in wv.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None: V[(ws.title,c.coordinate)]=c.value
    pickle.dump((F,V),open(cache,'wb'))
sh=sys.argv[1]
for a in sys.argv[2:]:
    print(a, '|', F.get((sh,a)), '=>', V.get((sh,a)))
