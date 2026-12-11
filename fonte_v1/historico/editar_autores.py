"""Edição única (10/12/2026), pelo fluxograma atualizado:
1. Dimensionamento: tipos de fundação conforme o tipo de estrutura (autoportante / estaiada: mastro e estai).
2. Sub-aba "Autores": para cada esforço, os autores (métodos) lado a lado, com FS, hipótese e situação; o engenheiro
   escolhe o autor que vai para o relatório. Autores ainda sem código aparecem como "aguardando".
3. Sub-aba "Cálculo detalhado": o desenvolvimento do cálculo do autor escolhido (fórmulas, parâmetros e a tabela
   hipótese a hipótese).
4. Relatório: tabela "Métodos de cálculo adotados" na Metodologia.
"""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


ROT = "font:500 11px 'IBM Plex Sans',sans-serif;color:#5d6166"
BOT = "border:1px solid rgba(29,31,33,.16);background:#fff;border-radius:4px;padding:4px 10px;white-space:nowrap;font:500 12px 'IBM Plex Sans',sans-serif"

# ====================================================================== 1. tipos conforme o tipo de estrutura
troca("""      tiposAtivos: Object.keys(this.MOTORES).map(k => {""",
      """      tiposAtivos: (T.tipoEstrutura === 'estaiada' ? [] : Object.keys(this.MOTORES)).map(k => {""")
troca("""      tiposPendentes: ['Bloco ancorado em rocha', 'Viga L', 'Estaca raiz', 'Estaca helicoidal'].map(t => ({ t })),""",
      """      // como no fluxograma: autoportante (tubulões, sapata, bloco ancorado); estaiada: mastro e estai
      tiposPendentes: (T.tipoEstrutura === 'estaiada'
        ? ['Mastro · Tubulão com base', 'Mastro · Sapata para mastro', 'Mastro · Bloco ancorado', 'Estai · Tubulão sem base', 'Estai · Tubulão com base', 'Estai · Viga L', 'Estai · Tirante']
        : ['Bloco ancorado em rocha']).map(t => ({ t })),""")
troca("""      calcular: () => this.calcular(), calcDisabled: !pronto || !motorOk || s.rodando || !tipF, calcLabel,""",
      """      calcular: () => this.calcular(), calcDisabled: !pronto || !motorOk || s.rodando || !tipF || T.tipoEstrutura === 'estaiada', calcLabel: T.tipoEstrutura === 'estaiada' ? 'Estaiada: fundações a implementar' : calcLabel,""")

