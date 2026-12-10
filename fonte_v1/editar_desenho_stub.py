"""Edição única (10/12/2026): desenho do stub no corte como no detalhe em CAD.
O ponto de trabalho fica no topo do concreto, no eixo da fundação; o stub desce inclinado por dentro do concreto
(trecho enterrado), desenhado como faixa com a largura da aba da cantoneira. O trecho aflorado (altura real/vertical)
não é mais desenhado para cima da fundação. Só desenho: o cálculo não muda."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ajudantes: faixa do stub (eixo de (x1,y1) a (x2,y2), largura w) e largura da aba da estrutura do cálculo
troca("""  esquemaSap(run, nome) {""", """  stubFaixa(h, Y, x1, y1, x2, y2, w, cor, ns, key) {
    const L = Math.hypot(x2 - x1, y2 - y1) || 1, nx = -(y2 - y1) / L * w / 2, ny = (x2 - x1) / L * w / 2;
    const pts = [[x1 + nx, y1 + ny], [x2 + nx, y2 + ny], [x2 - nx, y2 - ny], [x1 - nx, y1 - ny]];
    return [h('polygon', { key: key || 'stub', points: pts.map(p => p[0] + ',' + Y(p[1])).join(' '), fill: cor, fillOpacity: 0.18, stroke: cor, strokeWidth: 1.6, vectorEffect: ns }),
      h('line', { key: (key || 'stub') + 'ax', x1, y1: Y(y1), x2, y2: Y(y2), stroke: cor, strokeWidth: 0.8, strokeDasharray: '10 4 2 4', vectorEffect: ns }),
      h('circle', { key: (key || 'stub') + 'pt', cx: x1, cy: Y(y1), r: w * 0.16, fill: 'none', stroke: cor, strokeWidth: 1.4, vectorEffect: ns })];
  }
  abaStub(run) {
    const T = (this.state.torres || []).find(t => t.nome === run.torreNome) || this.torre();
    const a = this.num(((T && T.geom) || {}).largura_aba_mm);
    return a > 0 ? a : 150;
  }
  esquemaSap(run, nome) {""")

# ---- tubulões: stub do topo do concreto (eixo) para baixo, deslocando 2·x na ponta (excentricidade e1 = x no meio)
troca("""    const K = this.corteKit(g + hv, -L, 540), { h, H, fs, Y, txt, cotaV, cotaH, nivel, ns } = K;
    const xmin = -half - 3.6 * fs, xmax = Math.max(half, d / 2 + fs * 0.4, x + E) + 8.5 * fs, W = xmax - xmin;""",
      """    const K = this.corteKit(g, -L, 540), { h, H, fs, Y, txt, cotaV, cotaH, nivel, ns } = K;
    const aba = this.abaStub(run);
    const xmin = -half - 3.6 * fs, xmax = Math.max(half, d / 2 + fs * 0.4, 2 * x + aba) + 8.5 * fs, W = xmax - xmin;""")
troca("""      h('line', { key: 'eixo', x1: 0, y1: Y(g + hv) - fs, x2: 0, y2: Y(-L) + fs * 0.6, stroke: mute, strokeWidth: 1, strokeDasharray: '8 4 2 4', vectorEffect: ns }),
      h('line', { key: 'se', x1: -x, y1: Y(g - ent), x2: x, y2: Y(g), stroke: grn, strokeWidth: 4, vectorEffect: ns }),
      h('line', { key: 'sa', x1: x, y1: Y(g), x2: x + E, y2: Y(g + hv), stroke: acc, strokeWidth: 4, vectorEffect: ns }),""",
      """      h('line', { key: 'eixo', x1: 0, y1: Y(g) - fs, x2: 0, y2: Y(-L) + fs * 0.6, stroke: mute, strokeWidth: 1, strokeDasharray: '8 4 2 4', vectorEffect: ns }),
      ...this.stubFaixa(h, Y, 0, g, 2 * x, g - ent, aba, acc, ns, 'se'),""")
troca("""      txt('ts', x + E + fs * 0.4, Y(g + hv) + fs * 0.9, 'Stub', { fill: acc }),
      ...cotaV('L', cx, -L, 0,""", """      txt('ts', 2 * x + aba / 2 + fs * 0.4, Y(g - ent) + fs * 0.3, 'Stub · enterrado ' + this.fmt(ent / 1000, 2) + ' m', { fill: acc }),
      ...cotaV('L', cx, -L, 0,""")
# planta do tubulão: só o trecho enterrado, do eixo até a ponta
troca("""      stub: [[-x, 0, x, 0, 'oklch(0.55 0.12 150)'], [x, 0, x + E, 0, 'oklch(0.5 0.12 245)']] });""",
      """      stub: [[0, 0, 2 * x, 0, 'oklch(0.5 0.12 245)']] });""")

# ---- sapata: o stub termina no topo do pilarete (ponto de trabalho no centro do topo)
troca("""    const zs = [topo - st.enterrado_vertical_mm, topo + st.H_mm], xs = (zs[1] - z) * incl;""",
      """    const zs = [topo - st.enterrado_vertical_mm, topo], xs = (zs[1] - z) * incl, aba = this.abaStub(run);""")
troca("""      h('line', { key: 'stub', x1: (zs[0] - z) * incl, y1: Y(zs[0]), x2: xs, y2: Y(zs[1]), stroke: acc, strokeWidth: 4, vectorEffect: ns }),""",
      """      ...this.stubFaixa(h, Y, xs, zs[1], (zs[0] - z) * incl, zs[0], aba, acc, ns, 'stub'),""")
troca("""      txt('ts', xs + fs * 0.4, Y(zs[1]) + fs * 0.9, 'Stub', { fill: acc }),""",
      """      txt('ts', (zs[0] - z) * incl + aba / 2 + fs * 0.4, Y(zs[0]) + fs * 0.3, 'Stub · enterrado ' + this.fmt(st.enterrado_vertical_mm / 1000, 2) + ' m', { fill: acc }),""")

P.write_text(s, encoding="utf-8")
print("ok")
