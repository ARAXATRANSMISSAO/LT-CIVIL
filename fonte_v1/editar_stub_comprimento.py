"""Edição única (10/12/2026): altura real e vertical são do trecho aflorado do stub; comprimento total =
aflorado (altura real) + enterrado. Rótulos dos campos e leitura do comprimento total na aba Série de estruturas."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


troca("""[['altura_real_mm', 'Altura real', 'mm'], ['altura_vertical_mm', 'Altura vertical', 'mm'], ['altura_enterrada_mm', 'Altura enterrada', 'mm'],""",
      """[['altura_real_mm', 'Altura real · aflorado', 'mm'], ['altura_vertical_mm', 'Altura vertical · aflorado', 'mm'], ['altura_enterrada_mm', 'Altura enterrada', 'mm'],""")
troca("""{ label: 'e2 (excen. horizontal)', val: f(this.num(T.stub.e_horiz_mm) || 0, 1) + ' mm' }] : [{ label: 'Secantes', val: 'devem ser ≥ 1' }];""",
      """{ label: 'e2 (excen. horizontal)', val: f(this.num(T.stub.e_horiz_mm) || 0, 1) + ' mm' }, { label: 'Comprimento total (aflorado + enterrado)', val: f((this.num(T.stub.altura_real_mm) || 0) + (this.num(T.stub.altura_enterrada_mm) || 0), 0) + ' mm' }] : [{ label: 'Secantes', val: 'devem ser ≥ 1' }];""")
P.write_text(s, encoding="utf-8")
print("ok")
