// Figuras de corte e planta da memória de cálculo.
// Os métodos da classe Desenhos são cópia literal dos da tela v1 (2.0/v1_referencia/ui.js: corteKit, esquemaSap,
// plantaArm, plantaSap, esquema, planta). No lugar do React, `React.createElement` monta uma árvore simples que
// paraSvg() converte em texto SVG. Números com F2.formato.fmt (padrão brasileiro).
(function (raiz) {
  'use strict';

  const formato = (raiz.F2 && raiz.F2.formato) || (typeof require === 'function' ? require('./formato.js') : null);

  const React = { createElement: (tipo, props, ...filhos) => ({ tipo, props: props || {}, filhos }) };

  const CAMEL = new Set(['viewBox', 'preserveAspectRatio', 'markerWidth', 'markerHeight', 'refX', 'refY',
                         'patternUnits', 'gradientUnits', 'textLength', 'startOffset']);
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const kebab = k => (CAMEL.has(k) ? k : k.replace(/[A-Z]/g, m => '-' + m.toLowerCase()));
  const estilo = o => Object.entries(o).map(([k, v]) => kebab(k) + ':' + (typeof v === 'number' && !/opacity|weight|index/i.test(k) ? v + 'px' : v)).join(';');

  function paraSvg(el) {
    if (el === null || el === undefined || el === false || el === true) return '';
    if (Array.isArray(el)) return el.map(paraSvg).join('');
    if (typeof el !== 'object') return esc(el);
    let attrs = '';
    for (const [k, v] of Object.entries(el.props)) {
      if (k === 'key' || k === 'children' || v === undefined || v === null || v === false) continue;
      attrs += ' ' + kebab(k) + '="' + esc(k === 'style' && typeof v === 'object' ? estilo(v) : v) + '"';
    }
    if (el.tipo === 'svg' && !('xmlns' in el.props)) attrs += ' xmlns="http://www.w3.org/2000/svg"';
    return '<' + el.tipo + attrs + '>' + el.filhos.map(paraSvg).join('') + '</' + el.tipo + '>';
  }

  class Desenhos {
    fmt(v, d) { return formato.fmt(v, d); }
    n1Escolha() { return null; }   // a v1 permitia trocar a bitola do N1 na tela; a 2.0 usa sempre a do cálculo

    corteKit(topo, fundo, PX) {
      const h = React.createElement, k = 12.5 / PX, H = (topo - fundo) / (1 - 7.5 * k), fs = k * H, ymax = topo + 2.2 * fs, Y = y => ymax - y;
      const mute = '#4a4e53', ns = 'non-scaling-stroke', t = fs * 0.32;
      const txt = (key, x, y, s, o) => h('text', Object.assign({ key, x, y, fontSize: fs, fill: mute, fontFamily: "'IBM Plex Sans', sans-serif", paintOrder: 'stroke', stroke: '#fffefb', strokeWidth: fs * 0.28, strokeLinejoin: 'round' }, o || {}), s);
      const tick = (key, cx, cy) => h('line', { key, x1: cx - t, y1: cy + t, x2: cx + t, y2: cy - t, stroke: mute, strokeWidth: 1.2, vectorEffect: ns });
      const cotaV = (key, xx, y1, y2, label, x0) => [
        x0 != null && h('line', { key: key + 'e1', x1: x0, y1: Y(y1), x2: xx - t, y2: Y(y1), stroke: mute, strokeWidth: 0.6, strokeDasharray: '3 3', vectorEffect: ns }),
        x0 != null && h('line', { key: key + 'e2', x1: x0, y1: Y(y2), x2: xx - t, y2: Y(y2), stroke: mute, strokeWidth: 0.6, strokeDasharray: '3 3', vectorEffect: ns }),
        h('line', { key: key + 'l', x1: xx, y1: Y(y1), x2: xx, y2: Y(y2), stroke: mute, strokeWidth: 1, vectorEffect: ns }),
        tick(key + 'a', xx, Y(y1)), tick(key + 'b', xx, Y(y2)),
        txt(key + 't', xx - fs * 0.45, Y((y1 + y2) / 2), label, { textAnchor: 'middle', transform: 'rotate(-90 ' + (xx - fs * 0.45) + ' ' + Y((y1 + y2) / 2) + ')' })].filter(Boolean);
      const cotaH = (key, x1, x2, sy, label, abaixo) => [
        h('line', { key: key + 'l', x1, y1: sy, x2, y2: sy, stroke: mute, strokeWidth: 1, vectorEffect: ns }),
        tick(key + 'a', x1, sy), tick(key + 'b', x2, sy),
        txt(key + 't', (x1 + x2) / 2, abaixo ? sy + fs * 1.25 : sy - fs * 0.45, label, { textAnchor: 'middle' })];
      const cn = 'oklch(0.52 0.16 30)';
      const nivel = (key, y, x1, x2, label) => [
        h('line', { key: key + 'n', x1, y1: Y(y), x2, y2: Y(y), stroke: cn, strokeWidth: 1.2, strokeDasharray: '7 4', vectorEffect: ns }),
        txt(key + 'nt', x2 - fs * 0.3, Y(y) - fs * 0.4, label, { textAnchor: 'end', fill: cn, fontWeight: 600 })];
      return { h, H, fs, ymax, Y, txt, cotaV, cotaH, nivel, ns, PX };
    }

    esquemaSap(run, nome) {
      const st = run.res.stub, sp = (run.entrada.solos || []).find(x => x.nome === nome);
      if (!sp || !st) return null;
      const A = sp.A * 1000, a = sp.a * 1000, La = sp.La * 1000, Lb = sp.Lb * 1000, Lf = sp.Lf * 1000, L = La + Lb + Lf, topo = sp.gmax * 1000;
      const incl = Math.tan(st.beta_rad), z = -Lf, fundo = -L, desloc = (topo - z) * incl;
      const zs = [topo - st.enterrado_vertical_mm, topo + st.H_mm], xs = (zs[1] - z) * incl;
      const K = this.corteKit(zs[1], fundo, 520), { h, H, fs, Y, txt, cotaV, cotaH, nivel, ns } = K;
      const xmin = -A / 2 - 3.6 * fs, xmax = Math.max(A / 2, a / 2 + desloc, xs) + 8.5 * fs, W = xmax - xmin;
      const ink = '#1d1f21', acc = 'oklch(0.5 0.12 245)';
      const pts = [[-A / 2, fundo], [A / 2, fundo], [A / 2, fundo + Lb], [a / 2, z], [a / 2 + desloc, topo], [-a / 2 + desloc, topo], [-a / 2, z], [-A / 2, fundo + Lb]];
      const cx = -A / 2 - 1.5 * fs;
      return h('svg', { viewBox: xmin + ' 0 ' + W + ' ' + H, style: { height: K.PX, width: 'auto', maxWidth: '100%', display: 'block' } }, [
        h('rect', { key: 'solo', x: xmin, y: Y(0), width: W, height: H - Y(0), fill: '#ebe6dc' }),
        h('polygon', { key: 'sap', points: pts.map(p => p[0] + ',' + Y(p[1])).join(' '), fill: '#fafaf7', stroke: ink, strokeWidth: 1.5, vectorEffect: ns }),
        h('line', { key: 'ter', x1: xmin, y1: Y(0), x2: xmax, y2: Y(0), stroke: '#8a6d45', strokeWidth: 2, vectorEffect: ns }),
        h('line', { key: 'stub', x1: (zs[0] - z) * incl, y1: Y(zs[0]), x2: xs, y2: Y(zs[1]), stroke: acc, strokeWidth: 4, vectorEffect: ns }),
        txt('tt', xmax - fs * 0.4, Y(0) - fs * 0.45, 'Terreno', { textAnchor: 'end', fill: '#7a5d35', stroke: '#fffefb' }),
        ...nivel('gmax', topo, -A / 2 - 0.4 * fs, xmax, 'G máx = ' + this.fmt(topo / 1000, 2) + ' m'),
        ...(sp.gmin > 0 && sp.gmin * 1000 < topo - 1 ? nivel('gmin', sp.gmin * 1000, -A / 2 - 0.4 * fs, xmax, 'G mín = ' + this.fmt(sp.gmin, 2) + ' m') : []),
        txt('ts', xs + fs * 0.4, Y(zs[1]) + fs * 0.9, 'Stub', { fill: acc }),
        ...cotaV('L', cx, fundo, 0, 'L = ' + this.fmt(L / 1000, 2) + ' m', -A / 2),
        ...cotaV('G', cx, 0, topo, 'G máx = ' + this.fmt(topo / 1000, 2) + ' m', -a / 2),
        ...cotaH('a', -a / 2, a / 2, Y(0) + fs * 2.2, 'a = ' + this.fmt(a / 1000, 2) + ' m'),
        ...cotaH('A', -A / 2, A / 2, Y(fundo) + fs * 1.6, 'A = ' + this.fmt(A / 1000, 2) + ' m', true)]);
    }

    plantaArm(o) {
      const h = React.createElement, PX = 300, k = 12 / PX, ns = 'non-scaling-stroke';
      const W = o.dim / (1 - 5.2 * k), fs = k * W, R = o.dim / 2;
      const top = R + 4.2 * fs, bot = R + 4 * fs, H = top + bot;
      const ink = '#1d1f21', mute = '#4a4e53', n1c = '#1d1f21', n2c = 'oklch(0.55 0.16 30)';
      const txt = (key, x, y, s, extra) => h('text', Object.assign({ key, x, y, fontSize: fs, fill: mute, fontFamily: "'IBM Plex Sans', sans-serif", paintOrder: 'stroke', stroke: '#fffefb', strokeWidth: fs * 0.28, strokeLinejoin: 'round' }, extra || {}), s);
      const t = fs * 0.32, tick = (key, cx, cy) => h('line', { key, x1: cx - t, y1: cy + t, x2: cx + t, y2: cy - t, stroke: mute, strokeWidth: 1.2, vectorEffect: ns });
      const phiT = o.phiT || 0, phiL = o.phiL || 0, rt = R - o.cob - phiT / 2, rb = R - o.cob - phiT - phiL / 2;
      const rDot = Math.max(phiL / 2, fs * 0.2), n = Math.max(0, Math.round(o.n || 0));
      // posições das barras: círculo (a partir do topo, sentido horário) ou perímetro do quadrado (cantos garantidos)
      const pos = [];
      if (!o.quad) for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + i * 2 * Math.PI / n; pos.push([rb * Math.cos(a), rb * Math.sin(a)]); }
      else if (n > 0) {
        const c = [[-rb, -rb], [rb, -rb], [rb, rb], [-rb, rb]];
        if (n % 4 === 0) { const ps = n / 4; for (let s = 0; s < 4; s++) for (let j = 0; j < ps; j++) { const A = c[s], B = c[(s + 1) % 4]; pos.push([A[0] + (B[0] - A[0]) * j / ps, A[1] + (B[1] - A[1]) * j / ps]); } }
        else { const P = 8 * rb; for (let i = 0; i < n; i++) { let d = i * P / n, s = Math.floor(d / (2 * rb)), f = (d - s * 2 * rb) / (2 * rb), A = c[s], B = c[(s + 1) % 4]; pos.push([A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f]); } }
      }
      const els = [
        o.quad ? h('rect', { key: 'c', x: -R, y: -R, width: 2 * R, height: 2 * R, fill: '#fafaf7', stroke: ink, strokeWidth: 1.5, vectorEffect: ns })
               : h('circle', { key: 'c', cx: 0, cy: 0, r: R, fill: '#fafaf7', stroke: ink, strokeWidth: 1.5, vectorEffect: ns }),
        h('line', { key: 'h', x1: -R - fs * 0.8, y1: 0, x2: R + fs * 0.8, y2: 0, stroke: '#8a8e93', strokeWidth: 1, strokeDasharray: '8 4 2 4', vectorEffect: ns }),
        h('line', { key: 'v', x1: 0, y1: -R - fs * 0.8, x2: 0, y2: R + fs * 0.8, stroke: '#8a8e93', strokeWidth: 1, strokeDasharray: '8 4 2 4', vectorEffect: ns }),
        ...(o.stub || []).map((s, i) => h('line', { key: 'st' + i, x1: s[0], y1: s[1], x2: s[2], y2: s[3], stroke: s[4], strokeWidth: 4, strokeOpacity: 0.55, vectorEffect: ns }))];
      if (phiT > 0 && rt > 0) els.push(o.quad
        ? h('rect', { key: 'n2', x: -rt, y: -rt, width: 2 * rt, height: 2 * rt, rx: phiT * 2, fill: 'none', stroke: n2c, strokeWidth: 1.6, vectorEffect: ns })
        : h('circle', { key: 'n2', cx: 0, cy: 0, r: rt, fill: 'none', stroke: n2c, strokeWidth: 1.6, vectorEffect: ns }));
      pos.forEach((p, i) => els.push(h('circle', { key: 'b' + i, cx: p[0], cy: p[1], r: rDot, fill: n1c })));
      // chamada N1 (canto superior esquerdo) e N2 (canto superior direito)
      const yl = -R - 2.6 * fs;
      if (n > 0) {
        const alvo = o.quad ? pos[0] : pos[Math.round(n * 7 / 8) % n], x0 = -R - 1.2 * fs;
        const lab = n + ' N1 Ø' + this.fmt(phiL, phiL % 1 ? 1 : 0) + (o.esp ? ' c.' + this.fmt(o.esp, 1) : '');
        els.push(h('polyline', { key: 'l1', points: alvo[0] + ',' + alvo[1] + ' ' + (alvo[0] - fs * 0.6) + ',' + (yl + fs * 0.3) + ' ' + x0 + ',' + (yl + fs * 0.3), fill: 'none', stroke: mute, strokeWidth: 1, vectorEffect: ns }));
        els.push(txt('t1', x0, yl, lab, { fill: ink, fontWeight: 600 }));
      }
      if (phiT > 0 && rt > 0) {
        const a = -Math.PI / 4, px = o.quad ? rt : rt * Math.cos(a), py = o.quad ? -rt * 0.55 : rt * Math.sin(a), x1 = R + 1.2 * fs;
        const lab = 'N2 Ø' + this.fmt(phiT, phiT % 1 ? 1 : 0) + (o.espT ? ' c.' + this.fmt(o.espT, 0) : '');
        els.push(h('polyline', { key: 'l2', points: px + ',' + py + ' ' + (px + fs * 0.6) + ',' + (yl + fs * 1.6) + ' ' + x1 + ',' + (yl + fs * 1.6), fill: 'none', stroke: n2c, strokeWidth: 1, vectorEffect: ns }));
        els.push(txt('t2', x1, yl + fs * 1.3, lab, { textAnchor: 'end', fill: n2c }));
      }
      // ângulo entre barras (tubulão)
      if (!o.quad && n > 1) {
        const ra = rb * 0.62, a0 = -Math.PI / 2, a1 = a0 + 2 * Math.PI / n, big = 0;
        els.push(h('line', { key: 'ar', x1: 0, y1: 0, x2: pos[1][0], y2: pos[1][1], stroke: mute, strokeWidth: 0.8, vectorEffect: ns }));
        els.push(h('path', { key: 'aa', d: 'M ' + ra * Math.cos(a0) + ' ' + ra * Math.sin(a0) + ' A ' + ra + ' ' + ra + ' 0 ' + big + ' 1 ' + ra * Math.cos(a1) + ' ' + ra * Math.sin(a1), fill: 'none', stroke: mute, strokeWidth: 1, vectorEffect: ns }));
        const am = (a0 + a1) / 2, rtx = ra + fs * 0.9;
        els.push(txt('at', rtx * Math.cos(am) + fs * 0.2, rtx * Math.sin(am), this.fmt(360 / n, 1) + '°', { fontSize: fs * 0.9 }));
      }
      // cota do diâmetro / lado
      const yd = R + 2 * fs;
      els.push(h('line', { key: 'e1', x1: -R, y1: o.quad ? R : 0, x2: -R, y2: yd + t, stroke: mute, strokeWidth: 0.6, strokeDasharray: '3 3', vectorEffect: ns }));
      els.push(h('line', { key: 'e2', x1: R, y1: o.quad ? R : 0, x2: R, y2: yd + t, stroke: mute, strokeWidth: 0.6, strokeDasharray: '3 3', vectorEffect: ns }));
      els.push(h('line', { key: 'dl', x1: -R, y1: yd, x2: R, y2: yd, stroke: mute, strokeWidth: 1, vectorEffect: ns }), tick('d1', -R, yd), tick('d2', R, yd));
      els.push(txt('dt', 0, yd + fs * 1.3, (o.dimNome || 'D') + ' = ' + this.fmt(o.dim / 10, 0) + ' cm', { textAnchor: 'middle' }));
      return h('svg', { viewBox: (-W / 2) + ' ' + (-top) + ' ' + W + ' ' + H, style: { width: '100%', maxWidth: PX, display: 'block' } }, els);
    }

    plantaSap(run, nome) {
      const st = run.res.stub, sp = (run.entrada.solos || []).find(x => x.nome === nome), r = (run.res.resultados || {})[nome] || {};
      if (!sp || !st) return null;
      const a = sp.a * 1000, p = (sp.Lf + sp.gmax) * 1000, px = p * Math.tan(st.alfa_long_rad || 0), py = p * Math.tan(st.alfa_trans_rad || 0);
      return this.plantaArm({ quad: true, dim: a, dimNome: 'a', cob: ((run.entrada.materiais || {}).cob_cm || 5) * 10, phiL: r.N1_phi_mm, n: r.N1_n, esp: r.N1_esp_cm, phiT: r.N2_phi_mm, espT: r.N2_esp_cm, stub: [[0, 0, px, -py, 'oklch(0.5 0.12 245)']] });
    }

    esquema(run, nome) {
      if (run.ft === 'sap') return this.esquemaSap(run, nome);
      const st = run.res.stub, geo = run.entrada.geometrias[nome];
      if (!geo || !st) return null;
      const d = geo.diametro_m * 1000, L = geo.comprimento_enterrado_m * 1000, g = geo.afloramento_max_m * 1000;
      const hv = st.altura_vertical_mm, ent = st.altura_enterrada_mm, beta = st.angulo_real_graus * Math.PI / 180, E = st.projecao_real_mm, x = st.x_real_mm != null ? st.x_real_mm : ent * Math.tan(beta) / 2;
      const TB = run.ft === 'tcb', r0 = TB ? run.res.resultados[nome] : null;
      const db = TB ? geo.diametro_base_m * 1000 : d, lb = TB ? geo.altura_rodape_m * 1000 : 0, la = TB && r0 ? r0.La_m * 1000 : 0, lf = L - lb - la;
      const half = Math.max(d, db) / 2;
      const K = this.corteKit(g + hv, -L, 540), { h, H, fs, Y, txt, cotaV, cotaH, nivel, ns } = K;
      const xmin = -half - 3.6 * fs, xmax = Math.max(half, d / 2 + fs * 0.4, x + E) + 8.5 * fs, W = xmax - xmin;
      const ink = '#1d1f21', mute = '#5d6166', acc = 'oklch(0.5 0.12 245)', grn = 'oklch(0.55 0.12 150)';
      const tubShape = TB
        ? h('path', { key: 'tub', d: 'M' + (-d / 2) + ' ' + Y(g) + ' L' + (d / 2) + ' ' + Y(g) + ' L' + (d / 2) + ' ' + Y(-lf) + ' L' + (db / 2) + ' ' + Y(-lf - la) + ' L' + (db / 2) + ' ' + Y(-L) + ' L' + (-db / 2) + ' ' + Y(-L) + ' L' + (-db / 2) + ' ' + Y(-lf - la) + ' L' + (-d / 2) + ' ' + Y(-lf) + ' Z', fill: '#fafaf7', stroke: ink, strokeWidth: 1.5, vectorEffect: ns })
        : h('rect', { key: 'tub', x: -d / 2, y: Y(g), width: d, height: g + L, fill: '#fafaf7', stroke: ink, strokeWidth: 1.5, vectorEffect: ns });
      const cx = -half - 1.5 * fs;
      const els = [
        h('rect', { key: 'solo', x: xmin, y: Y(0), width: W, height: H - Y(0), fill: '#ebe6dc' }),
        tubShape,
        h('line', { key: 'ter', x1: xmin, y1: Y(0), x2: xmax, y2: Y(0), stroke: '#8a6d45', strokeWidth: 2, vectorEffect: ns }),
        h('line', { key: 'eixo', x1: 0, y1: Y(g + hv) - fs, x2: 0, y2: Y(-L) + fs * 0.6, stroke: mute, strokeWidth: 1, strokeDasharray: '8 4 2 4', vectorEffect: ns }),
        h('line', { key: 'se', x1: -x, y1: Y(g - ent), x2: x, y2: Y(g), stroke: grn, strokeWidth: 4, vectorEffect: ns }),
        h('line', { key: 'sa', x1: x, y1: Y(g), x2: x + E, y2: Y(g + hv), stroke: acc, strokeWidth: 4, vectorEffect: ns }),
        txt('tt', xmax - fs * 0.4, Y(0) - fs * 0.45, 'Terreno', { textAnchor: 'end', fill: '#7a5d35' }),
        ...nivel('gmax', g, -half - 0.4 * fs, xmax, 'G máx = ' + this.fmt(g / 1000, 2) + ' m'),
        ...(geo.afloramento_min_m > 0 && geo.afloramento_min_m * 1000 < g - 1 ? nivel('gmin', geo.afloramento_min_m * 1000, -half - 0.4 * fs, xmax, 'G mín = ' + this.fmt(geo.afloramento_min_m, 2) + ' m') : []),
        txt('ts', x + E + fs * 0.4, Y(g + hv) + fs * 0.9, 'Stub', { fill: acc }),
        ...cotaV('L', cx, -L, 0, 'L = ' + this.fmt(L / 1000, 2) + ' m', -half),
        ...cotaV('G', cx, 0, g, 'G máx = ' + this.fmt(g / 1000, 2) + ' m', -d / 2)];
      if (TB) {
        els.push(...cotaH('D', -d / 2, d / 2, Y(0) + fs * 2.2, 'D = ' + this.fmt(d / 1000, 2) + ' m'));
        els.push(...cotaH('Db', -db / 2, db / 2, Y(-L) + fs * 1.6, 'Db = ' + this.fmt(db / 1000, 2) + ' m', true));
      } else els.push(...cotaH('D', -d / 2, d / 2, Y(-L) + fs * 1.6, 'D = ' + this.fmt(d / 1000, 2) + ' m', true));
      return h('svg', { viewBox: xmin + ' 0 ' + W + ' ' + H, style: { height: K.PX, width: 'auto', maxWidth: '100%', display: 'block' } }, els);
    }

    planta(run, nome) {
      if (run.ft === 'sap') return this.plantaSap(run, nome);
      const st = run.res.stub, geo = run.entrada.geometrias[nome], r = (run.res.resultados || {})[nome] || {};
      if (!geo || !st) return null;
      const d = geo.diametro_m * 1000, beta = st.angulo_real_graus * Math.PI / 180, x = st.x_real_mm != null ? st.x_real_mm : st.altura_enterrada_mm * Math.tan(beta) / 2, E = st.projecao_real_mm, alt = this.n1Escolha(run, nome);
      return this.plantaArm({ quad: false, dim: d, dimNome: 'D', cob: run.entrada.materiais.cobrimento_cm * 10, phiL: alt ? alt.bit : r.bitola_longitudinal_mm, n: alt ? alt.n : r.quantidade_barras, esp: alt ? alt.esp : r.espacamento_longitudinal_cm, phiT: r.bitola_estribo_adotada_mm, espT: r.espacamento_estribo_adotado_cm,
        stub: [[-x, 0, x, 0, 'oklch(0.55 0.12 150)'], [x, 0, x + E, 0, 'oklch(0.5 0.12 245)']] });
    }
  }

  const desenhos = new Desenhos();

  // {solo: {corte, planta}} como o figurasRelatorio da v1 — só para solos com resultado
  function doRun(run) {
    const out = {};
    ((run.res && run.res.solos) || []).filter(n => run.res.resultados && run.res.resultados[n]).forEach(n => {
      try {
        out[n] = { corte: paraSvg(desenhos.esquema(run, n)), planta: paraSvg(desenhos.planta(run, n)) };
      } catch (e) {
        out[n] = {};
      }
    });
    return out;
  }

  const api = { doRun, paraSvg };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.figuras = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