# ====================================================================== 2. catálogo de autores e valores por solo
troca("""  // ---------- montar entrada / rodar ----------
  montarEntrada() {""", r"""  // ---------- autores (métodos) por esforço, como no fluxograma: cada autor um código ----------
  autoresCat(ft) {
    const f = this.fmt.bind(this), sap = ft === 'sap';
    const cg = (run, lado) => (run.entrada[lado === 'c' ? 'cargas_compressao' : 'cargas_tracao'] || []);
    const tipoC = (run, h) => { const c = cg(run, 'c').find(x => String(x.hipotese) === String(h)); return c && c.tipo_carga === 'construcao' ? 'Sem vento (1,0)' : 'Vento (1,3)'; };
    const tab = (run, solo, lado) => (((run.res.tabelas || {})[solo] || {})[lado] || []);
    const fsDe = (a, b) => (a && b ? a / b : null);
    const A = (id, nome, ok, pend, valor, detalhe) => ({ id, nome, ok, pend: pend || '', valor, detalhe });
    if (sap) return [
      { id: 'compressao', nome: 'Compressão', autores: [
        A('terzaghi', 'Terzaghi', true, '', r => ({ fs: r.FS_compressao_min, hip: r.hip_compressao, st: r.compressao }), (run, solo, r) => ({
          formulas: ['σméd = (γf·V + PfM + Ps) / A²', 'σborda = (γf·V + PfM + Ps) / A² + 6·(T + L)·(L + Gmáx) / A³  (contato parcial: tabela de coeficientes k)',
                     'σadm = [ c·Nc·Sc + γ·L·Nq·Sq + ½·γ·A·Nγ·0,6 ] / 3', 'FS = mín( σadm/σméd ; fator·σadm/σborda ) ≥ 1,0 — fator 1,3 nas hipóteses de vento e 1,0 nas sem vento',
                     'Empírico: σemp = σadm,ref + γ·L; FS emp = mín( σemp/σméd ; 1,3·σemp/σborda )'],
          params: [['σadm (Terzaghi)', f(r.sigma_adm_calc, 3) + ' kgf/cm²'], ['σemp (empírico)', f(r.sigma_empirica, 3) + ' kgf/cm²'], ['σméd máx', f(r.sigma_media_max, 3) + ' kgf/cm²'], ['σborda máx', f(r.sigma_borda_max, 3) + ' kgf/cm²']],
          head: ['Hipótese', 'Tipo de carga', 'σméd (kgf/cm²)', 'σborda (kgf/cm²)', 'Contato', 'FS compressão', 'FS empírico'],
          rows: tab(run, solo, 'compressao').map(x => [x.hipotese, tipoC(run, x.hipotese), f(x.sigma_media, 3), f(x.sigma_borda, 3), x.contato || '', f(x.FS_compressao, 2), f(x.FS_empirico, 2)]) })),
        A('alonso', 'Alonso', false, 'P2')] },
      { id: 'arrancamento', nome: 'Arrancamento', autores: [
        A('biarez', 'Biarez (Grenoble)', true, '', r => ({ fs: r.FS_arrancamento_min, hip: r.hip_arrancamento, st: r.arrancamento }), (run, solo, r) => ({
          formulas: ['Qrt = 4·A·D²·γ·Mγ + Pfm + Ps ;  D = La + Lf < Dc = 2,5·(A − a)  (categoria 2, ruptura generalizada)', 'FS = Qrt / (γf·T) ≥ 1,0'],
          params: [['Qrt', f(r.Qrt_kgf, 0) + ' kgf'], ['D', f(r.D_m, 2) + ' m'], ['Dc', f(r.Dc_m, 2) + ' m']],
          head: ['Hipótese', 'FS arrancamento'], rows: tab(run, solo, 'tracao').map(x => [x.hipotese, f(x.FS_arrancamento, 2)]) }))] },
      { id: 'tombamento', nome: 'Tombamento', autores: [
        A('sapata', 'Sapata (método da planilha)', true, 'P3', r => ({ fs: r.FS_tombamento_min, hip: r.hip_tombamento, st: r.tombamento }), (run, solo, r) => ({
          formulas: ['Mtomb = (γf·T − PfM)·A/3 + γf·H·(L + Gmáx) ;  Meq = Qrt·A/3', 'FS = Meq / Mtomb ≥ 1,0 (USBR informativo)'],
          params: [['Qrt', f(r.Qrt_kgf, 0) + ' kgf']],
          head: ['Hipótese', 'FS tombamento', 'FS USBR (informativo)'], rows: tab(run, solo, 'tracao').map(x => [x.hipotese, f(x.FS_tombamento, 2), f(x.FS_USBR, 2)]) }))] },
      { id: 'deslizamento', nome: 'Deslizamento', autores: [
        A('sapata', 'Sapata (método da planilha)', true, 'P3', r => ({ fs: r.FS_deslizamento_min, hip: r.hip_deslizamento, st: r.deslizamento }), (run, solo, r) => ({
          formulas: ['FS = [ (V + Pfm + Ps)·tanφ + A²·c ] / (γf·HR) ≥ 1,0'],
          params: [],
          head: ['Hipótese', 'FS deslizamento'], rows: tab(run, solo, 'compressao').map(x => [x.hipotese, f(x.FS_deslizamento, 2)]) }))] }];
    const tcb = ft === 'tcb';
    return [
      { id: 'compressao', nome: 'Compressão', autores: [
        A('terzaghi', 'Terzaghi', true, '', r => ({ fs: fsDe(r.sigma_admissivel_kgf_cm2, r.sigma_solicitante_kgf_cm2), hip: r.hipotese_compressao_n1, st: r.compressao }), (run, solo, r) => ({
          formulas: ['σsol = (γf·C + PfM − Ql) / Ab ≤ σadm  (Ql = atrito lateral no fuste)', 'σadm = [ c·Nc·Sc + γ·L·Nq·Sq + ½·γ·B·Nγ·Sγ ] / 3', 'FS = σadm / σsol'],
          params: [['σsol', f(r.sigma_solicitante_kgf_cm2, 3) + ' kgf/cm²'], ['σadm', f(r.sigma_admissivel_kgf_cm2, 3) + ' kgf/cm²']].concat(tcb ? [['Profundidade da tensão admissível', f(r.profundidade_admissivel_m, 2) + ' m'], ['Comprimento com atrito', f(r.comprimento_atrito_m, 2) + ' m']] : []),
          head: [], rows: [] })),
        A('decourt', 'Décourt-Quaresma', false, tcb ? '' : 'aguardando'), A('aoki', 'Aoki-Velloso', false, ''), A('alonso', 'Alonso', false, 'P2')].filter(a => !tcb || ['terzaghi', 'alonso'].indexOf(a.id) >= 0) },
      { id: 'arrancamento', nome: 'Arrancamento', autores: [
        A('biarez', 'Biarez (Grenoble)', true, 'P4', r => ({ fs: r.fs_arrancamento, hip: '', st: r.arrancamento }), (run, solo, r) => ({
          formulas: ['FS = Resistência ao arrancamento / Tração solicitante (γf·T) ≥ 1,0'],
          params: [['Tração solicitante', f(r.tracao_solicitante_kgf, 0) + ' kgf'], ['Resistência ao arrancamento', f(r.resistencia_arrancamento_kgf, 0) + ' kgf']].concat(tcb ? [['· parcela da base', f(r.resistencia_base_kgf, 0) + ' kgf'], ['· parcela do fuste', f(r.resistencia_fuste_kgf, 0) + ' kgf'], ['Peso próprio mínimo', f(r.peso_proprio_min_kgf, 0) + ' kgf']] : []),
          head: [], rows: [] })),
        A('decourt', 'Décourt-Quaresma', false, ''), A('aoki', 'Aoki-Velloso', false, '')].filter(a => !tcb || a.id === 'biarez') },
      { id: 'tombamento', nome: 'Tombamento', autores: [
        A('broms', 'Broms (planilha ARAXA)', true, '', r => ({ fs: r.fs_tombamento, hip: '', st: r.tombamento }), (run, solo, r) => ({
          formulas: ['Md = γf·Hmáx·(L + Gmáx)', 'Mr = ½·D·γ·L³·Kp', 'FS = Mr / Md ≥ 1,0'],
          params: [['Momento solicitante Md', f(r.momento_solicitante_kgfm, 0) + ' kgf·m'], ['Momento resistente Mr', f(r.momento_resistente_kgfm, 0) + ' kgf·m']], head: [], rows: [] })),
        A('broms_livro', 'Broms (Velloso e Lopes)', false, 'próxima etapa'), A('broms_mod', 'Broms modificado (argila)', false, ''), A('winkler', 'Winkler', false, 'P2'), A('py', 'Curva P-y', false, 'P2')] }];
  }
  // autor que vai para o relatório (escolha do engenheiro; sem escolha, o primeiro calculado)
  autorRel(ft, esf) {
    const cat = this.autoresCat(ft).find(e => e.id === esf), esc = (((this.fundAtual().autoresRel || {})[ft]) || {})[esf];
    const ok = cat ? cat.autores.filter(a => a.ok) : [];
    return (ok.find(a => a.id === esc) || ok[0] || {}).id;
  }
  autoresRelNomes(run) {
    const ft = run.ft || 'tsb';
    return this.autoresCat(ft).map(e => { const id = this.autorRel(ft, e.id), a = e.autores.find(x => x.id === id); return a ? [e.nome, a.nome + (a.pend ? ' (' + a.pend + ')' : '')] : null; }).filter(Boolean);
  }

  // ---------- montar entrada / rodar ----------
  montarEntrada() {""")

