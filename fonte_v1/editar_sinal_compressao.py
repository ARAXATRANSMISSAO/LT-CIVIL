"""Edição única (10/12/2026): cargas de compressão com sinal negativo (convenção: compressão −, tração +).
Vale na tabela de cargas, no CSV (modelo, exportar e importar) e na prévia da importação. Os motores continuam
recebendo o módulo da carga vertical, então os cálculos e os projetos já salvos não mudam."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# importação: compressão negativa (guarda o módulo); sem Tipo, o sinal decide; tração negativa é erro de sinal
troca("""      const tipo = sem(col('tipo')), lado = tipo.startsWith('c') ? 'compressao' : tipo.startsWith('t') ? 'tracao' : null;
      const v = numero(col('v')), t = numero(col('t')), lv = numero(col('l'));""",
      """      const v0 = numero(col('v')), t = numero(col('t')), lv = numero(col('l'));
      const tipo = sem(col('tipo')), lado = tipo.startsWith('c') ? 'compressao' : tipo.startsWith('t') ? 'tracao' : (!tipo && !isNaN(v0) && v0 !== 0) ? (v0 < 0 ? 'compressao' : 'tracao') : null;
      const v = lado === 'compressao' ? Math.abs(v0) : v0;""")
troca("""      if ([v, t, lv].some(x => isNaN(x))) { problemas.push('Linha ' + (i + 1) + ': V, T ou L não é número'); return; }""",
      """      if ([v, t, lv].some(x => isNaN(x))) { problemas.push('Linha ' + (i + 1) + ': V, T ou L não é número'); return; }
      if (lado === 'tracao' && v < 0) { problemas.push('Linha ' + (i + 1) + ': tração com V negativo (compressão é negativa, tração positiva)'); return; }""")
troca("""if (!lado) { problemas.push('Linha ' + (i + 1) + ': tipo "' + (col('tipo') || '') + '" (use Compressão ou Tração)'); return; }""",
      """if (!lado) { problemas.push('Linha ' + (i + 1) + ': tipo "' + (col('tipo') || '') + '" (use Compressão ou Tração, ou deixe em branco e dê o sinal de V: compressão −, tração +)'); return; }""")

# exportar e modelo: compressão sai negativa
troca("""      for (const h of C[lado]) linhas.push([T.nome, h.hipotese, nome, nume(h.vertical_kgf),""",
      """      for (const h of C[lado]) linhas.push([T.nome, h.hipotese, nome, lado === 'compressao' ? this.negativo(h.vertical_kgf).replace('.', ',') : nume(h.vertical_kgf),""")
troca("""      + n + ';1;Compressão;20500;1800;2740;Vento;+3;A\\n' + n + ';A1;Compressão;15200;600;900;Sem vento;+3;A\\n'""",
      """      + n + ';1;Compressão;-20500;1800;2740;Vento;+3;A\\n' + n + ';A1;Compressão;-15200;600;900;Sem vento;+3;A\\n'""")
troca("""  cargasModelo() {""", """  // compressão aparece com sinal negativo (o valor guardado é o módulo)
  negativo(v) {
    const t = String(v == null ? '' : v).trim(), x = this.num(t);
    return t === '' || isNaN(x) || x === 0 ? t : '-' + t.replace(/^[-+]/, '');
  }
  cargasModelo() {""")

# tabela de cargas: compressão mostrada com −; o que se digita na compressão é guardado em módulo
troca("""        hip: String(c.hipotese), v: String(c.vertical_kgf), t: String(c.transversal_kgf), l: String(c.longitudinal_kgf),""",
      """        hip: String(c.hipotese), v: tipo === 'compressao' ? this.negativo(c.vertical_kgf) : String(c.vertical_kgf), t: String(c.transversal_kgf), l: String(c.longitudinal_kgf),""")
troca("""onV: e => this.upd(p.concat(['vertical_kgf']), e.target.value),""",
      """onV: e => { const t = e.target.value, x = this.num(t); this.upd(p.concat(['vertical_kgf']), tipo === 'compressao' && !isNaN(x) && String(t).trim() !== '' ? String(t).trim().replace(/^[-+]/, '') : t); },""")
troca("""return { sis: sisL, titulo, rows, vazia: rows.length === 0, onAdd: addCarga(sk, tipo) }; });""",
      """return { sis: sisL, titulo, rows, vazia: rows.length === 0, onAdd: addCarga(sk, tipo), vRot: tipo === 'compressao' ? 'Vertical (−)' : 'Vertical (+)' }; });""")
troca("""<span style="text-align:right">Vertical</span><span style="text-align:right">Transversal</span>""",
      """<span style="text-align:right">{{ cgp.vRot }}</span><span style="text-align:right">Transversal</span>""")

# prévia da importação
troca("""      v: UNID[impUnid] ? f(x.v * UNID[impUnid], 0) : '?',""",
      """      v: UNID[impUnid] ? f((x.lado === 'compressao' ? -1 : 1) * x.v * UNID[impUnid], 0) : '?',""")

# entrada do motor: compressão sempre em módulo (protege projetos salvos com sinal); tração negativa é erro
troca("""    const cg = (arr, t) => arr.map((c, i) => ({ hipotese: String(c.hipotese), tipo_carga: c.tipo_carga || 'vento', vertical_kgf: chk(c.vertical_kgf, t + ' ' + (i + 1)),""",
      """    const cg = (arr, t) => arr.map((c, i) => ({ hipotese: String(c.hipotese), tipo_carga: c.tipo_carga || 'vento', vertical_kgf: t === 'compressão' ? Math.abs(chk(c.vertical_kgf, t + ' ' + (i + 1))) : (x => { if (x < 0) bad.push('V da tração ' + c.hipotese + ' negativo (tração é positiva)'); return x; })(chk(c.vertical_kgf, t + ' ' + (i + 1))),""")

P.write_text(s, encoding="utf-8")
print("ok")
