import openpyxl,sys
from openpyxl.worksheet.formula import ArrayFormula
p=sys.argv[1]
wb=openpyxl.load_workbook(p,keep_vba=False)
wv=openpyxl.load_workbook(p,data_only=True)
for ws in wb.worksheets:
    if not ws.title.startswith('TEMPLATE-S-I') or ws.title!='TEMPLATE-S-I': continue
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value,ArrayFormula):
                print(ws.title,c.coordinate,c.value.ref,c.value.text,'=>',wv[ws.title][c.coordinate].value)