# ====================================================================== 3. sub-abas Autores e Cálculo detalhado
troca("""      const abaIds = [['resumo', 'Resumo'], ['verif', 'Verificações'],""",
      """      const abaIds = [['resumo', 'Resumo'], ['autores', 'Autores'], ['calc', 'Cálculo detalhado'], ['verif', 'Verificações'],""")
troca("""        abaResumo: aba === 'resumo', abaTabelas:""", """        abaAutores: aba === 'autores', abaCalc: aba === 'calc', ...this.autoresVals(run, soloVis, aba),
        abaResumo: aba === 'resumo', abaTabelas:""")
troca("""  autoresRelNomes(run) {""", """  autoresVals(run, solo, aba) {
    if (aba !== 'autores' && aba !== 'calc') return { autGrupos: [], calc: null, temCalc: false, semCalc: true };
    const ft = run.ft || 'tsb', r = (run.res.resultados || {})[solo] || {}, f = this.fmt.bind(this), cat = this.autoresCat(ft);
    const det = this.state.autorDet || {};
    const autGrupos = cat.map(e => ({ nome: e.nome, autores: e.autores.map(a => {
      const v = a.ok && a.valor ? a.valor(r) : null, rel = a.ok && this.autorRel(ft, e.id) === a.id;
      const st = v ? (v.st === 'ATENDE' ? 'atende' : v.st ? 'não atende' : '—') : 'aguardando código' + (a.pend && a.pend !== 'aguardando' ? ' · ' + a.pend : '');
      return { nome: a.nome, fs: v && v.fs != null && isFinite(v.fs) ? f(v.fs, 2) : '—', hip: v && v.hip ? String(v.hip) : '', st,
        stC: !v ? '#8a8e93' : v.st === 'ATENDE' ? 'oklch(0.45 0.12 150)' : 'oklch(0.5 0.15 30)', op: a.ok ? '1' : '.55', ok: a.ok, naoOk: !a.ok,
        relT: rel ? 'No relatório' : 'Usar no relatório', relBg: rel ? '#1f2326' : '#fff', relC: rel ? '#fff' : '#1d1f21',
        onRel: () => { if (a.ok) this.updFund(['autoresRel', ft, e.id], a.id); },
        onVer: () => { if (a.ok) this.setState({ autorDet: { esf: e.id, autor: a.id }, aba: 'calc' }); } };
    }) }));
    // cálculo detalhado do autor escolhido (ou do primeiro calculado)
    const e = cat.find(x => x.id === det.esf) || cat[0], a = (e.autores.find(x => x.id === det.autor && x.ok) || e.autores.find(x => x.ok));
    const d = a && a.detalhe ? a.detalhe(run, solo, r) : null;
    const calc = d ? { titulo: e.nome + ' · ' + a.nome + ' · solo ' + solo, formulas: d.formulas.map(t => ({ t })), params: d.params.map(([l, v]) => ({ l, v })),
      head: d.head.map(t => ({ t })), rows: d.rows.map(c => ({ cells: c.map(t => ({ t: String(t) })) })), temTab: d.rows.length > 0,
      cols: 'repeat(' + Math.max(d.head.length, 1) + ',minmax(110px,1fr))',
      esfChips: cat.map(x => { const aa = x.autores.find(y => y.ok); const on = x.id === e.id; return { t: x.nome, onClick: () => this.setState({ autorDet: { esf: x.id, autor: this.autorRel(ft, x.id) || (aa && aa.id) } }), bg: on ? '#1f2326' : '#fff', c: on ? '#fff' : '#1d1f21' }; }) } : null;
    return { autGrupos, calc, temCalc: !!calc, semCalc: !calc };
  }
  autoresRelNomes(run) {""")

