"""Edição única (09/12/2026): nomes das abas da 2.0 e aba Série de estruturas na tela da primeira versão.
Roda uma vez sobre fonte_v1/tela.html; cada troca exige encontrar o trecho exatamente uma vez."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


INPUT = "height:30px;padding:0 8px;border:1px solid rgba(29,31,33,.16);border-radius:4px;background:#fff;font:400 12.5px 'IBM Plex Mono',monospace;width:100%;min-width:0"
ROTULO = "font:500 11px 'IBM Plex Sans',sans-serif;color:#5d6166"
BOTAO = "border:1px solid rgba(29,31,33,.16);background:#fff;border-radius:4px;padding:4px 10px;white-space:nowrap;font:500 12px 'IBM Plex Sans',sans-serif"

# ------------------------------------------------------------------ nomes das abas (como na 2.0)
troca("const navDef = [['estruturas', 'Estruturas', s.torres.length], ['solos', 'Solos', s.tipificacoes.length], ['materiais', 'Materiais', ''], ['fundacoes', 'Fundações', ''], ['comparar', 'Comparar', s.runs.length || ''], ['documento', 'Documento', '']];",
      "const navDef = [['estruturas', 'Série de estruturas', s.torres.length], ['solos', 'Solos típicos', s.tipificacoes.length], ['materiais', 'Materiais', ''], ['fundacoes', 'Dimensionamento', ''], ['comparar', 'Comparar', s.runs.length || ''], ['documento', 'Quantitativos e esquemas', '']];")
troca("const titulos = { estruturas: ['Estruturas', 'Linhas, estruturas, stub e cargas máximas — base para todas as fundações'], solos: ['Solos', 'Tipificações de solo — cada estrutura pode pertencer a mais de uma'],",
      "const titulos = { estruturas: ['Série de estruturas', 'Empreendimentos, estruturas, stub e cargas — base para todas as fundações'], solos: ['Solos típicos', 'Conjuntos de solos típicos — cada estrutura pode pertencer a mais de um'],")
troca("fundacoes: ['Fundações · ' + this.MOTORES[this.ft()].nome,", "fundacoes: ['Dimensionamento · ' + this.MOTORES[this.ft()].nome,")
troca("documento: ['Documento', 'Dados da folha de rosto e do cabeçalho da memória de cálculo'] };",
      "documento: ['Quantitativos e esquemas', 'Dados da folha de rosto e do cabeçalho da memória de cálculo'] };")

# ------------------------------------------------------------------ Série: lista lateral
troca('<span style="font:600 13px \'IBM Plex Sans\',sans-serif">Linhas e estruturas</span>',
      '<span style="font:600 13px \'IBM Plex Sans\',sans-serif">Empreendimentos e estruturas</span>')
troca('white-space:nowrap;font:500 12px \'IBM Plex Sans\',sans-serif">+ Linha</button>',
      'white-space:nowrap;font:500 12px \'IBM Plex Sans\',sans-serif">+ Empreendimento</button>')
troca('sc-camel-on-click="{{ ln.onDel }}" title="Excluir linha"', 'sc-camel-on-click="{{ ln.onDel }}" title="Excluir empreendimento"')
troca("if (s.linhas.length < 2 && ts.length) { window.alert('Não é possível excluir a única linha enquanto houver estruturas nela.'); return; }",
      "if (s.linhas.length < 2 && ts.length) { window.alert('Não é possível excluir o único empreendimento enquanto houver estruturas nele.'); return; }")
troca("if (ts.length && ts.length >= s.torres.length) { window.alert('Crie outra linha antes: é preciso manter pelo menos uma estrutura.'); return; }",
      "if (ts.length && ts.length >= s.torres.length) { window.alert('Crie outro empreendimento antes: é preciso manter pelo menos uma estrutura.'); return; }")
troca("const msg = ts.length ? 'Excluir a linha ' + l.nome + ' e suas ' + ts.length + ' estrutura(s) (' + ts.map(t => t.nome).join(', ') + ')? Os cálculos dessas estruturas também serão removidos.' : 'Excluir a linha ' + l.nome + '?';",
      "const msg = ts.length ? 'Excluir o empreendimento ' + l.nome + ' e suas ' + ts.length + ' estrutura(s) (' + ts.map(t => t.nome).join(', ') + ')? Os cálculos dessas estruturas também serão removidos.' : 'Excluir o empreendimento ' + l.nome + '?';")
troca("return { nome: t.nome || '(sem nome)', sub: (c.ort.compressao.length + c.ort.tracao.length) + ' ort. · ' + (c.ret.compressao.length + c.ret.tracao.length) + ' ret. · ' + (t.tips || []).length + ' tip.',",
      "return { nome: t.nome || '(sem nome)', sub: (t.tipoEstrutura === 'estaiada' ? 'Estaiada · ' : '') + (c.ort.compressao.length + c.ort.tracao.length) + ' ort. · ' + (c.ret.compressao.length + c.ret.tracao.length) + ' ret. · ' + (t.tips || []).length + ' conj.',")

# ------------------------------------------------------------------ Série: cartão da estrutura
troca('<span style="font:600 13px \'IBM Plex Sans\',sans-serif">Identificação</span>',
      '<span style="font:600 13px \'IBM Plex Sans\',sans-serif">Estrutura</span>')
troca('<span style="font:500 11px \'IBM Plex Sans\',sans-serif;color:#5d6166">Nome da torre</span>',
      '<span style="font:500 11px \'IBM Plex Sans\',sans-serif;color:#5d6166">Nome da estrutura</span>')
troca("""
          <div style="display:flex;flex-direction:column;gap:5px">
            <span style="font:500 11px 'IBM Plex Sans',sans-serif;color:#5d6166">Linha</span>""",
      f"""          <div style="display:flex;flex-direction:column;gap:5px">
            <span style="{ROTULO}">Tipo de estrutura</span>
            <div style="display:flex;gap:6px">
              <sc-for list="{{{{ tipoEstOpts }}}}" as="te"><button sc-camel-on-click="{{{{ te.onClick }}}}" style="height:30px;padding:0 12px;border-radius:4px;border:1px solid {{{{ te.bd }}}};background:{{{{ te.bg }}}};color:{{{{ te.c }}}};font:500 12px 'IBM Plex Sans',sans-serif;white-space:nowrap">{{{{ te.t }}}}</button></sc-for>
            </div>
          </div>
          <label style="display:flex;flex-direction:column;gap:5px">
            <span style="{ROTULO}">Fornecedor da estrutura</span>
            <input value="{{{{ tFornecedor.value }}}}" sc-camel-on-change="{{{{ tFornecedor.onChange }}}}" style="{INPUT}">
          </label>
          <div style="display:flex;flex-direction:column;gap:5px">
            <span style="font:500 11px 'IBM Plex Sans',sans-serif;color:#5d6166">Empreendimento</span>""")
troca('<span style="font:500 11px \'IBM Plex Sans\',sans-serif;color:#5d6166">Nome da linha</span>',
      '<span style="font:500 11px \'IBM Plex Sans\',sans-serif;color:#5d6166">Nome do empreendimento</span>')
troca("""<span style="font:500 11px 'IBM Plex Sans',sans-serif;color:#5d6166">Tipificações de solo <span style="color:#8a8e93">· a estrutura pode estar em mais de uma</span></span>""",
      """<span style="font:500 11px 'IBM Plex Sans',sans-serif;color:#5d6166">Conjuntos de solos <span style="color:#8a8e93">· a estrutura pode estar em mais de um</span></span>""")
troca("""              <sc-for list="{{ tipToggles }}" as="tg"><button sc-camel-on-click="{{ tg.onClick }}" style="height:28px;padding:0 12px;border-radius:14px;border:1px solid {{ tg.bd }};background:{{ tg.bg }};color:{{ tg.c }};font:500 12px 'IBM Plex Sans',sans-serif;white-space:nowrap">{{ tg.t }}</button></sc-for>
            </div>
          </div>
        </div>""",
      """              <sc-for list="{{ tipToggles }}" as="tg"><button sc-camel-on-click="{{ tg.onClick }}" style="height:28px;padding:0 12px;border-radius:14px;border:1px solid {{ tg.bd }};background:{{ tg.bg }};color:{{ tg.c }};font:500 12px 'IBM Plex Sans',sans-serif;white-space:nowrap">{{ tg.t }}</button></sc-for>
            </div>
          </div>
        </div>
        <sc-if value="{{ ehEstaiada }}"><div style="margin:0 16px 16px;padding:9px 12px;border-left:3px solid oklch(0.55 0.12 245);background:oklch(0.95 0.03 245);border-radius:0 4px 4px 0;font:400 12.5px 'IBM Plex Sans',sans-serif">Estrutura estaiada (mastro e estai): dimensionamento a implementar.</div></sc-if>""")

# ------------------------------------------------------------------ Série: E calculado pelo programa (E = H·√(sec² − 1))
troca("const stubReadout = sc ? [{ label: 'β real', val: f(sc.ang_real, 3) + '°' }, { label: 'Projeção real E' + (sc.dig_real ? ' (digitada)' : ' (pela secante)'), val: f(sc.proj_real, 2) + ' mm' }, { label: 'Inclinação', val: f(sc.inc, 3) + ' %' },",
      "const eCalc = dir => { const hv = this.num(T.stub.altura_vertical_mm), sec = this.num(T.stub[{ real: 'secante_beta_real', transversal: 'secante_alfa_transversal', longitudinal: 'secante_alfa_longitudinal' }[dir]]); return hv * Math.sqrt(sec * sec - 1); };\n"
      "    const eTxt = dir => sc['dig_' + dir] ? 'digitado ' + f(sc['proj_' + dir], 2) + ' · calculado ' + f(eCalc(dir), 2) + ' mm' : f(sc['proj_' + dir], 2) + ' mm';\n"
      "    const stubReadout = sc ? [{ label: 'β real', val: f(sc.ang_real, 3) + '°' }, { label: 'E real', val: eTxt('real') }, { label: 'E transversal', val: eTxt('transversal') }, { label: 'E longitudinal', val: eTxt('longitudinal') }, { label: 'Inclinação', val: f(sc.inc, 3) + ' %' },")
troca('<div style="padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08);font:600 13px \'IBM Plex Sans\',sans-serif">Stub</div>',
      '<div style="padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08);font:600 13px \'IBM Plex Sans\',sans-serif">Stub <span style="font:400 11px \'IBM Plex Sans\',sans-serif;color:#5d6166">· E calculado pelo programa: E = H·√(sec² − 1), com H = altura vertical; o E digitado prevalece</span></div>')

# ------------------------------------------------------------------ Série: cargas com tipo de carga e importação
GRID_A = "grid-template-columns:90px repeat(3,minmax(100px,1fr)) 110px 40px"
GRID_N = "grid-template-columns:90px 130px repeat(3,minmax(100px,1fr)) 110px 40px"
troca(GRID_A, GRID_N, 2)
troca("""<span>Hipótese</span><span style="text-align:right">Vertical</span>""",
      """<span>Hipótese</span><span>Tipo de carga</span><span style="text-align:right">Vertical</span>""")
troca("""              <input value="{{ c.hip }}" sc-camel-on-change="{{ c.onHip }}" style="height:28px;padding:0 8px;border:1px solid rgba(29,31,33,.14);border-radius:4px;background:#fff;font:500 12.5px 'IBM Plex Mono',monospace;width:100%;min-width:0">""",
      """              <input value="{{ c.hip }}" sc-camel-on-change="{{ c.onHip }}" style="height:28px;padding:0 8px;border:1px solid rgba(29,31,33,.14);border-radius:4px;background:#fff;font:500 12.5px 'IBM Plex Mono',monospace;width:100%;min-width:0">
              {{ c.tipoSel }}""")
troca("""        hip: String(c.hipotese), v: String(c.vertical_kgf),""",
      """        tipoSel: this.sel(c.tipo_carga || '', [{ v: '', t: '—' }, { v: 'vento', t: 'Vento (1,3)' }, { v: 'construcao', t: 'Sem vento (1,0)' }], v => this.upd(p.concat(['tipo_carga']), v || null), 120),
        hip: String(c.hipotese), v: String(c.vertical_kgf),""")

IMPORT = f"""      <section style="background:#fffefb;border:1px solid rgba(29,31,33,.1);border-radius:6px">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08)">
          <span style="font:600 13px 'IBM Plex Sans',sans-serif">Importar cargas <span style="font:400 11px 'IBM Plex Sans',sans-serif;color:#5d6166">· um arquivo CSV por vez; cada arquivo é de vento ou sem vento e soma às hipóteses existentes</span></span>
          <div style="display:flex;gap:8px">
            <button sc-camel-on-click="{{{{ impModelo }}}}" style="{BOTAO}">Baixar modelo (.csv)</button>
            <label style="{BOTAO};background:#1f2326;color:#fff;border-color:#1f2326;cursor:pointer">Escolher arquivo…<input type="file" accept=".csv,.txt" sc-camel-on-change="{{{{ impArquivo }}}}" style="display:none"></label>
          </div>
        </div>
        <sc-if value="{{{{ impAtivo }}}}">
        <div style="display:flex;flex-direction:column;gap:12px;padding:14px 16px">
          <div style="font:400 12px 'IBM Plex Sans',sans-serif;color:#5d6166">Arquivo <span style="font-family:'IBM Plex Mono',monospace;color:#1d1f21">{{{{ impNome }}}}</span> · {{{{ impResumo }}}}</div>
          <sc-if value="{{{{ impTemProblemas }}}}"><div style="padding:9px 12px;border-left:3px solid oklch(0.55 0.16 30);background:oklch(0.96 0.03 30);border-radius:0 4px 4px 0;font:400 12px/1.5 'IBM Plex Sans',sans-serif">Linhas com problema (não entram):<sc-for list="{{{{ impProblemas }}}}" as="pb"><div>{{{{ pb }}}}</div></sc-for></div></sc-if>
          <div style="display:flex;flex-wrap:wrap;gap:12px 20px;align-items:flex-end">
            <div style="display:flex;flex-direction:column;gap:5px"><span style="{ROTULO}">Este arquivo é de</span>{{{{ impTipoSel }}}}</div>
            <div style="display:flex;flex-direction:column;gap:5px"><span style="{ROTULO}">Sistema de cargas</span>{{{{ impSisSel }}}}</div>
            <div style="display:flex;flex-direction:column;gap:5px"><span style="{ROTULO}">Unidade</span>{{{{ impUnidSel }}}}</div>
          </div>
          <div style="overflow-x:auto"><div style="min-width:560px">
            <div style="display:grid;grid-template-columns:120px 90px 110px repeat(3,minmax(90px,1fr));gap:8px;padding:8px 10px;background:#efede7;font:600 11px 'IBM Plex Sans',sans-serif;color:#4a4e53">
              <span>Estrutura</span><span>Hipótese</span><span>Lado</span><span style="text-align:right">V (kgf)</span><span style="text-align:right">T (kgf)</span><span style="text-align:right">L (kgf)</span>
            </div>
            <sc-for list="{{{{ impLinhas }}}}" as="il">
              <div style="display:grid;grid-template-columns:120px 90px 110px repeat(3,minmax(90px,1fr));gap:8px;padding:5px 10px;border-bottom:1px solid rgba(29,31,33,.06);font:400 12.5px 'IBM Plex Mono',monospace">
                <span>{{{{ il.torre }}}}</span><span>{{{{ il.hip }}}}</span><span style="font-family:'IBM Plex Sans',sans-serif">{{{{ il.lado }}}}</span><span style="text-align:right">{{{{ il.v }}}}</span><span style="text-align:right">{{{{ il.t }}}}</span><span style="text-align:right">{{{{ il.l }}}}</span>
              </div>
            </sc-for>
          </div></div>
          <sc-if value="{{{{ impTemAviso }}}}"><div style="font:400 12px 'IBM Plex Sans',sans-serif;color:oklch(0.5 0.15 30)">{{{{ impAviso }}}}</div></sc-if>
          <div style="display:flex;gap:8px">
            <button sc-camel-on-click="{{{{ impConfirmar }}}}" style="border:0;background:oklch(0.45 0.11 245);color:#fff;border-radius:4px;padding:7px 16px;font:600 12.5px 'IBM Plex Sans',sans-serif">Confirmar importação</button>
            <button sc-camel-on-click="{{{{ impCancelar }}}}" style="{BOTAO}">Cancelar</button>
          </div>
        </div>
        </sc-if>
      </section>

      <sc-for list="{{{{ cargaGrupos }}}}" as="cgp" hint-placeholder-count="4">"""
troca('      <sc-for list="{{ cargaGrupos }}" as="cgp" hint-placeholder-count="4">', IMPORT)

# ------------------------------------------------------------------ Série: lógica (importação, tipo de estrutura, fornecedor)
troca("""    // solos
    const soloRows""", """    // importação de cargas (CSV): conferência na tela antes de entrar no projeto
    const imp = s.imp || null;
    const UNID = { kgf: 1, tf: 1000, kN: 101.97162129779283 };
    const impUnid = imp ? (imp.unidade || '') : '';
    const impLinhas = imp ? imp.linhas.map(x => ({ torre: x.torre, hip: x.hip, lado: x.lado === 'compressao' ? 'Compressão' : 'Tração',
      v: UNID[impUnid] ? f(x.v * UNID[impUnid], 0) : '?', t: UNID[impUnid] ? f(x.t * UNID[impUnid], 0) : '?', l: UNID[impUnid] ? f(x.l * UNID[impUnid], 0) : '?' })) : [];
    const impAviso = !imp ? '' : !imp.tipo ? 'Escolha se o arquivo é de vento ou sem vento.' : !UNID[impUnid] ? 'Escolha a unidade das cargas.' : !imp.linhas.length ? 'Nenhuma linha válida no arquivo.' : '';

    // solos
    const soloRows""")
troca("""      tNome: this.fld(T.nome, v => this.upd(tp.concat(['nome']), v)),""",
      """      tipoEstOpts: [['autoportante', 'Autoportante'], ['estaiada', 'Estaiada']].map(([k, t]) => Object.assign({ t, onClick: () => this.upd(tp.concat(['tipoEstrutura']), k) }, this.chip((T.tipoEstrutura || 'autoportante') === k))),
      ehEstaiada: T.tipoEstrutura === 'estaiada',
      tFornecedor: this.fld(T.fornecedor || '', v => this.upd(tp.concat(['fornecedor']), v)),
      impModelo: () => this.cargasModelo(), impArquivo: e => this.cargasLer(e), impAtivo: !!imp, impNome: imp ? imp.arquivo : '',
      impResumo: imp ? imp.linhas.length + ' hipótese(s) de ' + Array.from(new Set(imp.linhas.map(x => x.torre))).length + ' estrutura(s)' : '',
      impProblemas: imp ? imp.problemas : [], impTemProblemas: !!(imp && imp.problemas.length), impLinhas, impAviso, impTemAviso: !!impAviso,
      impTipoSel: this.sel(imp ? imp.tipo : '', [{ v: '', t: 'escolher…' }, { v: 'vento', t: 'Vento (1,3)' }, { v: 'construcao', t: 'Sem vento / construção (1,0)' }], v => this.setState(st => ({ imp: Object.assign({}, st.imp, { tipo: v }) })), 220),
      impSisSel: this.sel(imp ? imp.sis : 'ort', [{ v: 'ort', t: 'Ortogonais' }, { v: 'ret', t: 'Retangulares' }], v => this.setState(st => ({ imp: Object.assign({}, st.imp, { sis: v }) })), 150),
      impUnidSel: this.sel(impUnid, [{ v: '', t: 'escolher…' }, { v: 'kgf', t: 'kgf' }, { v: 'tf', t: 'tf' }, { v: 'kN', t: 'kN' }], v => this.setState(st => ({ imp: Object.assign({}, st.imp, { unidade: v }) })), 110),
      impConfirmar: () => this.cargasAplicar(), impCancelar: () => this.setState({ imp: null }),
      tNome: this.fld(T.nome, v => this.upd(tp.concat(['nome']), v)),""")

# métodos novos da classe (antes de montarEntrada)
troca("""  // ---------- montar entrada / rodar ----------
  montarEntrada() {""", r"""  // ---------- importação de cargas (CSV, como na 2.0) ----------
  cargasModelo() {
    const csv = 'Unidade;kgf\nTorre;Hipótese;Tipo;V;T;L\n' + this.torre().nome + ';1;Compressão;20500;1800;2740\n' + this.torre().nome + ';1T;Tração;16170;2730;960\n';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' }));
    a.download = 'modelo-cargas.csv'; document.body.appendChild(a); a.click(); a.remove();
  }
  cargasLer(e) {
    const arq = e.target.files && e.target.files[0];
    e.target.value = '';
    if (!arq) return;
    arq.arrayBuffer().then(buf => {
      let txt;
      try { txt = new TextDecoder('utf-8', { fatal: true }).decode(buf); } catch (x) { txt = new TextDecoder('windows-1252').decode(buf); }
      this.setState({ imp: Object.assign({ arquivo: arq.name, tipo: '', sis: 'ort' }, this.cargasInterpretar(txt.replace(/^﻿/, ''))) });
    });
  }
  cargasInterpretar(txt) {
    const linhas = txt.split(/\r?\n/).filter(l => l.trim());
    const sep = linhas.some(l => l.indexOf(';') >= 0) ? ';' : (linhas.some(l => l.indexOf('\t') >= 0) ? '\t' : ',');
    const cel = l => l.split(sep).map(x => x.trim().replace(/^"|"$/g, ''));
    const sem = x => String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').trim();
    const numero = x => { const t = String(x || '').replace(/\s/g, ''); if (!t) return NaN; return Number(t.indexOf(',') >= 0 ? t.replace(/\./g, '').replace(',', '.') : t); };
    let unidade = '', cab = null; const out = [], problemas = [];
    linhas.forEach((l, i) => {
      const c = cel(l);
      if (!cab && sem(c[0]) === 'unidade') { const u = sem(c[1]); unidade = u === 'kgf' ? 'kgf' : u === 'tf' ? 'tf' : u === 'kn' ? 'kN' : ''; return; }
      if (!cab) { if (c.some(x => sem(x) === 'hipotese')) cab = c.map(sem); return; }
      const col = k => c[cab.indexOf(k)];
      const tipo = sem(col('tipo')), lado = tipo.startsWith('c') ? 'compressao' : tipo.startsWith('t') ? 'tracao' : null;
      const v = numero(col('v')), t = numero(col('t')), lv = numero(col('l'));
      const torre = col('torre') || this.torre().nome, hip = col('hipotese');
      if (!hip) { problemas.push('Linha ' + (i + 1) + ': sem hipótese'); return; }
      if (!lado) { problemas.push('Linha ' + (i + 1) + ': tipo "' + (col('tipo') || '') + '" (use Compressão ou Tração)'); return; }
      if ([v, t, lv].some(x => isNaN(x))) { problemas.push('Linha ' + (i + 1) + ': V, T ou L não é número'); return; }
      out.push({ torre, hip, lado, v, t, l: lv });
    });
    if (!cab) problemas.push('Cabeçalho não encontrado: use as colunas Torre;Hipótese;Tipo;V;T;L');
    return { linhas: out, problemas, unidade };
  }
  cargasAplicar() {
    const imp = this.state.imp;
    const UNID = { kgf: 1, tf: 1000, kN: 101.97162129779283 };
    if (!imp || !imp.tipo || !UNID[imp.unidade] || !imp.linhas.length) return;
    const k = UNID[imp.unidade], r = x => Math.round(x * k * 10) / 10;
    this.setState(st => {
      const torres = st.torres.map(t => JSON.parse(JSON.stringify(t)));
      const atual = torres.find(t => t.id === st.torreId) || torres[0];
      const igual = (a, b) => String(a).trim().toLowerCase() === String(b).trim().toLowerCase();
      let ultima = st.torreId;
      for (const x of imp.linhas) {
        let T = torres.find(t => igual(t.nome, x.torre));
        if (!T) {   // estrutura nova, no mesmo empreendimento e conjuntos da atual
          T = this.defTorre('t' + Date.now() + torres.length, x.torre); T.linhaId = atual.linhaId; T.tips = (atual.tips || []).slice();
          T.cargas = { ort: { compressao: [], tracao: [] }, ret: { compressao: [], tracao: [] } };
          torres.push(T);
        }
        ultima = T.id;
        const lista = T.cargas[imp.sis][x.lado];
        const novo = { hipotese: x.hip, vertical_kgf: r(x.v), transversal_kgf: r(x.t), longitudinal_kgf: r(x.l), tipo_carga: imp.tipo };
        const j = lista.findIndex(h => igual(h.hipotese, x.hip));
        if (j >= 0) lista[j] = Object.assign({}, lista[j], novo); else lista.push(novo);
      }
      return { torres, imp: null, torreId: torres.some(t => t.id === st.torreId) ? st.torreId : ultima };
    });
  }

  // ---------- montar entrada / rodar ----------
  montarEntrada() {""")

# a conferência da importação não vai para o projeto salvo
troca("const { py, pyMsg, rodando, erro, preview, motOk, projMsg, ...rest } = this.state;",
      "const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, ...rest } = this.state;")

P.write_text(s, encoding="utf-8")
print("ok")
