"""Edição única (10/12/2026): stub centrado no fuste, como na planilha e coerente com a excentricidade do cálculo
(e1 = inclinação · enterrado / 2): o stub cruza o eixo no meio do trecho enterrado, chega ao topo do concreto
deslocado e1 e segue acima do concreto pelo trecho aflorado (altura vertical). Desfaz o 'ponto de trabalho no eixo'
de editar_desenho_stub.py, mantendo o stub em faixa com a largura da aba."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ---- tubulões: enterrado de (x − tanβ·ent, g − ent) a (x, g); aflorado de (x, g) a (x + E, g + hv)
troca("""    const K = this.corteKit(g, -L, 540), { h, H, fs, Y, txt, cotaV, cotaH, nivel, ns } = K;
    const aba = this.abaStub(run);
    const xmin = -half - 3.6 * fs, xmax = Math.max(half, d / 2 + fs * 0.4, 2 * x + aba) + 8.5 * fs, W = xmax - xmin;""",
      """    const K = this.corteKit(g + hv, -L, 540), { h, H, fs, Y, txt, cotaV, cotaH, nivel, ns } = K;
    const aba = this.abaStub(run), xb = x - (hv > 0 ? E / hv : Math.tan(beta)) * ent;   // mesma inclinação do cálculo (E / H)
    const xmin = Math.min(-half, xb - aba) - 3.6 * fs, xmax = Math.max(half, d / 2 + fs * 0.4, x + E + aba) + 8.5 * fs, W = xmax - xmin;""")
troca("""      h('line', { key: 'eixo', x1: 0, y1: Y(g) - fs, x2: 0, y2: Y(-L) + fs * 0.6, stroke: mute, strokeWidth: 1, strokeDasharray: '8 4 2 4', vectorEffect: ns }),
      ...this.stubFaixa(h, Y, 0, g, 2 * x, g - ent, aba, acc, ns, 'se'),""",
      """      h('line', { key: 'eixo', x1: 0, y1: Y(g + hv) - fs, x2: 0, y2: Y(-L) + fs * 0.6, stroke: mute, strokeWidth: 1, strokeDasharray: '8 4 2 4', vectorEffect: ns }),
      ...this.stubFaixa(h, Y, x, g, xb, g - ent, aba, grn, ns, 'se'),
      ...this.stubFaixa(h, Y, x, g, x + E, g + hv, aba, acc, ns, 'sa'),""")
troca("""      txt('ts', 2 * x + aba / 2 + fs * 0.4, Y(g - ent) + fs * 0.3, 'Stub · enterrado ' + this.fmt(ent / 1000, 2) + ' m', { fill: acc }),""",
      """      txt('ts', x + E + aba / 2 + fs * 0.4, Y(g + hv) + fs * 0.9, 'Stub · e1 = ' + this.fmt(x, 0) + ' mm', { fill: acc }),""")
troca("""      stub: [[0, 0, 2 * x, 0, 'oklch(0.5 0.12 245)']] });""",
      """      stub: [[x - (st.altura_vertical_mm > 0 ? E / st.altura_vertical_mm : Math.tan(beta)) * st.altura_enterrada_mm, 0, x, 0, 'oklch(0.55 0.12 150)'], [x, 0, x + E, 0, 'oklch(0.5 0.12 245)']] });""")

# ---- sapata: enterrado até o topo do pilarete e aflorado acima (H)
troca("""    const zs = [topo - st.enterrado_vertical_mm, topo], xs = (zs[1] - z) * incl, aba = this.abaStub(run);""",
      """    const zs = [topo - st.enterrado_vertical_mm, topo + st.H_mm], xs = (zs[1] - z) * incl, aba = this.abaStub(run);""")
troca("""      ...this.stubFaixa(h, Y, xs, zs[1], (zs[0] - z) * incl, zs[0], aba, acc, ns, 'stub'),""",
      """      ...this.stubFaixa(h, Y, desloc, topo, (zs[0] - z) * incl, zs[0], aba, 'oklch(0.55 0.12 150)', ns, 'stub'),
      ...this.stubFaixa(h, Y, desloc, topo, xs, zs[1], aba, acc, ns, 'stubA'),""")
troca("""      txt('ts', (zs[0] - z) * incl + aba / 2 + fs * 0.4, Y(zs[0]) + fs * 0.3, 'Stub · enterrado ' + this.fmt(st.enterrado_vertical_mm / 1000, 2) + ' m', { fill: acc }),""",
      """      txt('ts', xs + aba / 2 + fs * 0.4, Y(zs[1]) + fs * 0.9, 'Stub', { fill: acc }),""")
P.write_text(s, encoding="utf-8")
print("ok")