CHIPS = """<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><span style="font:500 11px 'IBM Plex Mono',monospace;color:#5d6166;letter-spacing:.06em;margin-right:4px">SOLO</span><sc-for list="{{ soloChips }}" as="c"><button sc-camel-on-click="{{ c.onClick }}" style="height:30px;min-width:40px;padding:0 10px;border-radius:4px;border:1px solid {{ c.bd }};background:{{ c.bg }};color:{{ c.c }};font:600 12.5px 'IBM Plex Mono',monospace">{{ c.t }}</button></sc-for></div>"""
MARKUP = f"""          <sc-if value="{{{{ abaAutores }}}}">
            <div style="display:flex;flex-direction:column;gap:14px">
              {CHIPS}
              <div style="font:400 12px/1.5 'IBM Plex Sans',sans-serif;color:#5d6166">Para cada esforço, os autores (métodos de cálculo) lado a lado. Escolha o que vai para o relatório; “Ver cálculo” abre o desenvolvimento detalhado. Autores ainda sem código aparecem como aguardando.</div>
              <sc-for list="{{{{ autGrupos }}}}" as="g">
                <section style="background:#fffefb;border:1px solid rgba(29,31,33,.1);border-radius:6px;overflow:hidden">
                  <div style="padding:10px 14px;border-bottom:1px solid rgba(29,31,33,.08);font:600 13px 'IBM Plex Sans',sans-serif">{{{{ g.nome }}}}</div>
                  <div style="display:grid;grid-template-columns:minmax(200px,1.6fr) 90px 90px minmax(150px,1fr) 150px 110px;gap:8px;padding:7px 14px;background:#efede7;font:600 11px 'IBM Plex Sans',sans-serif;color:#4a4e53">
                    <span>Autor (método)</span><span style="text-align:right">FS mín.</span><span>Hipótese</span><span>Situação</span><span></span><span></span>
                  </div>
                  <sc-for list="{{{{ g.autores }}}}" as="a">
                    <div style="display:grid;grid-template-columns:minmax(200px,1.6fr) 90px 90px minmax(150px,1fr) 150px 110px;gap:8px;padding:7px 14px;align-items:center;border-bottom:1px solid rgba(29,31,33,.06);opacity:{{{{ a.op }}}}">
                      <span style="font:600 12.5px 'IBM Plex Sans',sans-serif">{{{{ a.nome }}}}</span>
                      <span style="font:600 13px 'IBM Plex Mono',monospace;text-align:right;color:{{{{ a.stC }}}}">{{{{ a.fs }}}}</span>
                      <span style="font:400 12px 'IBM Plex Mono',monospace;color:#5d6166">{{{{ a.hip }}}}</span>
                      <span style="font:500 12px 'IBM Plex Sans',sans-serif;color:{{{{ a.stC }}}}">{{{{ a.st }}}}</span>
                      <sc-if value="{{{{ a.ok }}}}"><button sc-camel-on-click="{{{{ a.onRel }}}}" style="height:28px;border:1px solid rgba(29,31,33,.18);border-radius:4px;background:{{{{ a.relBg }}}};color:{{{{ a.relC }}}};font:500 12px 'IBM Plex Sans',sans-serif">{{{{ a.relT }}}}</button></sc-if>
                      <sc-if value="{{{{ a.naoOk }}}}"><span></span></sc-if>
                      <sc-if value="{{{{ a.ok }}}}"><button sc-camel-on-click="{{{{ a.onVer }}}}" style="height:28px;border:0;background:transparent;color:oklch(0.48 0.12 245);font:600 12px 'IBM Plex Sans',sans-serif;text-align:right">Ver cálculo →</button></sc-if>
                      <sc-if value="{{{{ a.naoOk }}}}"><span></span></sc-if>
                    </div>
                  </sc-for>
                </section>
              </sc-for>
            </div>
          </sc-if>

          <sc-if value="{{{{ abaCalc }}}}">
            <sc-if value="{{{{ temCalc }}}}">
            <div style="display:flex;flex-direction:column;gap:14px">
              {CHIPS}
              <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><span style="font:500 11px 'IBM Plex Mono',monospace;color:#5d6166;letter-spacing:.06em;margin-right:4px">ESFORÇO</span><sc-for list="{{{{ calc.esfChips }}}}" as="c"><button sc-camel-on-click="{{{{ c.onClick }}}}" style="height:30px;padding:0 12px;border-radius:4px;border:1px solid rgba(29,31,33,.16);background:{{{{ c.bg }}}};color:{{{{ c.c }}}};font:500 12px 'IBM Plex Sans',sans-serif">{{{{ c.t }}}}</button></sc-for></div>
              <section style="background:#fffefb;border:1px solid rgba(29,31,33,.1);border-radius:6px;overflow:hidden">
                <div style="padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08);font:600 14px 'IBM Plex Sans',sans-serif">{{{{ calc.titulo }}}}</div>
                <div style="padding:12px 16px;display:flex;flex-direction:column;gap:6px;background:#f7f6f2">
                  <span style="{ROT}">Expressões</span>
                  <sc-for list="{{{{ calc.formulas }}}}" as="fm"><div style="font:500 12.5px/1.6 'IBM Plex Mono',monospace;color:#1d1f21">{{{{ fm.t }}}}</div></sc-for>
                </div>
                <div style="display:flex;flex-wrap:wrap;gap:8px 28px;padding:12px 16px;border-top:1px solid rgba(29,31,33,.08)">
                  <sc-for list="{{{{ calc.params }}}}" as="pm"><div style="display:flex;gap:8px;align-items:baseline"><span style="{ROT}">{{{{ pm.l }}}}</span><span style="font:600 13px 'IBM Plex Mono',monospace">{{{{ pm.v }}}}</span></div></sc-for>
                </div>
                <sc-if value="{{{{ calc.temTab }}}}">
                <div style="overflow-x:auto;border-top:1px solid rgba(29,31,33,.08)"><div style="min-width:560px">
                  <div style="display:grid;grid-template-columns:{{{{ calc.cols }}}};gap:8px;padding:8px 16px;background:#efede7;font:600 11px 'IBM Plex Sans',sans-serif;color:#4a4e53"><sc-for list="{{{{ calc.head }}}}" as="h"><span>{{{{ h.t }}}}</span></sc-for></div>
                  <sc-for list="{{{{ calc.rows }}}}" as="rw"><div style="display:grid;grid-template-columns:{{{{ calc.cols }}}};gap:8px;padding:6px 16px;border-bottom:1px solid rgba(29,31,33,.06);font:400 12.5px 'IBM Plex Mono',monospace"><sc-for list="{{{{ rw.cells }}}}" as="cl"><span>{{{{ cl.t }}}}</span></sc-for></div></sc-for>
                </div></div>
                </sc-if>
              </section>
            </div>
            </sc-if>
            <sc-if value="{{{{ semCalc }}}}"><div style="padding:16px;font:400 12.5px 'IBM Plex Sans',sans-serif;color:#5d6166">Nenhum autor com código para mostrar o cálculo.</div></sc-if>
          </sc-if>

"""
troca("""          <sc-if value="{{ abaLog }}">""", MARKUP + """          <sc-if value="{{ abaLog }}">""")

