import sys, re, openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter
from openpyxl.worksheet.formula import ArrayFormula
path, out = sys.argv[1], sys.argv[2]
sheets = sys.argv[3:] or None
wbf = openpyxl.load_workbook(path, data_only=False)
wbv = openpyxl.load_workbook(path, data_only=True)
ref = re.compile(r"(?<![A-Za-z_!'])(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\d(A-Za-z_])")
def norm(f, r, c):
    def rep(m):
        cabs, col, rabs, row = m.groups()
        ci = column_index_from_string(col); ri = int(row)
        a = col if cabs else 'C[%d]' % (ci - c)
        b = row if rabs else 'R[%d]' % (ri - r)
        return a + b
    return ref.sub(rep, f)
with open(out, 'w', encoding='utf-8') as fo:
    for ws in wbf.worksheets:
        if sheets and ws.title not in sheets: continue
        wv = wbv[ws.title]
        fo.write(f"\n===== {ws.title} ({ws.max_row}x{ws.max_column}) =====\n")
        for row in ws.iter_rows():
            prevn = None
            for cell in row:
                v = cell.value
                if v is None: prevn=None; continue
                if isinstance(v, ArrayFormula): v = '{' + (v.text or '') + '}'
                val = wv[cell.coordinate].value
                if isinstance(v, str) and v.startswith(('=', '{=')):
                    n = norm(v, cell.row, cell.column)
                    if n == prevn:
                        fo.write(f"{cell.coordinate}\t~  => {val!r}\n")
                    else:
                        fo.write(f"{cell.coordinate}\t{v}\t=> {val!r}\n")
                    prevn = n
                else:
                    fo.write(f"{cell.coordinate}\t{v!r}\n"); prevn=None