# ====================================================================== 4. relatório: autores adotados
troca("""      const blob = await window.RelatorioDocx(run, this.state.doc,""", """      const blob = await window.RelatorioDocx(Object.assign({}, run, { autoresRel: this.autoresRelNomes(run) }), this.state.doc,""")
troca("""    try { this.setState({ preview: window.RelatorioTubulao(run, this.state.doc,""", """    try { this.setState({ preview: window.RelatorioTubulao(Object.assign({}, run, { autoresRel: this.autoresRelNomes(run) }), this.state.doc,""")
# o projeto salvo não guarda qual cálculo detalhado estava aberto
troca("const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, sisCarga, ...rest } = this.state;",
      "const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, sisCarga, autorDet, ...rest } = this.state;")

P.write_text(s, encoding="utf-8")

# relatório (modelo/relatorio.js): tabela dos métodos adotados logo no início da Metodologia
R = Path(__file__).resolve().parents[1] / "modelo" / "relatorio.js"
r = R.read_text(encoding="utf-8")
a = "B.push(H1('Metodologia de cálculo'));"
assert r.count(a) == 2
r = r.replace(a, a + "\n    if (run.autoresRel && run.autoresRel.length) B.push(TAB('Métodos de cálculo adotados (autores)', ['Esforço', 'Autor (método)'], run.autoresRel.map(([e, n]) => [E(e), E(n)]), { left: true }));")
R.write_text(r, encoding="utf-8")
print("ok")
