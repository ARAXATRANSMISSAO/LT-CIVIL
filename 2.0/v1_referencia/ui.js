// Decodificado de index.html (v1) por 2.0/ferramentas/extrair_v1.py — só consulta
class Component extends DCLogic {
  state = this.carregar();

  // ---------- dados padrão (do notebook T_SEM_BASE) ----------
  defTorre(id, nome) {
    return {
      id: id || 't1', nome: nome || 'M5AM', tipo: 'T', linhaId: 'l1', tips: ['tp1'],
      stub: { codigo: 'LTELB.13-TOR-PE-CV.CCT-XXXX', altura_real_mm: 740, altura_vertical_mm: 736.4, altura_enterrada_mm: 200, espessura_mm: 10.2, nivel_concreto_mm: 0, secante_beta_real: 1, secante_alfa_transversal: 1, secante_alfa_longitudinal: 1 },
      geom: { largura_aba_mm: 150, base_transversal_m: 6, base_longitudinal_m: 6, deflexao_graus: 0 },
      cargas: { ort: { compressao: [
        { hipotese: '1', vertical_kgf: 20500, transversal_kgf: 1800, longitudinal_kgf: 2740 },
        { hipotese: '2', vertical_kgf: 20480, transversal_kgf: 3160, longitudinal_kgf: 1380 },
        { hipotese: '1', vertical_kgf: 20500, transversal_kgf: 1800, longitudinal_kgf: 2740 },
        { hipotese: '2', vertical_kgf: 20480, transversal_kgf: 3160, longitudinal_kgf: 1380 }],
      tracao: [
        { hipotese: '1', vertical_kgf: 16170, transversal_kgf: 2730, longitudinal_kgf: 960 },
        { hipotese: '2T', vertical_kgf: 13620, transversal_kgf: 3210, longitudinal_kgf: 230 },
        { hipotese: '1', vertical_kgf: 16170, transversal_kgf: 2730, longitudinal_kgf: 960 },
        { hipotese: '2T', vertical_kgf: 13620, transversal_kgf: 3210, longitudinal_kgf: 230 }] }, ret: { compressao: [], tracao: [] } }
    };
  }
  normT(t) {
    const o = Object.assign({}, t);
    if (!o.cargas) o.cargas = { ort: { compressao: o.compressao || [], tracao: o.tracao || [] }, ret: { compressao: [], tracao: [] } };
    delete o.compressao; delete o.tracao;
    if (!o.linhaId) o.linhaId = 'l1';
    if (!o.tips) o.tips = ['tp1'];
    return o;
  }
  defFund() {
    const L = { I: 5, II: 5, III: 6, IV: 7.5, V: 11 }, geo = {};
    Object.keys(L).forEach(k => geo[k] = { diametro_m: 0.6, comprimento_enterrado_m: L[k], afloramento_min_m: 2, afloramento_max_m: 3.5 });
    return {
      materiais: { fck_mpa: 25, fyk_mpa: 500, gamma_aco: 1.15, gamma_concreto: 2.2, peso_especifico_concreto_kgf_m3: 2500, peso_especifico_aco_kgf_m3: 7850, cobrimento_cm: 5, coef_geotecnico: 1.1, coef_estrutural: 1.1 },
      arm: { longs: '10, 12.5, 16, 20, 25', estr: '6.3, 8', espacamento_longitudinal_min_cm: 7, espacamento_longitudinal_ideal_min_cm: 10, espacamento_longitudinal_ideal_max_cm: 12, espacamento_longitudinal_max_cm: 15 },
      geo, geoT: {}, sistema: 'ort', afl: { min: 200, max: 350, passo: 10 }
    };
  }
  defaults() {
    return {
      tela: (this.props && this.props.telaInicial) || 'fundacoes',
      torres: [this.defTorre()], torreId: 't1',
      linhas: [{ id: 'l1', nome: 'LT 1' }], tipSel: 'tp1', tipFund: {}, motOk: {},
      mat: { fck_mpa: 25, fyk_mpa: 500, peso_especifico_concreto_kgf_m3: 2500, peso_especifico_aco_kgf_m3: 7850, cobrimento_cm: 5, gamma_concreto_tubulao: 2.2, gamma_concreto_demais: 1.4, gamma_aco: 1.15, coef_geotecnico: 1.1, coef_estrutural: 1.1 },
      tipificacoes: [{ id: 'tp1', nome: 'Tipificação 1', solos: [
        { nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.30, submerso: false },
        { nome: 'II', gamma_kgf_m3: 1500, phi_graus: 31, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.25, submerso: false },
        { nome: 'III', gamma_kgf_m3: 1300, phi_graus: 26, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.20, submerso: false },
        { nome: 'IV', gamma_kgf_m3: 1100, phi_graus: 23, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.15, submerso: false },
        { nome: 'V', gamma_kgf_m3: 1000, phi_graus: 22, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.10, submerso: true }] }],
      doc: { numDoc: '', numEmp: 'SPE.24.01', unidade: 'LT – GERAL ELETROBRAS', local: '', codInst: '', tag: '', titulo: 'FUNDAÇÕES DAS TORRES – TORRE {torre}', subtitulo: '{fundacao} – {torre}-{tipo}', numForn: '', rev: '0', revDesc: 'EMISSÃO INICIAL', status: 'PARA COMENTÁRIOS', data: '', projeto: 'EXECUTIVO', execucao: '', verificacao: '', aprovacao: '', ref11: '' },
      preview: null,
      fundTipo: 'tsb',
      fund: {}, runs: [], runAtivo: null, aba: 'resumo', soloVis: null, cmpSel: [],
      py: 'idle', pyMsg: '', rodando: false, erro: null
    };
  }
  carregar() {
    let s = null;
    try { s = JSON.parse(localStorage.getItem('fundacoes_app_v1') || 'null'); } catch (e) {}
    return this.restaurar(s);
  }
  restaurar(s) {
    const d = this.defaults();
    try {
      if (s && s.torres && s.torres.length) {
        if (s.doc && /^TUBULÃO SEM BASE/.test(s.doc.subtitulo || '')) s.doc.subtitulo = s.doc.subtitulo.replace(/^TUBULÃO SEM BASE/, '{fundacao}');
        const m = Object.assign(d, s, { doc: Object.assign({}, d.doc, s.doc || {}), preview: null, motOk: {}, py: 'idle', pyMsg: '', rodando: false, erro: null });
        if (!s.tipificacoes && s.solos) m.tipificacoes = [{ id: 'tp1', nome: 'Tipificação 1', solos: s.solos }];
        delete m.solos;
        if (!s.mat) { const f0 = s.fund && Object.values(s.fund)[0], x = f0 && f0.materiais; if (x) m.mat = Object.assign({}, m.mat, { fck_mpa: x.fck_mpa, fyk_mpa: x.fyk_mpa, gamma_aco: x.gamma_aco, gamma_concreto_tubulao: x.gamma_concreto, peso_especifico_concreto_kgf_m3: x.peso_especifico_concreto_kgf_m3, peso_especifico_aco_kgf_m3: x.peso_especifico_aco_kgf_m3, cobrimento_cm: x.cobrimento_cm, coef_geotecnico: x.coef_geotecnico, coef_estrutural: x.coef_estrutural }); }
        m.torres = m.torres.map(t => this.normT(t));
        return m;
      }
    } catch (e) {}
    return d;
  }
  componentDidMount() {
    this.initPy();
    this._atalho = e => {
      if (!(e.ctrlKey || e.metaKey) || e.altKey) return;
      const k = e.key.toLowerCase();
      if (k === 's') { e.preventDefault(); this.salvarProjeto(); }
      else if (k === 'o') { e.preventDefault(); this.abrirProjeto(); }
    };
    window.addEventListener('keydown', this._atalho);
  }
  componentWillUnmount() { window.removeEventListener('keydown', this._atalho); }

  // ---------- projeto em arquivo (.json) ----------
  dadosProjeto() {
    const { py, pyMsg, rodando, erro, preview, motOk, projMsg, ...rest } = this.state;
    rest.runs = (rest.runs || []).slice(0, 15).map(r => Object.assign({}, r, { log: (r.log || []).slice(-50) }));
    return rest;
  }
  avisoProj(msg) {
    clearTimeout(this._pm);
    this.setState({ projMsg: msg });
    this._pm = setTimeout(() => this.setState({ projMsg: '' }), 6000);
  }
  salvarProjeto() {
    const T = this.torre(), dia = new Date().toISOString().slice(0, 10);
    const nome = 'projeto-fundacoes_' + String((T && T.nome) || 'projeto').replace(/[^\w.-]+/g, '-') + '_' + dia + '.json';
    const arq = { app: 'fundacoes', versao: 1, salvoEm: new Date().toISOString(), estado: this.dadosProjeto() };
    const url = URL.createObjectURL(new Blob([JSON.stringify(arq, null, 1)], { type: 'application/json' }));
    const a = document.createElement('a');
    a.href = url; a.download = nome; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
    this.avisoProj('Projeto salvo como ' + nome);
  }
  abrirProjeto() {
    const inp = document.createElement('input');
    inp.type = 'file'; inp.accept = '.json,application/json';
    inp.onchange = async () => {
      const f = inp.files && inp.files[0];
      if (!f) return;
      try {
        const j = JSON.parse(await f.text()), s = j && j.estado ? j.estado : j;
        if (!s || !Array.isArray(s.torres) || !s.torres.length) throw new Error('o arquivo não é um projeto deste programa');
        if (!window.confirm('Abrir "' + f.name + '"?\n\nOs dados atuais serão substituídos. Se precisar deles, salve o projeto atual antes.')) return;
        const novo = this.restaurar(s);
        if (novo.torres.length !== s.torres.length) throw new Error('não foi possível ler as estruturas do arquivo');
        this.setState(Object.assign(novo, { preview: null, erro: null }));
        this.avisoProj('Projeto aberto: ' + f.name);
      } catch (e) {
        this.avisoProj('Não foi possível abrir: ' + ((e && e.message) || e));
      }
    };
    inp.click();
  }
  componentDidUpdate() {
    clearTimeout(this._sv);
    this._sv = setTimeout(() => {
      const rest = this.dadosProjeto();
      try { localStorage.setItem('fundacoes_app_v1', JSON.stringify(rest)); } catch (e) {}
    }, 400);
  }

  get MOTORES() { return { tsb: { nome: 'Tubulão sem base', arq: 'tubulao_sem_base.py', glob: 'MOTOR_TUBULAO_SEM_BASE' }, tcb: { nome: 'Tubulão com base', arq: 'tubulao_com_base.py', glob: 'MOTOR_TUBULAO_COM_BASE' }, sap: { nome: 'Sapata', arq: 'sapata.py', glob: 'MOTOR_SAPATA', pkgs: ['pandas'], lazy: true } }; }
  defSap(nome) {
    const D = { I: { sigma_adm: 4, solo_cimento: 'Sim', A: 2.7, La: 0.45, gmax: 1.8, extra: 1 }, II: { sigma_adm: 3, solo_cimento: 'Sim', A: 2.8, La: 0.5, gmax: 1.8, extra: 1 }, III: { sigma_adm: 2, solo_cimento: 'Não', A: 3.4, La: 0.7, gmax: 1.6, extra: 0 } };
    const x = D[nome] || D.III;
    return { calc: !!D[nome], sigma_adm: x.sigma_adm, solo_cimento: x.solo_cimento, gamma_sc: 1800, A: x.A, a: 0.8, La: x.La, Lb: 0.2, Lf: 1.9, gmin: 0.3, gmax: x.gmax, barra_base_mm: 12.5, barra_fuste_mm: 16, barras_extra_base: x.extra };
  }
  sapDe(F) { return Object.assign({ solos: {} }, F.sap || {}); }
  sapSolo(F, tipId, nome) { const p = (this.sapDe(F).solos[tipId] || {})[nome]; return Object.assign(this.defSap(nome), p || {}); }
  defsSap() {
    return {
      verif: [
        ['Geometria e rigidez', [['A_m', 'Lado da base A', 'm', 2], ['a_m', 'Lado do fuste a', 'm', 2], ['La_m', 'Altura do talude La', 'm', 2], ['Lb_m', 'Altura da borda Lb', 'm', 2], ['Lf_m', 'Altura do fuste Lf', 'm', 2], ['L_m', 'Profundidade L', 'm', 2], ['D_m', 'D = La + Lf', 'm', 2], ['Dc_m', 'Dc = 2,5·(A − a)', 'm', 2], ['rigidez', 'Rigidez', '', null], ['vent_m3', 'Volume enterrado', 'm³', 3], ['reaterro_m3', 'Reaterro', 'm³', 3], ['Pmin_kgf', 'Peso próprio mín.', 'kgf', 0], ['Pmax_kgf', 'Peso próprio máx.', 'kgf', 0], ['Ps_kgf', 'Peso do solo', 'kgf', 0]]],
        ['Compressão e deslizamento', [['sigma_adm_calc', 'σadm calculada', 'kgf/cm²', 3], ['sigma_empirica', 'σadm empírica', 'kgf/cm²', 3], ['sigma_media_max', 'σ média máx.', 'kgf/cm²', 3], ['sigma_borda_max', 'σ borda máx.', 'kgf/cm²', 3], ['FS_compressao_min', 'FS compressão', '', 2], ['hip_compressao', 'Hipótese crítica', '', null], ['FS_empirico_min', 'FS empírico', '', 2], ['compressao', 'Situação compressão', '', null], ['FS_deslizamento_min', 'FS deslizamento', '', 2], ['hip_deslizamento', 'Hipótese crítica', '', null], ['deslizamento', 'Situação deslizamento', '', null]]],
        ['Tração — arrancamento e tombamento', [['Qrt_kgf', 'Qrt (Biarez)', 'kgf', 0], ['FS_arrancamento_min', 'FS arrancamento', '', 2], ['hip_arrancamento', 'Hipótese crítica', '', null], ['arrancamento', 'Situação arrancamento', '', null], ['FS_tombamento_min', 'FS tombamento', '', 2], ['FS_USBR_min', 'FS USBR', '', 2], ['hip_tombamento', 'Hipótese crítica', '', null], ['tombamento', 'Situação tombamento', '', null]]]],
      arm: [
        ['Armaduras adotadas e punção', [['base_txt', 'Base N3/N4 (por direção)', '', null], ['base_As_cm2', 'As base', 'cm²', 2], ['N3_transpasse_cm', 'Transpasse N3', 'cm', 0], ['N4_transpasse_cm', 'Transpasse N4', 'cm', 0], ['N1_txt', 'Fuste N1', '', null], ['N1_As_req_cm2', 'As requerida N1', 'cm²', 2], ['N1_As_cm2', 'As adotada N1', 'cm²', 2], ['N1_esp_cm', 'Espaçamento N1', 'cm', 1], ['N1_transpasse_cm', 'Transpasse N1', 'cm', 0], ['N1_metodo', 'Método N1', '', null], ['N1_MRd_kgfm', 'MRd N1 (barras adotadas)', 'kgf·m', 0], ['N1_utilizacao', 'Utilização N1 Md / MRd', '', 2], ['N2_txt', 'Estribos N2', '', null], ['N2_Vd_kgf', 'Vd', 'kgf', 0], ['N2_Vc_kgf', 'Vc', 'kgf', 0], ['N2_Vsw_kgf', 'Vsw', 'kgf', 0], ['N2_VRd2_kgf', 'VRd2', 'kgf', 0], ['FS_puncao_min', 'FS punção', '', 2], ['puncao', 'Situação punção', '', null]]]]
    };
  }
  tabelaH(titulo, recs, fields) {
    const txt = k => ['hipotese', 'tipo', 'marca', 'contato', 'resultado', 'atende'].indexOf(k) >= 0;
    const head = fields.map(([k, l]) => ({ t: l, al: txt(k) ? 'left' : 'right' }));
    const rows = (recs || []).map(rw => ({ cells: fields.map(([k, , d]) => {
      let v = rw[k], c = '#1d1f21', w = 400;
      if (typeof v === 'boolean') { v = v ? 'Sim' : 'Não'; c = this.cor(v === 'Sim' ? 'ATENDE' : 'REVER'); w = 600; }
      else if (typeof v === 'number') v = this.fmt(v, d === undefined ? 2 : d);
      else if (typeof v === 'string' && /ATENDE|REVER/.test(v)) { c = /NÃO|REVER/.test(v) ? this.cor('REVER') : this.cor('ATENDE'); w = 600; }
      return { t: v == null ? '—' : String(v), al: txt(k) ? 'left' : 'right', c, w };
    }) }));
    return { titulo, head, rows, cols: fields.map(([k]) => txt(k) ? 'minmax(110px,1.4fr)' : 'minmax(78px,1fr)').join(' '), minW: (fields.length * 92) + 'px' };
  }
  tabelasHipSap(run, aba, nome) {
    const T = (run.res.tabelas || {})[nome]; if (!T) return [];
    if (aba === 'arm') return [
      this.tabelaH('Solo ' + nome + ' · Base — hipóteses de cálculo', T.base, [['marca', 'Marca'], ['hipotese', 'Hipótese'], ['Md_kgfm', 'Md (kgf·m)', 0], ['Mdmin_kgfm', 'Md mín.', 0], ['d_cm', 'd (cm)', 1], ['kc', 'kc', 2], ['ks', 'ks', 3], ['As_calc_cm2', 'As calc (cm²)', 2], ['As_min_cm2', 'As mín (cm²)', 2]]),
      this.tabelaH('Solo ' + nome + ' · Fuste — hipóteses de cálculo', T.fuste, [['tipo', 'Tipo'], ['hipotese', 'Hipótese'], ['Nd_kgf', 'Nd (kgf)', 0], ['Md1_kgfm', 'Md1 (kgf·m)', 0], ['Md_adot_kgfm', 'Md adot.', 0], ['lambda_', 'λ', 1], ['lambda_lim', 'λ lim', 1], ['nu', 'ν (ref.)', 3], ['mu', 'μ (ref.)', 3], ['omega', 'ω envolt.', 3], ['omega_abaco', 'ω ábaco', 3], ['MRd_kgfm', 'MRd (kgf·m)', 0], ['utilizacao', 'Md/MRd', 2], ['As_calc_cm2', 'As (cm²)', 2]]),
      this.tabelaH('Solo ' + nome + ' · Escolha dos estribos', T.estribos, [['phi_mm', 'Ø (mm)', 1], ['esp_cm', 's (cm)', 0], ['Vd_kgf', 'Vd', 0], ['Vsw_kgf', 'Vsw', 0], ['Vc_kgf', 'Vc', 0], ['VRd2_kgf', 'VRd2', 0], ['As_metro_cm2', 'As/m', 2], ['As_min_cm2', 'As mín', 2], ['kg_por_m', 'kg/m', 3], ['atende', 'Atende']]),
      this.tabelaH('Solo ' + nome + ' · Punção na face do fuste', T.puncao, [['hipotese', 'Hipótese'], ['tau_sd_kgf_m2', 'τSd (kgf/m²)', 0], ['tau_Rd2_kgf_m2', 'τRd2 (kgf/m²)', 0], ['FS', 'FS', 2]])];
    return [
      this.tabelaH('Solo ' + nome + ' · Compressão por hipótese', T.compressao, [['hipotese', 'Hipótese'], ['sigma_media', 'σ média', 3], ['sigma_borda', 'σ borda', 3], ['sigma_min_linear', 'σ mín. linear', 3], ['FS_compressao', 'FS comp.', 2], ['FS_empirico', 'FS emp.', 2], ['FS_deslizamento', 'FS desl.', 2], ['contato', 'Contato'], ['resultado', 'Resultado']]),
      this.tabelaH('Solo ' + nome + ' · Tração por hipótese', T.tracao, [['hipotese', 'Hipótese'], ['FS_arrancamento', 'FS arranc.', 2], ['FS_tombamento', 'FS tomb.', 2], ['FS_USBR', 'FS USBR', 2], ['resultado', 'Resultado']])];
  }
  // ---------- envoltória N × M do N1 (aba Verificações) ----------
  envoltoriaDados(run, nome) {
    const r = ((run.res || {}).resultados || {})[nome] || {};
    if (run.ft === 'sap') {
      const tb = (((run.res.tabelas || {})[nome]) || {}).fuste || [];
      if (!r.N1_envoltoria) return null;
      return { env: r.N1_envoltoria, txt: 'N1 ' + r.N1_txt, util: r.N1_utilizacao,
        casos: tb.map(c => ({ tipo: c.tipo === 'tracao' ? 'tração' : 'compressão', hip: c.hipotese, N: (c.tipo === 'tracao' ? -1 : 1) * c.Nd_kgf, M: Math.abs(c.Md_adot_kgfm) })) };
    }
    if (!r.envoltoria_n1) return null;
    const b = r.bitola_longitudinal_mm;
    return { env: r.envoltoria_n1, txt: 'N1 ' + r.quantidade_barras + ' Ø ' + this.fmt(b, b % 1 ? 1 : 0), util: r.utilizacao_n1,
      casos: (r.casos_n1 || []).map(c => ({ tipo: c.tipo, hip: c.hipotese, N: c.Nd_kgf, M: Math.abs(c.Md_kgfm) })) };
  }
  envoltoriaGraf(run) {
    const h = React.createElement, solos = ((run.res || {}).solos || []).filter(n => this.envoltoriaDados(run, n));
    if (!solos.length) return null;
    const W = 330, H = 270, L = 52, R = 14, T = 12, B = 40;
    const cores = { 'compressão': 'oklch(0.55 0.13 155)', 'tração': 'oklch(0.62 0.16 45)' };
    const passo = v => { const p = Math.pow(10, Math.floor(Math.log10(v))), f = v / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; };
    const tf = v => (v / 1000).toLocaleString('pt-BR', { maximumFractionDigits: 1 });
    const graf = (nome, gi) => {
      const d = this.envoltoriaDados(run, nome);
      const nEnvMin = Math.min(...d.env.map(p => p[0])), nEnvMax = Math.max(...d.env.map(p => p[0]));
      const nCas = d.casos.map(c => c.N), mCas = d.casos.map(c => c.M);
      // eixo N recortado perto das hipóteses (a compressão pura costuma ficar muito acima)
      const nLo = Math.min(nEnvMin, ...nCas, 0), nHi = Math.min(nEnvMax, Math.max(4 * Math.max(0, ...nCas), -1.2 * nLo, 1));
      const recorte = nHi < nEnvMax;
      const pad = (nHi - nLo) * 0.06 || 1, y0 = nLo - pad, y1 = nHi + pad;
      const mMax = 1.1 * Math.max(...d.env.filter(p => p[0] <= y1).map(p => p[1]), ...mCas, 1);
      const X = m => L + m / mMax * (W - L - R), Y = n => T + (y1 - n) / (y1 - y0) * (H - T - B);
      const els = [], cid = 'envclip' + gi + String(run.t || '');
      els.push(h('defs', { key: 'defs' }, h('clipPath', { id: cid }, h('rect', { x: L, y: T, width: W - L - R, height: H - T - B }))));
      const dm = passo(mMax / 4), dn = passo((y1 - y0) / 5);
      for (let i = 0, m = 0; m <= mMax; i++, m = i * dm) els.push(
        h('line', { key: 'gm' + i, x1: X(m), x2: X(m), y1: T, y2: H - B, stroke: i ? 'rgba(29,31,33,.08)' : 'rgba(29,31,33,.35)' }),
        h('text', { key: 'tm' + i, x: X(m), y: H - B + 14, fontSize: 10, textAnchor: 'middle', fill: '#5d6166' }, tf(m)));
      for (let i = Math.ceil(y0 / dn), n = i * dn; n <= y1; i++, n = i * dn) els.push(
        h('line', { key: 'gn' + i, x1: L, x2: W - R, y1: Y(n), y2: Y(n), stroke: i === 0 ? 'rgba(29,31,33,.35)' : 'rgba(29,31,33,.08)' }),
        h('text', { key: 'tn' + i, x: L - 6, y: Y(n) + 3, fontSize: 10, textAnchor: 'end', fill: '#5d6166' }, tf(n)));
      els.push(h('polygon', { key: 'env', clipPath: 'url(#' + cid + ')', points: d.env.map(p => X(Math.max(p[1], 0)) + ',' + Y(p[0])).join(' '),
        fill: 'oklch(0.5 0.12 245 / 0.08)', stroke: 'oklch(0.45 0.12 245)', strokeWidth: 1.6, strokeLinejoin: 'round' }));
      d.casos.forEach((c, i) => els.push(h('circle', { key: 'c' + i, cx: X(c.M), cy: Y(c.N), r: 3.8, fill: cores[c.tipo] || '#333', stroke: '#fffefb', strokeWidth: 1 },
        h('title', null, c.tipo + ' ' + c.hip + ': Nd = ' + this.fmt(c.N, 0) + ' kgf · Md = ' + this.fmt(c.M, 0) + ' kgf·m'))));
      els.push(h('text', { key: 'xl', x: (L + W - R) / 2, y: H - 8, fontSize: 10.5, textAnchor: 'middle', fill: '#4a4e53' }, 'Md (tf·m)'));
      els.push(h('text', { key: 'yl', x: 11, y: (T + H - B) / 2, fontSize: 10.5, textAnchor: 'middle', fill: '#4a4e53', transform: 'rotate(-90 11 ' + (T + H - B) / 2 + ')' }, 'Nd (tf) · compressão +'));
      if (recorte) els.push(h('text', { key: 'rc', x: W - R - 4, y: H - B - 6, fontSize: 9.5, textAnchor: 'end', fill: '#8a8e93' }, 'eixo N recortado no topo'));
      return h('div', { key: nome, style: { display: 'flex', flexDirection: 'column', gap: 4 } },
        h('span', { style: { font: "600 12px 'IBM Plex Sans',sans-serif" } }, 'Solo ' + nome),
        h('span', { style: { font: "12px 'IBM Plex Mono',monospace", color: '#5d6166' } }, d.txt + (d.util != null ? ' · Md/MRd = ' + this.fmt(d.util, 2) : '')),
        h('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, style: { maxWidth: '100%', height: 'auto', fontFamily: "'IBM Plex Sans', sans-serif" } }, els));
    };
    const leg = (cor, t) => h('span', { key: t, style: { display: 'inline-flex', alignItems: 'center', gap: 5 } }, h('span', { style: { width: 9, height: 9, borderRadius: 5, background: cor } }), t);
    return h('div', { style: { display: 'flex', flexDirection: 'column', gap: 10 } },
      h('div', { style: { display: 'flex', gap: 16, flexWrap: 'wrap', font: "12px 'IBM Plex Sans',sans-serif", color: '#4a4e53' } },
        leg('oklch(0.45 0.12 245)', 'Envoltória resistente com as barras adotadas'), leg(cores['compressão'], 'Hipóteses de compressão'), leg(cores['tração'], 'Hipóteses de tração')),
      h('div', { style: { display: 'flex', flexWrap: 'wrap', gap: 20 } }, solos.map(graf)));
  }
  // ---------- flexão oblíqua: plano Mx × My (aba Verificações) ----------
  mxmyDados(run, nome) {
    const r = ((run.res || {}).resultados || {})[nome] || {};
    return run.ft === 'sap' ? r.N1_mxmy || null : r.mxmy_n1 || null;
  }
  mxmyGraf(run) {
    const h = React.createElement, solos = ((run.res || {}).solos || []).filter(n => this.mxmyDados(run, n));
    if (!solos.length) return null;
    const S = 300, P = 44, cores = { 'compressão': 'oklch(0.55 0.13 155)', 'tração': 'oklch(0.62 0.16 45)' }, cMin = '#4a4e53';
    const passo = v => { const p = Math.pow(10, Math.floor(Math.log10(v))), f = v / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; };
    const tf = v => (v / 1000).toLocaleString('pt-BR', { maximumFractionDigits: 1 });
    const graf = nome => {
      const d = this.mxmyDados(run, nome), conts = (d.contornos || []).filter(c => c.pontos && c.pontos.length);
      const raios = [1].concat(...conts.map(c => c.pontos.map(p => Math.hypot(p[0], p[1]))), (d.casos || []).map(c => Math.hypot(c.Mx_kgfm, c.My_kgfm)), conts.map(c => Math.max(c.m1d_min_xx || 0, c.m1d_min_2a_xx || 0)));
      const R = 1.08 * Math.max(...raios), k = (S / 2 - P / 2) / R, cx = S / 2 + 6, cy = S / 2 - 6;
      const X = m => cx + m * k, Y = m => cy - m * k, els = [];
      const g = passo(R / 3);
      for (let i = -Math.floor(R / g); i <= Math.floor(R / g); i++) {
        const m = i * g;
        els.push(h('line', { key: 'gx' + i, x1: X(m), x2: X(m), y1: Y(R), y2: Y(-R), stroke: i ? 'rgba(29,31,33,.07)' : 'rgba(29,31,33,.45)' }),
          h('line', { key: 'gy' + i, x1: X(-R), x2: X(R), y1: Y(m), y2: Y(m), stroke: i ? 'rgba(29,31,33,.07)' : 'rgba(29,31,33,.45)' }));
        if (i) els.push(h('text', { key: 'tx' + i, x: X(m), y: Y(0) + 12, fontSize: 9.5, textAnchor: 'middle', fill: '#6b6f74' }, tf(m)),
          h('text', { key: 'ty' + i, x: X(0) - 4, y: Y(m) + 3, fontSize: 9.5, textAnchor: 'end', fill: '#6b6f74' }, tf(m)));
      }
      conts.forEach((c, i) => els.push(h('polygon', { key: 'ct' + i, points: c.pontos.map(p => X(p[0]) + ',' + Y(p[1])).join(' '),
        fill: c.tipo === 'compressão' ? 'oklch(0.55 0.13 155 / 0.06)' : 'none', stroke: cores[c.tipo], strokeWidth: 1.7, strokeLinejoin: 'round' },
        h('title', null, 'MRd — ' + c.tipo + ' (hipótese ' + c.hipotese + ', Nd = ' + this.fmt(c.Nd_kgf, 0) + ' kgf)'))));
      const cm = conts.find(c => c.m1d_min_xx);
      if (cm && cm.m1d_min_2a_xx > cm.m1d_min_xx * 1.001)
        els.push(h('ellipse', { key: 'min2', cx: X(0), cy: Y(0), rx: cm.m1d_min_2a_xx * k, ry: cm.m1d_min_2a_yy * k, fill: 'none', stroke: cMin, strokeWidth: 1.4, strokeDasharray: '1.5 2.5', strokeLinecap: 'round' },
          h('title', null, 'Envoltória mínima com 2ª ordem = ' + this.fmt(cm.m1d_min_2a_xx, 0) + ' kgf·m')));
      if (cm) {
        els.push(h('ellipse', { key: 'min', cx: X(0), cy: Y(0), rx: cm.m1d_min_xx * k, ry: cm.m1d_min_yy * k, fill: 'none', stroke: cMin, strokeWidth: 1.3, strokeDasharray: '4 3' },
          h('title', null, 'M1d,mín = ' + this.fmt(cm.m1d_min_xx, 0) + ' kgf·m')));
        if (cm.m1d_min_xx * k > 8) [[cm.m1d_min_xx, 0], [-cm.m1d_min_xx, 0], [0, cm.m1d_min_yy], [0, -cm.m1d_min_yy]].forEach((p, i) =>
          els.push(h('circle', { key: 'mp' + i, cx: X(p[0]), cy: Y(p[1]), r: 2.4, fill: cMin })));
      }
      (d.casos || []).forEach((c, i) => conts.some(x => x.tipo === c.tipo && x.hipotese === c.hipotese) ? null : els.push(h('circle', { key: 'p' + i, cx: X(c.Mx_kgfm), cy: Y(c.My_kgfm), r: 2.6, fill: '#fffefb', stroke: cores[c.tipo] || '#333', strokeWidth: 1.2 },
        h('title', null, c.tipo + ' ' + c.hipotese + ': Mx = ' + this.fmt(c.Mx_kgfm, 0) + ' · My = ' + this.fmt(c.My_kgfm, 0) + ' kgf·m (Nd = ' + this.fmt(c.Nd_kgf, 0) + ' kgf)'))));
      conts.forEach((c, ci) => (c.secoes || []).forEach((sc, si) => {
        const x = X(sc.Mx_kgfm), y = Y(sc.My_kgfm), cor = cores[c.tipo] || '#333', r = 5.2;
        const tt = h('title', null, 'Seção ' + sc.secao + ' — ' + c.tipo + ' ' + c.hipotese + ': Mx = ' + this.fmt(sc.Mx_kgfm, 0) + ' · My = ' + this.fmt(sc.My_kgfm, 0) + ' kgf·m');
        const pr = { key: 's' + ci + si, fill: cor, stroke: '#fffefb', strokeWidth: 1.2 };
        els.push(sc.secao === 'topo' ? h('polygon', Object.assign(pr, { points: [x, y - r * 1.15, x - r, y + r * 0.75, x + r, y + r * 0.75].join(' ') }), tt)
          : sc.secao === 'base' ? h('polygon', Object.assign(pr, { points: [x, y - r * 1.2, x + r, y, x, y + r * 1.2, x - r, y].join(' ') }), tt)
          : h('circle', Object.assign(pr, { cx: x, cy: y, r: r * 0.9 }), tt));
      }));
      els.push(h('text', { key: 'lx', x: X(R) - 2, y: Y(0) - 6, fontSize: 11, textAnchor: 'end', fill: '#1d1f21', fontStyle: 'italic' }, 'Mx'),
        h('text', { key: 'ly', x: X(0) + 6, y: Y(R) + 10, fontSize: 11, fill: '#1d1f21', fontStyle: 'italic' }, 'My'));
      const nd = t => { const c = conts.find(x => x.tipo === t); return c ? t + ' ' + tf(c.Nd_kgf) + ' tf' : null; };
      return h('div', { key: nome, style: { display: 'flex', flexDirection: 'column', gap: 4 } },
        h('span', { style: { font: "600 12px 'IBM Plex Sans',sans-serif" } }, 'Solo ' + nome),
        h('span', { style: { font: "12px 'IBM Plex Mono',monospace", color: '#5d6166' } }, 'Nd: ' + [nd('compressão'), nd('tração')].filter(Boolean).join(' · ')),
        cm ? h('span', { style: { font: "12px 'IBM Plex Mono',monospace", color: '#5d6166' } }, 'M1d,mín = ' + this.fmt(cm.m1d_min_xx, 0) + ' kgf·m' + (cm.m1d_min_2a_xx > cm.m1d_min_xx * 1.001 ? ' · com 2ª ordem = ' + this.fmt(cm.m1d_min_2a_xx, 0) + ' kgf·m' : ' · sem 2ª ordem (λ ≤ λ1)')) : null,
        h('svg', { width: S + 12, height: S, viewBox: '0 0 ' + (S + 12) + ' ' + S, style: { maxWidth: '100%', height: 'auto', fontFamily: "'IBM Plex Sans', sans-serif" } }, els));
    };
    const leg = (el, t) => h('span', { key: t, style: { display: 'inline-flex', alignItems: 'center', gap: 6 } }, el, t);
    const linha = (cor, tr) => h('svg', { width: 22, height: 8 }, h('line', { x1: 1, x2: 21, y1: 4, y2: 4, stroke: cor, strokeWidth: 1.8, strokeDasharray: tr ? '4 3' : null }));
    const ponto = cor => h('span', { style: { width: 9, height: 9, borderRadius: 5, background: cor } });
    const forma = s => h('svg', { width: 12, height: 12, viewBox: '-6 -6 12 12' }, s === 'topo' ? h('polygon', { points: '0,-5.5 -5,4 5,4', fill: '#4a4e53' })
      : s === 'base' ? h('polygon', { points: '0,-5.8 4.8,0 0,5.8 -4.8,0', fill: '#4a4e53' }) : h('circle', { r: 4.3, fill: '#4a4e53' }));
    return h('div', { style: { display: 'flex', flexDirection: 'column', gap: 10 } },
      h('div', { style: { display: 'flex', gap: 16, flexWrap: 'wrap', font: "12px 'IBM Plex Sans',sans-serif", color: '#4a4e53' } },
        leg(linha(cores['compressão']), 'MRd no Nd de compressão'), leg(linha(cores['tração']), 'MRd no Nd de tração'),
        leg(linha(cMin, true), 'Envoltória mínima de 1ª ordem'), leg(h('svg', { width: 22, height: 8 }, h('line', { x1: 2, x2: 21, y1: 4, y2: 4, stroke: cMin, strokeWidth: 1.8, strokeDasharray: '1.5 2.5', strokeLinecap: 'round' })), 'Envoltória mínima com 2ª ordem')),
      h('div', { style: { display: 'flex', gap: 16, flexWrap: 'wrap', font: "12px 'IBM Plex Sans',sans-serif", color: '#4a4e53' } },
        leg(forma('topo'), 'Topo'), leg(forma('intermediária'), 'Intermediária'), leg(forma('base'), 'Base (seção crítica)'),
        leg(ponto(cores['compressão']), 'Compressão'), leg(ponto(cores['tração']), 'Tração'),
        leg(h('span', { style: { width: 7, height: 7, borderRadius: 5, border: '1.2px solid #6b6f74' } }), 'Demais hipóteses (base)')),
      h('div', { style: { display: 'flex', flexWrap: 'wrap', gap: 20 } }, solos.map(graf)),
      h('span', { style: { font: "11px 'IBM Plex Sans',sans-serif", color: '#6b6f74' } }, 'Barras adotadas. Seções (topo, intermediária e base) da hipótese crítica de compressão e de tração. Momento resultante lançado no eixo Mx (My = 0), como no P-Calc — compressão em +Mx e tração em −Mx: ' + (run.ft === 'sap' ? 'no fuste quadrado é o eixo principal, direção mais desfavorável.' : 'na seção circular a direção não altera o MRd.') + ' Passe o mouse sobre os pontos para ver os valores.'));
  }
  // ---------- desenho do corte: textos e cotas com tamanho fixo na tela, independente da escala ----------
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
  // ---------- planta: seção do fuste com armadura N1 (360°) e estribo N2 ----------
  // o = { quad, dim (mm), cob (mm), phiL (mm), n, esp (cm), phiT (mm), espT (cm), stub: [[x1,y1,x2,y2,cor]], dimNome }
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
  // ---------- N1: troca de bitola após o cálculo ----------
  // Bitola do cálculo: valores do motor. Outra bitola: quantidade pela área (⌈As necessária / As da barra⌉, mín. 6),
  // espaçamento no perímetro útil e transpasse pela mesma fórmula do motor.
  n1Alternativa(run, nome, bit) {
    const base = run._base || run, r = (base.res.resultados || {})[nome], ent = base.entrada, geo = (ent.geometrias || {})[nome];
    if (!r || !geo || base.ft === 'sap' || !(bit > 0)) return null;
    if (bit === r.bitola_longitudinal_mm) return { bit, n: r.quantidade_barras, esp: r.espacamento_longitudinal_cm, As: r.As_adotada_cm2, faixa: r.faixa_espacamento_n1, lt: r.transpasse_calculado_cm != null ? r.transpasse_calculado_cm : r.transpasse_cm, calc: true };
    const A = ent.armaduras, M = ent.materiais, phi = bit / 10, phiT = (r.bitola_estribo_adotada_mm || 0) / 10;
    const ex = (v, d) => { const p = Math.pow(10, d); return Math.sign(v) * Math.round(Math.abs(v) * p + 1e-9) / p; };
    const aB = Math.PI * phi * phi / 4, per = Math.PI * (geo.diametro_m * 100 - 2 * M.cobrimento_cm - phi - 2 * phiT);
    const n = Math.max(Math.ceil(r.As_requerida_cm2 / aB - 1e-9), 6);
    const esp = ex(per / n, 1), As = ex(aB * n, 2);
    const faixa = esp >= A.espacamento_longitudinal_ideal_min_cm && esp <= A.espacamento_longitudinal_ideal_max_cm ? 'IDEAL'
      : esp >= A.espacamento_longitudinal_min_cm && esp <= A.espacamento_longitudinal_max_cm ? 'ACEITÁVEL' : 'REVER';
    // transpasse (mesma fórmula de dimensionar_n1)
    const fyd = ex(M.fyk_mpa / M.gamma_aco, 2), fctm = M.fck_mpa <= 500 ? 0.3 * Math.pow(M.fck_mpa, 2 / 3) : 2.12 * Math.log(1 + 0.11 * M.fck_mpa);
    const fbd = ex(0.7 * fctm / M.gamma_concreto * 2.25, 3), lb = Math.max(phi / 4 * (fyd / fbd), phi * 25), lbMin = Math.max(0.3 * lb, 10 * phi, 10);
    const fm = r.Md_tracao_kgfm === 0 ? 1 : 2, lc = fm * (r.As_calculada_cm2 === 0 ? lbMin : (r.As_calculada_cm2 / As) * Math.max(lb, lbMin));
    const lt = Math.ceil(ex(lc / 5, 10)) * 5;
    return { bit, n, esp, As, faixa, lt, calc: false, espMax: A.espacamento_longitudinal_max_cm };
  }
  n1Escolha(run, nome) {
    const b = (this.state.n1Bit || {})[run.id + '|' + nome];
    return b != null ? this.n1Alternativa(run, nome, b) : null;
  }
  // cálculo com as bitolas N1 escolhidas aplicadas (resultados e quantitativos por solo)
  runEfetivo(run) {
    if (!run || run.ft === 'sap' || !run.res || !run.res.resultados) return run;
    const m = this.state.n1Bit || {}, pre = run.id + '|', ks = Object.keys(m).filter(k => m[k] != null && k.indexOf(pre) === 0);
    if (!ks.length) return run;
    const res = Object.assign({}, run.res, { resultados: Object.assign({}, run.res.resultados), quantitativos: Object.assign({}, run.res.quantitativos || {}) });
    const pe = run.entrada.materiais.peso_especifico_aco_kgf_m3;
    ks.forEach(k => {
      const nome = k.slice(pre.length), r0 = run.res.resultados[nome], a = this.n1Alternativa(run, nome, m[k]);
      if (!r0 || !a || a.calc) return;
      res.resultados[nome] = Object.assign({}, r0, { bitola_longitudinal_mm: a.bit, quantidade_barras: a.n, quantidade_minima_por_area: a.n, espacamento_longitudinal_cm: a.esp, As_adotada_cm2: a.As, faixa_espacamento_n1: a.faixa, transpasse_calculado_cm: a.lt });
      // verificação das barras escolhidas, calculada pelo motor para cada bitola (alternativas_n1)
      const v = (r0.alternativas_n1 || {})[String(a.bit)];
      if (v && v.n_barras === a.n) {
        const rr = res.resultados[nome];
        Object.assign(rr, { MRd_n1_kgfm: v.MRd_n1_kgfm, utilizacao_n1: v.utilizacao_n1, hipotese_verificacao_n1: v.hipotese_verificacao_n1, envoltoria_n1: v.envoltoria_n1,
          casos_n1: (r0.casos_n1 || []).map((c, i) => Object.assign({}, c, v.casos[i] || {})) });
        if (r0.mxmy_n1) rr.mxmy_n1 = Object.assign({}, r0.mxmy_n1, { contornos: r0.mxmy_n1.contornos.map((c, i) => Object.assign({}, c, { pontos: v.contornos[i] || c.pontos })) });
      }
      const q = run.res.quantitativos && run.res.quantitativos[nome];
      if (q && q.linhas) {
        const a1 = Math.PI * Math.pow(a.bit / 2000, 2);
        res.quantitativos[nome] = Object.assign({}, q, { n1: 'N1 — ' + a.n + ' Ø ' + String(a.bit) + ' mm', linhas: q.linhas.map(l => {
          const t = l.n1_comp_unit_m * a.n, p = t * a1 * pe;
          return Object.assign({}, l, { n1_comp_total_m: t, n1_peso_kgf: p, peso_total_kgf: p + (l.n2_peso_kgf || 0) });
        }) });
      }
    });
    // transpasse padronizado: o maior entre os solos (com as bitolas escolhidas)
    const rs = Object.keys(res.resultados).map(n => res.resultados[n]).filter(r => r && r.transpasse_cm != null);
    const mx = Math.max.apply(null, rs.map(r => r.transpasse_calculado_cm != null ? r.transpasse_calculado_cm : r.transpasse_cm));
    Object.keys(res.resultados).forEach(n => { const r = res.resultados[n]; if (r && r.transpasse_cm != null) res.resultados[n] = Object.assign({}, r, { transpasse_cm: mx }); });
    return Object.assign({}, run, { res, _base: run });
  }
  n1Vals(run, nome, on) {
    const base = run._base || run, r = (base.res.resultados || {})[nome];
    if (!on || base.ft === 'sap' || !r) return { temN1Alt: false, n1Chips: [], n1Info: '', n1InfoC: '#5d6166' };
    const f = this.fmt.bind(this), fb = b => f(b, b % 1 ? 1 : 0), k = base.id + '|' + nome, calc = r.bitola_longitudinal_mm;
    const sel = (this.state.n1Bit || {})[k], atual = sel != null ? sel : calc;
    const lista = (base.entrada.armaduras.bitolas_longitudinais_disponiveis_mm || []).slice().sort((a, b) => a - b);
    const n1Chips = lista.map(b => {
      const a = this.n1Alternativa(base, nome, b), ativo = b === atual;
      return { t: 'Ø' + fb(b) + (b === calc ? ' •' : ''), tip: a ? a.n + ' barras c.' + f(a.esp, 1) + ' cm · ' + a.faixa : '',
        onClick: () => this.setState(s => ({ n1Bit: Object.assign({}, s.n1Bit, { [k]: b === calc ? null : b }) })),
        bg: ativo ? '#1f2326' : '#fff', c: ativo ? '#fff' : '#1d1f21', bd: ativo ? '#1f2326' : 'rgba(29,31,33,.16)' };
    });
    const a = this.n1Alternativa(base, nome, atual);
    if (!a) return { temN1Alt: false, n1Chips: [], n1Info: '', n1InfoC: '#5d6166' };
    const alerta = !a.calc && a.faixa === 'REVER' ? ' · atenção: espaçamento fora do intervalo ' + f(base.entrada.armaduras.espacamento_longitudinal_min_cm, 0) + '–' + f(a.espMax, 0) + ' cm' : '';
    const n1Info = a.n + ' N1 Ø' + fb(a.bit) + ' c.' + f(a.esp, 1) + ' cm · As = ' + f(a.As, 2) + ' cm² (necessária ' + f(r.As_requerida_cm2, 2) + ' cm²) · transpasse calculado ' + f(a.lt, 0) + ' cm (adotado ' + f(((run.res.resultados || {})[nome] || {}).transpasse_cm, 0) + ' cm, o maior entre os solos) · espaçamento ' + a.faixa + alerta
      + (a.calc ? ' · bitola do cálculo (•)' : ' · quantitativos, resumo, relatório e Excel já usam Ø' + fb(a.bit) + ' neste solo');
    return { temN1Alt: true, n1Chips, n1Info, n1InfoC: a.faixa === 'REVER' ? 'oklch(0.5 0.15 30)' : '#5d6166' };
  }
  ft() { return this.MOTORES[this.state.fundTipo] ? this.state.fundTipo : 'tsb'; }
  defGeoTB(nome, i) { const L = { I: 4, II: 4.6, III: 5.6, IV: 6.6, V: 7.7 }; return { diametro_m: 1, diametro_base_m: 2, comprimento_enterrado_m: L[nome] || 5, altura_rodape_m: 0.2, angulo_base_graus: 60, afloramento_min_m: 0.3, afloramento_max_m: 1.8, profundidade_tensao_admissivel: 'fuste' }; }
  tbDe(F) { return Object.assign({ geoT: {}, afl: { min: 30, max: 180, passo: 10 }, nivel: 0 }, F.tb || {}); }
  geoTB(F, nome, tipId, i) { const tb = this.tbDe(F), g = (tb.geoT[tipId] || {})[nome]; return Object.assign(this.defGeoTB(nome, i), g || {}); }

  // ---------- Python (Pyodide em Web Worker — não trava a página) ----------
  async lerMotor(arq, glob) {
    let code = null;
    try { const r = await fetch('motor/' + arq + '?v=' + Date.now()); if (r.ok) code = await r.text(); } catch (e) {}
    if (!code || code.indexOf('def rodar') < 0) { for (let i = 0; i < 150 && !window[glob]; i++) await new Promise(r => setTimeout(r, 100)); code = window[glob]; }
    if (!code) throw new Error('Motor ' + arq + ' não encontrado');
    return code;
  }
  async initPy() {
    if (this._worker) { try { this._worker.terminate(); } catch (e) {} }
    this._pend = {}; this.motores = {};
    this.setState({ py: 'carregando', pyMsg: 'Iniciando o Python…', motOk: {}, dxfOk: false, dxfErro: '' });
    try {
      const M = this.MOTORES, lista = [];
      const ordem = Object.keys(M).filter(k => !M[k].lazy).concat(Object.keys(M).filter(k => M[k].lazy));
      this._codigoMotor = this._codigoMotor || {};
      for (const k of ordem) { const code = await this.lerMotor(M[k].arq, M[k].glob); this._codigoMotor[k] = code; lista.push({ k, nome: M[k].nome, pkgs: M[k].pkgs || [], code }); }
      try {                                                   // desenho DXF (ezdxf): motor auxiliar, não aparece nas abas de fundação
        const web = /^https?:/.test(location.protocol), alvos = (web ? [new URL('modelo/ezdxf-1.4.5-py3-none-any.whl', location.href).href] : []).concat(['ezdxf']);
        const init = 'import micropip\nerro = None\nfor alvo in ' + JSON.stringify(alvos) + ':\n    try:\n        await micropip.install(alvo)\n        erro = None\n        break\n    except Exception as e:\n        erro = e\nif erro:\n    raise erro\n';
        lista.push({ k: 'dxf', nome: 'Desenho DXF', pkgs: ['micropip'], init, code: await this.lerMotor('desenho_dxf.py', 'MOTOR_DESENHO_DXF') });
      } catch (e) { this.setState({ dxfErro: String((e && e.message) || e) }); }
      const src = "\nlet py = null; const mot = {};\nself.onmessage = async (ev) => {\n  const m = ev.data;\n  if (m.type === 'init') {\n    try {\n      self.postMessage({ type: 'status', msg: 'Baixando o Python (Pyodide)…' });\n      importScripts('https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js');\n      py = await loadPyodide();\n      self.postMessage({ type: 'status', msg: 'Carregando numpy…' });\n      await py.loadPackage('numpy');\n      for (const x of m.motores) {\n        try {\n          self.postMessage({ type: 'status', msg: 'Carregando ' + x.nome.toLowerCase() + '…' });\n          if (x.pkgs && x.pkgs.length) await py.loadPackage(x.pkgs);\n          if (x.init) await py.runPythonAsync(x.init);\n          const ns = py.globals.get('dict')();\n          py.runPython(x.code, { globals: ns });\n          mot[x.k] = ns.get('rodar');\n          self.postMessage({ type: 'motor', k: x.k });\n        } catch (e) { self.postMessage({ type: 'motorErro', k: x.k, erro: String((e && e.message) || e) }); }\n      }\n      self.postMessage({ type: 'fim' });\n    } catch (e) { self.postMessage({ type: 'erro', erro: String((e && e.message) || e) }); }\n  } else if (m.type === 'run') {\n    const log = [];\n    try {\n      py.setStdout({ batched: t => log.push(t) });\n      const out = mot[m.k](m.json);\n      self.postMessage({ type: 'res', id: m.id, out, log });\n    } catch (e) { self.postMessage({ type: 'res', id: m.id, erro: String((e && e.message) || e), log }); }\n  }\n};";
      const w = new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' })));
      this._worker = w;
      w.onmessage = ev => {
        const m = ev.data;
        if (m.type === 'status') this.setState({ pyMsg: m.msg });
        else if (m.type === 'motor' && m.k === 'dxf') { this.motores.dxf = true; this.setState({ dxfOk: true, pyMsg: Object.keys(this.motores).filter(q => q !== 'dxf').length + ' de ' + ordem.length + ' motores carregados' }); }
        else if (m.type === 'motor') { this.motores[m.k] = true; this.setState(st => ({ py: 'pronto', motOk: Object.assign({}, st.motOk, { [m.k]: true }), pyMsg: Object.keys(this.motores).filter(q => q !== 'dxf').length + ' de ' + ordem.length + ' motores carregados' })); }
        else if (m.type === 'motorErro' && m.k === 'dxf') this.setState({ dxfErro: String(m.erro).split('\n').filter(Boolean).slice(-1)[0], pyMsg: Object.keys(this.motores).filter(q => q !== 'dxf').length + ' de ' + ordem.length + ' motores carregados' });
        else if (m.type === 'motorErro') this.setState({ pyMsg: M[m.k].nome + ' indisponível: ' + String(m.erro).split('\n').filter(Boolean).slice(-1)[0] });
        else if (m.type === 'fim') this.setState({ py: Object.keys(this.motores).length ? 'pronto' : 'erro' });
        else if (m.type === 'erro') this.setState({ py: 'erro', pyMsg: /importScripts|pyodide\.js|NetworkError|Failed to fetch/i.test(String(m.erro)) ? 'Não foi possível baixar o Python (Pyodide). Verifique a conexão com a internet e tente novamente.' : String(m.erro).split('\n').filter(Boolean).slice(-1)[0] });
        else if (m.type === 'res') { const p = this._pend[m.id]; if (p) { delete this._pend[m.id]; p(m); } }
      };
      w.onerror = e => this.setState({ py: 'erro', pyMsg: 'Falha no processo do Python: ' + (e.message || 'erro') });
      w.postMessage({ type: 'init', motores: lista });
    } catch (e) {
      this.setState({ py: 'erro', pyMsg: String((e && e.message) || e).split('\n').filter(Boolean).slice(-1)[0] });
    }
  }
  rodarMotor(k, json) {
    return new Promise(res => {
      const id = 'j' + Date.now() + Math.random();
      const to = setTimeout(() => { delete this._pend[id]; res({ erro: 'Cálculo excedeu 90 s e foi interrompido. Verifique as entradas (unidades de G, dimensões). O Python será reiniciado.', timeout: true }); }, 90000);
      this._pend[id] = m => { clearTimeout(to); res(m); };
      this._worker.postMessage({ type: 'run', id, k, json });
    });
  }
  componentWillUnmount() { if (this._worker) try { this._worker.terminate(); } catch (e) {} }

  // ---------- utilitários ----------
  // Aceita o formato brasileiro: "60.722" = 60722, "1.234,5" = 1234,5, "0,6" = 0,6.
  // Ponto só vira separador de milhar quando separa grupos exatos de 3 dígitos
  // e o número não começa com zero; "736.4", "0.25" e "1.15" continuam decimais.
  num(v) {
    if (typeof v === 'number') return v;
    let s = String(v == null ? '' : v).trim().replace(/\s+/g, '');
    if (s === '') return NaN;
    if (s.indexOf(',') >= 0) s = s.replace(/\./g, '').replace(',', '.');
    else if (/^[-+]?[1-9]\d{0,2}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '');
    return Number(s);
  }
  lista(v) { return String(v || '').split(/[;\s]+|,\s+/).map(x => this.num(x)).filter(x => !isNaN(x)); }
  fmt(v, d) {
    if (v === null || v === undefined || v === '') return '—';
    if (typeof v !== 'number') return String(v);
    if (d === undefined) d = 2;
    return v.toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
  }
  setIn(o, p, v) {
    if (!p.length) return v;
    const k = p[0], c = Array.isArray(o) ? o.slice() : Object.assign({}, o);
    c[k] = this.setIn(o ? o[k] : undefined, p.slice(1), v);
    return c;
  }
  upd(path, v) { this.setState(s => this.setIn(s, path, v)); }
  updFund(sub, v) {
    this.setState(s => {
      const id = s.torreId, f = s.fund[id] || this.defFund();
      return { fund: Object.assign({}, s.fund, { [id]: this.setIn(f, sub, v) }) };
    });
  }
  torre() { return this.state.torres.find(t => t.id === this.state.torreId) || this.state.torres[0]; }
  tIdx() { const i = this.state.torres.findIndex(t => t.id === this.state.torreId); return i < 0 ? 0 : i; }
  fundAtual() { return this.state.fund[this.torre().id] || this.defFund(); }
  tipsDaTorre(T) { return this.state.tipificacoes.filter(x => (T.tips || []).indexOf(x.id) >= 0); }
  tipFund() { const T = this.torre(), l = this.tipsDaTorre(T), id = this.state.tipFund[T.id]; return l.find(x => x.id === id) || l[0] || null; }
  tipEdit() { return this.state.tipificacoes.find(x => x.id === this.state.tipSel) || this.state.tipificacoes[0]; }
  sisAtual() { return this.fundAtual().sistema || 'ort'; }
  chip(on) { return { bg: on ? '#1f2326' : '#fff', c: on ? '#fff' : '#1d1f21', bd: on ? '#1f2326' : 'rgba(29,31,33,.18)' }; }
  togTip(tid, torreId) { this.setState(st => ({ torres: st.torres.map(t => { if (t.id !== torreId) return t; const cur = t.tips || [], has = cur.indexOf(tid) >= 0; return Object.assign({}, t, { tips: has ? cur.filter(x => x !== tid) : cur.concat([tid]) }); }) })); }
  cor(st) {
    if (st === 'ATENDE' || st === 'IDEAL' || st === 'OK') return 'oklch(0.48 0.12 150)';
    if (st === 'REVER' || st === 'ERRO') return 'oklch(0.52 0.16 30)';
    if (st === 'ACEITÁVEL') return 'oklch(0.55 0.12 75)';
    return '#1d1f21';
  }
  geoDe(F, nome, tipId) { const gt = (F.geoT && F.geoT[tipId]) || {}, g0 = F.geo || {}; return gt[nome] || g0[nome] || g0[Object.keys(g0)[0]] || { diametro_m: 0.6, comprimento_enterrado_m: 5, afloramento_min_m: 2, afloramento_max_m: 3.5 }; }
  stubCalc(st) {
    const n = x => this.num(x), hv = n(st.altura_vertical_mm), o = {};
    for (const [dir, k] of [['real', 'secante_beta_real'], ['transversal', 'secante_alfa_transversal'], ['longitudinal', 'secante_alfa_longitudinal']]) {
      const s = n(st[k]); if (!(s >= 1)) return null;
      const a = Math.acos(1 / s), dig = n(st[{ real: 'e_real_mm', transversal: 'e_trans_mm', longitudinal: 'e_long_mm' }[dir]]);
      o['ang_' + dir] = a * 180 / Math.PI; o['proj_' + dir] = isNaN(dig) ? hv * Math.tan(a) : dig; o['dig_' + dir] = !isNaN(dig);
    }
    o.inc = Math.trunc(o.proj_real / hv * 100000) / 1000;
    o.x = o.inc / 100 * (n(st.altura_enterrada_mm) - n(st.nivel_concreto_mm)) / 2;
    return o;
  }
  fld(val, set, label, unit) { return { label, unit: unit || '', value: val == null ? '' : String(val), onChange: e => set(e.target.value) }; }
  sel(value, opts, onChange, w) {
    return React.createElement('select', { value, onChange: e => onChange(e.target.value), style: { height: 30, minWidth: w || 140, padding: '0 8px', border: '1px solid rgba(29,31,33,.16)', borderRadius: 4, background: '#fff', font: "500 12.5px 'IBM Plex Mono',monospace" } },
      opts.map(o => React.createElement('option', { key: o.v, value: o.v }, o.t)));
  }

  // ---------- montar entrada / rodar ----------
  montarEntrada() {
    const T = this.torre(), F = this.fundAtual(), n = x => this.num(x), bad = [], M = this.state.mat, tip = this.tipFund(), sis = this.sisAtual();
    const chk = (v, nome) => { const x = n(v); if (isNaN(x)) bad.push(nome); return x; };
    const stub = { codigo: String(T.stub.codigo || '') };
    // E real / transversal / longitudinal e e2 são opcionais: em branco, o motor calcula pela secante (e2 = 0)
    const OPC = ['e_real_mm', 'e_trans_mm', 'e_long_mm', 'e_horiz_mm'];
    Object.keys(T.stub).forEach(k => { if (k === 'codigo') return; if (OPC.indexOf(k) >= 0 && String(T.stub[k] == null ? '' : T.stub[k]).trim() === '') { stub[k] = null; return; } stub[k] = chk(T.stub[k], 'stub.' + k); });
    const materiais = { fck_mpa: chk(M.fck_mpa, 'fck'), fyk_mpa: chk(M.fyk_mpa, 'fyk'), gamma_aco: chk(M.gamma_aco, 'γs'), gamma_concreto: chk(M.gamma_concreto_tubulao, 'γc tubulão'), peso_especifico_concreto_kgf_m3: chk(M.peso_especifico_concreto_kgf_m3, 'γ concreto'), peso_especifico_aco_kgf_m3: chk(M.peso_especifico_aco_kgf_m3, 'γ aço'), cobrimento_cm: chk(M.cobrimento_cm, 'cobrimento'), coef_geotecnico: chk(M.coef_geotecnico, 'γf geotécnico'), coef_estrutural: chk(M.coef_estrutural, 'γf estrutural') };
    if (!tip) bad.push('estrutura sem tipificação de solo');
    const calcOff = (F.calcSolos && tip && F.calcSolos[tip.id]) || {};
    const solos = (tip ? tip.solos : []).map((s, ordem) => ({ s, ordem })).filter(x => this.ft() === 'sap' || calcOff[x.s.nome] !== false).map(({ s, ordem }) => ({ ordem, nome: String(s.nome), gamma_kgf_m3: chk(s.gamma_kgf_m3, 'γ solo ' + s.nome), phi_graus: chk(s.phi_graus, 'φ solo ' + s.nome), coesao_kgf_m2: chk(s.coesao_kgf_m2, 'c solo ' + s.nome), aderencia_kgf_cm2: chk(s.aderencia_kgf_cm2, 'aderência solo ' + s.nome), submerso: !!s.submerso }));
    const geometrias = {};
    const ft = this.ft(), TBd = this.tbDe(F);
    if (ft === 'tcb') solos.forEach(s => { const g = this.geoTB(F, s.nome, tip && tip.id, s.ordem); geometrias[s.nome] = { profundidade_tensao_admissivel: g.profundidade_tensao_admissivel === 'total' ? 'total' : 'fuste' }; ['diametro_m', 'diametro_base_m', 'comprimento_enterrado_m', 'altura_rodape_m', 'angulo_base_graus', 'afloramento_min_m', 'afloramento_max_m'].forEach(k => geometrias[s.nome][k] = chk(g[k], k + ' solo ' + s.nome)); });
    else solos.forEach(s => { const g = this.geoDe(F, s.nome, tip && tip.id); geometrias[s.nome] = {}; ['diametro_m', 'comprimento_enterrado_m', 'afloramento_min_m', 'afloramento_max_m'].forEach(k => geometrias[s.nome][k] = chk(g[k], k + ' solo ' + s.nome)); });
    const cg = (arr, t) => arr.map((c, i) => ({ hipotese: String(c.hipotese), vertical_kgf: chk(c.vertical_kgf, t + ' ' + (i + 1)), transversal_kgf: chk(c.transversal_kgf, t + ' ' + (i + 1)), longitudinal_kgf: chk(c.longitudinal_kgf, t + ' ' + (i + 1)) }));
    const C = (T.cargas && T.cargas[sis]) || { compressao: [], tracao: [] }, sisNome = sis === 'ret' ? 'Retangulares' : 'Ortogonais';
    const a = F.arm;
    const fixa = (lst, v) => (lst.indexOf(+v) >= 0 ? [+v] : lst);
    const armaduras = { bitolas_longitudinais_disponiveis_mm: fixa(this.lista(a.longs), a.n1fix), bitolas_estribos_disponiveis_mm: fixa(this.lista(a.estr), a.n2fix) };
    ['espacamento_longitudinal_min_cm', 'espacamento_longitudinal_ideal_min_cm', 'espacamento_longitudinal_ideal_max_cm', 'espacamento_longitudinal_max_cm'].forEach(k => armaduras[k] = chk(a[k], k));
    // tabela de quantitativos: afloramentos de G mín a G máx de cada solo, sempre com passo de 10 cm
    const af = {};
    solos.forEach(s => {
      const g = geometrias[s.nome] || {}, mn = Math.round(g.afloramento_min_m * 100), mx = Math.round(g.afloramento_max_m * 100), l = [];
      if (isFinite(mn) && isFinite(mx) && mx >= mn) { for (let x = mn; x <= mx && l.length < 200; x += 10) l.push(x); if (l[l.length - 1] !== mx) l.push(mx); }
      af[s.nome] = l;
    });
    if (!C.compressao.length || !C.tracao.length) bad.push('cargas ' + sisNome.toLowerCase() + ' (mínimo 1 hipótese de compressão e 1 de tração)');
    if (tip && !solos.length) bad.push(tip.solos.length ? 'nenhum solo marcado para calcular' : 'tipificação sem solos');
    const L = this.state.linhas.find(l => l.id === T.linhaId);
    if (ft === 'sap') {
      const ss = [];
      (tip ? tip.solos : []).forEach(so => {
        const p = this.sapSolo(F, tip.id, so.nome); if (!p.calc) return;
        const o = { nome: String(so.nome), gamma: chk(so.gamma_kgf_m3, 'γ solo ' + so.nome), phi: chk(so.phi_graus, 'φ solo ' + so.nome), coesao: chk(so.coesao_kgf_m2, 'c solo ' + so.nome), solo_cimento: p.solo_cimento === 'Sim' ? 'Sim' : 'Não' };
        ['sigma_adm', 'gamma_sc', 'A', 'a', 'La', 'Lb', 'Lf', 'gmin', 'gmax', 'barra_base_mm', 'barra_fuste_mm', 'barras_extra_base'].forEach(k => o[k] = chk(p[k], k + ' solo ' + so.nome));
        ss.push(o);
      });
      if (tip && !ss.length) bad.push('nenhum solo marcado para calcular');
      const e2 = { nome_torre: T.nome, tipo_fundacao: 'S', stub, stub_sapata: { h_mm: stub.altura_real_mm, H_mm: stub.altura_vertical_mm, enterrado_vertical_mm: stub.altura_enterrada_mm, nivel_concreto_mm: stub.nivel_concreto_mm, sec_beta: stub.secante_beta_real, sec_alfa_long: stub.secante_alfa_longitudinal, sec_alfa_trans: stub.secante_alfa_transversal },
        materiais: { fck_mpa: materiais.fck_mpa, fck_kgf_cm2: materiais.fck_mpa * 10, fyk_kgf_cm2: materiais.fyk_mpa * 10, gamma_c: chk(M.gamma_concreto_demais, 'γc demais'), gamma_s: materiais.gamma_aco, gamma_concreto: materiais.peso_especifico_concreto_kgf_m3, gamma_aco: materiais.peso_especifico_aco_kgf_m3, cob_cm: materiais.cobrimento_cm },
        coef_geo: materiais.coef_geotecnico, coef_estr: materiais.coef_estrutural, solos: ss, geometrias: {}, cargas_compressao: cg(C.compressao, 'compressão'), cargas_tracao: cg(C.tracao, 'tração'),
        tipificacao: tip ? tip.nome : '', sistema_cargas: sisNome, linha: L ? L.nome : '' };
      if (bad.length) e2.__erro = 'Valores inválidos: ' + bad.slice(0, 6).join(', ') + (bad.length > 6 ? '…' : '');
      return e2;
    }
    const e = { nome_torre: T.nome, tipo_fundacao: ft === 'tcb' ? 'TB' : 'T', stub, materiais, solos, geometrias, cargas_compressao: cg(C.compressao, 'compressão'), cargas_tracao: cg(C.tracao, 'tração'), armaduras, afloramentos_cm: af, excentricidade_horizontal_mm: stub.e_horiz_mm != null ? stub.e_horiz_mm : 0, acrescimo_nivelamento_n1_m: ft === 'tcb' ? chk(TBd.nivel, 'nivelamento N1') : 0, tipificacao: tip ? tip.nome : '', sistema_cargas: sisNome, linha: L ? L.nome : '' };
    if (bad.length) e.__erro = 'Valores inválidos: ' + bad.slice(0, 6).join(', ') + (bad.length > 6 ? '…' : '');
    return e;
  }
  async calcular() {
    if (this.state.rodando || !this._worker || !this.motores || !this.motores[this.ft()]) return;
    const entrada = this.montarEntrada();
    if (entrada.__erro) { this.setState({ erro: entrada.__erro }); return; }
    this.setState({ rodando: true, erro: null });
    await new Promise(r => setTimeout(r, 30));
    let log = [];
    try {
      const ft = this.ft();
      const m = await this.rodarMotor(ft, JSON.stringify(entrada));
      log = m.log || [];
      if (m.timeout) { this.initPy(); throw new Error(m.erro); }
      if (m.erro) throw new Error(m.erro);
      const res = JSON.parse(m.out);
      const T = this.torre();
      const run = { id: 'r' + Date.now(), ft, torreId: T.id, torreNome: T.nome, tipo: this.MOTORES[ft].nome, t: Date.now(), entrada, res, log, tipId: (this.tipFund() || {}).id, tipNome: entrada.tipificacao, sistema: entrada.sistema_cargas, linhaNome: entrada.linha };
      this.setState(s => ({ rodando: false, runs: [run].concat(s.runs).slice(0, 15), runAtivo: run.id, soloVis: s.soloVis }));
      // no celular o resultado fica abaixo das entradas: leva a tela até ele
      if (window.matchMedia && window.matchMedia('(max-width: 860px)').matches) setTimeout(() => { const el = document.querySelector('.res-col'); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 80);
    } catch (e) {
      const m = String((e && e.message) || e).split('\n').map(x => x.trim()).filter(Boolean);
      this.setState({ rodando: false, erro: m.slice(-1)[0] || 'Erro no Python' });
    }
  }

  // ---------- resultados ----------
  runAtual() {
    const id = this.torre().id, tip = this.tipFund(), tid = tip && tip.id, ft = this.ft(), rs = this.state.runs.filter(r => r.torreId === id && (r.ft || 'tsb') === ft && (!r.tipId || r.tipId === tid));
    return this.runEfetivo(rs.find(r => r.id === this.state.runAtivo) || rs[0] || null);
  }
  geralSolo(r) {
    if (!r) return 'ERRO';
    if (r.sap) return r.situacao;
    const ok = ['compressao', 'tombamento', 'arrancamento', 'cisalhamento'].every(k => r[k] === 'ATENDE') && r.faixa_espacamento_n1 !== 'REVER';
    return ok ? 'ATENDE' : 'REVER';
  }
  resumoData(run) {
    const f = this.fmt.bind(this);
    if (run.ft === 'sap') return run.res.solos.map(nome => {
      const r = run.res.resultados[nome];
      if (!r) return { solo: nome, geral: 'ERRO', cells: [] };
      const fs = (v, st, s0) => ({ t: 'FS ' + f(v), s: (s0 ? s0 + ' · ' : '') + st, c: this.cor(st) });
      return { solo: nome, geral: this.geralSolo(r), cells: [
        fs(r.FS_compressao_min, r.compressao, 'σb ' + f(r.sigma_borda_max)), fs(r.FS_deslizamento_min, r.deslizamento), fs(r.FS_arrancamento_min, r.arrancamento), fs(r.FS_tombamento_min, r.tombamento), fs(r.FS_puncao_min, r.puncao),
        { t: r.N1_txt, s: 'N2 ' + r.N2_txt, c: '#5d6166' }, { t: r.base_txt, s: 'rigidez ' + r.rigidez, c: this.cor(r.rigidez) }] };
    });
    return run.res.solos.map(nome => {
      const r = run.res.resultados[nome];
      if (!r) return { solo: nome, geral: 'ERRO', cells: [] };
      return {
        solo: nome, geral: this.geralSolo(r), cells: [
          { t: f(r.sigma_solicitante_kgf_cm2) + ' / ' + f(r.sigma_admissivel_kgf_cm2), s: 'kgf/cm² · ' + r.compressao, c: this.cor(r.compressao) },
          { t: 'FS ' + f(r.fs_tombamento), s: r.tombamento, c: this.cor(r.tombamento) },
          { t: 'FS ' + f(r.fs_arrancamento), s: r.arrancamento, c: this.cor(r.arrancamento) },
          { t: 'FS ' + f(r.fs_cisalhamento), s: r.cisalhamento, c: this.cor(r.cisalhamento) },
          { t: r.quantidade_barras + ' Ø ' + f(r.bitola_longitudinal_mm, 1), s: 's = ' + f(r.espacamento_longitudinal_cm, 1) + ' cm · ' + r.faixa_espacamento_n1, c: this.cor(r.faixa_espacamento_n1) },
          { t: 'Ø ' + f(r.bitola_estribo_adotada_mm, 1) + ' c/' + f(r.espacamento_estribo_adotado_cm, 0), s: 'Vsw ' + f(r.Vsw_kgf, 0) + ' kgf', c: '#5d6166' },
          { t: f(r.transpasse_cm, 0) + ' cm', s: 'transpasse · maior dos solos', c: '#5d6166' }]
      };
    });
  }
  defsTabelas(run) {
    if (run && run.ft === 'sap') return this.defsSap();
    const TB = run && run.ft === 'tcb';
    const d = this.defsBase();
    if (TB) {
      d.verif[0][1] = [['D_m', 'Diâmetro do fuste Df', 'm', 2], ['Db_m', 'Diâmetro da base Db', 'm', 2], ['La_m', 'Altura do alargamento La', 'm', 2], ['Lb_m', 'Altura do rodapé Lb', 'm', 2], ['Lf_m', 'Fuste reto Lf', 'm', 2], ['L_enterrado_m', 'Comprimento enterrado', 'm', 2], ['profundidade_admissivel_m', 'Profundidade p/ σadm', 'm', 2], ['comprimento_atrito_m', 'Trecho de atrito (L − 1,5·Db)', 'm', 2]].concat(d.verif[0][1].slice(2));
      d.verif[2][1] = [['tracao_solicitante_kgf', 'Tração solicitante', 'kgf', 1], ['resistencia_base_kgf', 'Resistência da base', 'kgf', 1], ['resistencia_fuste_kgf', 'Resistência do fuste', 'kgf', 1], ['peso_proprio_min_kgf', 'Peso próprio (G mín)', 'kgf', 1]].concat(d.verif[2][1].slice(1));
    }
    return d;
  }
  defsBase() {
    return {
      verif: [
        ['Verificação à compressão', [['D_m', 'Diâmetro', 'm', 2], ['L_enterrado_m', 'Comprimento enterrado', 'm', 2], ['sigma_solicitante_kgf_cm2', 'Tensão solicitante', 'kgf/cm²', 2], ['sigma_admissivel_kgf_cm2', 'Tensão admissível', 'kgf/cm²', 2], ['compressao', 'Situação', '', null]]],
        ['Verificação ao tombamento', [['momento_solicitante_kgfm', 'Momento solicitante', 'kgf·m', 1], ['momento_resistente_kgfm', 'Momento resistente', 'kgf·m', 1], ['fs_tombamento', 'FS', '', 2], ['tombamento', 'Situação', '', null]]],
        ['Verificação ao arrancamento (Grenoble)', [['tracao_solicitante_kgf', 'Tração solicitante', 'kgf', 1], ['resistencia_arrancamento_kgf', 'Resistência ao arrancamento', 'kgf', 2], ['fs_arrancamento', 'FS', '', 2], ['arrancamento', 'Situação', '', null]]]],
      arm: [
        ['Armadura longitudinal — N1', [['hipotese_compressao_n1', 'Hipótese crítica compressão', '', null], ['Nd_compressao_kgf', 'Nd compressão', 'kgf', 0], ['Md_compressao_kgfm', 'Md compressão', 'kgf·m', 0], ['hipotese_tracao_n1', 'Hipótese crítica tração', '', null], ['Nd_tracao_kgf', 'Nd tração', 'kgf', 0], ['Md_tracao_kgfm', 'Md tração', 'kgf·m', 0], ['nu', 'ν — convenção do ábaco (referência)', '', 3], ['mu', 'μ — convenção do ábaco (referência)', '', 3], ['omega', 'ω (envoltória)', '', 3], ['omega_abaco', 'ω pelo ábaco (referência)', '', 3], ['rho_percentual', 'ρ', '%', 3], ['As_calculada_cm2', 'As calculada', 'cm²', 2], ['As_minima_cm2', 'As mínima', 'cm²', 2], ['As_requerida_cm2', 'As requerida', 'cm²', 2], ['As_adotada_cm2', 'As adotada', 'cm²', 2], ['bitola_longitudinal_mm', 'Bitola escolhida', 'mm', 1], ['quantidade_minima_por_area', 'Nº mínimo por área', '', 0], ['quantidade_barras', 'Nº adotado de barras', '', 0], ['espacamento_longitudinal_cm', 'Espaçamento', 'cm', 1], ['faixa_espacamento_n1', 'Classificação', '', null], ['transpasse_calculado_cm', 'Transpasse calculado (deste solo)', 'cm', 0], ['transpasse_cm', 'Transpasse adotado (maior entre os solos)', 'cm', 0], ['metodo_n1', 'Método de cálculo', '', null], ['caso_governante_n1', 'Hipótese que governa As', '', null], ['hipotese_verificacao_n1', 'Hipótese de maior Md/MRd (barras adotadas)', '', null], ['MRd_n1_kgfm', 'MRd com as barras adotadas', 'kgf·m', 0], ['utilizacao_n1', 'Utilização Md / MRd', '', 2]]],
        ['Cisalhamento e armadura transversal — N2', [['Vd_kgf', 'Vd', 'kgf', 1], ['Vc_kgf', 'Vc', 'kgf', 0], ['Vsw_phi6_3_15cm_kgf', 'Vsw Ø6,3 — s=15 cm', 'kgf', 0], ['Vsw_phi6_3_10cm_kgf', 'Vsw Ø6,3 — s=10 cm', 'kgf', 0], ['Vsw_phi8_15cm_kgf', 'Vsw Ø8 — s=15 cm', 'kgf', 0], ['Vsw_phi8_10cm_kgf', 'Vsw Ø8 — s=10 cm', 'kgf', 0], ['bitola_estribo_adotada_mm', 'Bitola adotada', 'mm', 1], ['espacamento_estribo_adotado_cm', 'Espaçamento adotado', 'cm', 0], ['Vsw_kgf', 'Vsw adotado', 'kgf', 0], ['criterio_Vsw_maior_Vd', 'Vsw > Vd', '', null], ['Vrd3_kgf', 'Vrd3', 'kgf', 0], ['Vrd2_kgf', 'Vrd2', 'kgf', 0], ['fs_cisalhamento', 'FS', '', 2], ['cisalhamento', 'Situação final', '', null]]]]
    };
  }
  tabelaT(run, titulo, campos) {
    const solos = run.res.solos.filter(n => run.res.resultados[n]);
    const head = [{ t: 'Grandeza', al: 'left' }, { t: 'Unid.', al: 'left' }].concat(solos.map(n => ({ t: 'Solo ' + n, al: 'right' })));
    const rows = campos.map(([k, lab, un, d]) => ({
      cells: [{ t: lab, al: 'left', c: '#3d4146', w: 400 }, { t: un, al: 'left', c: '#8a8e93', w: 400 }].concat(solos.map(n => {
        const v = run.res.resultados[n][k]; const isS = typeof v === 'string';
        return { t: d === null ? String(v) : this.fmt(v, d), al: 'right', c: isS ? this.cor(v) : '#1d1f21', w: isS ? 600 : 400 };
      }))
    }));
    return { titulo, head, rows, cols: 'minmax(190px,1.6fr) 64px repeat(' + solos.length + ',minmax(92px,1fr))', minW: (260 + solos.length * 100) + 'px' };
  }
  quantTabela(run, nome) {
    const q = run.res.quantitativos[nome]; if (!q) return null;
    if (run.ft === 'sap') {
      const cs = [['G_cm', 'G (cm)', 0], ['H_m', 'H (m)', 2], ['P_m', 'P (m)', 2], ['concreto_m3', 'Concreto (m³)', 2], ['escavacao_m3', 'Escavação (m³)', 2], ['reaterro_m3', 'Reaterro (m³)', 2], ['N1_unit_m', 'Compr. unit. (m)', 2], ['N1_qtd', 'Qtd.', 0], ['N1_kg', 'Peso (kgf)', 1], ['N2_qtd', 'Qtd.', 0], ['N2_kg', 'Peso (kgf)', 1], ['base_kg', 'Base (kgf)', 1], ['aco_total_kg', 'Total (kgf)', 1]];
      return { titulo: 'TABELA SAPATA — ' + run.torreNome + '-S-' + nome + ' — POR FUNDAÇÃO', cols: 'repeat(13,minmax(80px,1fr))', minW: '1100px',
        groups: [{ t: 'Dimensões', span: 3 }, { t: 'Volumes', span: 3 }, { t: q.n1, span: 3 }, { t: q.n2, span: 2 }, { t: 'Peso', span: 2 }],
        head: cs.map(c => ({ t: c[1], al: 'right' })),
        rows: q.linhas.map(l => ({ cells: cs.map((c, i) => ({ t: this.fmt(l[c[0]], c[2]), al: 'right', c: i === 0 || i === 12 ? '#1d1f21' : '#3d4146', w: i === 0 || i === 12 ? 600 : 400 })) })) };
    }
    const TB = run.ft === 'tcb';
    const cols = [['G_cm', 'G (cm)', 0], ['H_m', 'H (m)', 2]].concat(TB ? [['P_fuste_m', 'P fuste (m)', 2]] : []).concat([['concreto_m3', 'Concreto (m³)', 2], ['escavacao_m3', 'Escavação (m³)', 2], ['n1_comp_unit_m', 'Compr. unit. (m)', 2], ['n1_comp_total_m', 'Compr. total (m)', 0], ['n1_peso_kgf', 'Peso (kgf)', 0], ['n2_quantidade', 'Quantidade', 0], ['n2_comp_total_m', 'Compr. total (m)', 0], ['n2_peso_kgf', 'Peso (kgf)', 0], ['peso_total_kgf', 'Total (kgf)', 0]]);
    const nc = cols.length;
    return {
      titulo: 'TABELA ' + (run.tipo || 'Tubulão sem base').toUpperCase() + ' — ' + run.torreNome + '-' + run.entrada.tipo_fundacao + '-' + nome + ' — POR FUNDAÇÃO',
      cols: 'repeat(' + nc + ',minmax(84px,1fr))', minW: '1000px',
      groups: [{ t: 'Dimensões', span: TB ? 3 : 2 }, { t: 'Volumes', span: 2 }, { t: q.n1, span: 3 }, { t: q.n2, span: 3 }, { t: 'Peso', span: 1 }],
      head: cols.map(c => ({ t: c[1], al: 'right' })),
      rows: q.linhas.map(l => ({ cells: cols.map((c, i) => ({ t: this.fmt(l[c[0]], c[2]), al: 'right', c: i === 0 || i === nc - 1 ? '#1d1f21' : '#3d4146', w: i === 0 || i === nc - 1 ? 600 : 400 })) }))
    };
  }

  // ---------- desenho ----------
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

  // ---------- exportação ----------
  htmlRelatorio(run) {
    const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const tb = t => '<h3>' + esc(t.titulo) + '</h3><table><tr>' + t.head.map(x => '<th>' + esc(x.t) + '</th>').join('') + '</tr>' + t.rows.map(r => '<tr>' + r.cells.map(c => '<td>' + esc(c.t) + '</td>').join('') + '</tr>').join('') + '</table>';
    const rs = this.resumoData(run);
    const resumo = { titulo: 'Resumo por solo', head: ['Solo', 'Situação', 'Compressão σsol/σadm', 'Tombamento', 'Arrancamento', 'Cisalhamento', 'N1', 'N2', 'Transpasse'].map(t => ({ t })), rows: rs.map(r => ({ cells: [{ t: r.solo }, { t: r.geral }].concat(r.cells.map(c => ({ t: c.t + ' (' + c.s + ')' }))) })) };
    const d = this.defsTabelas(run), all = [resumo];
    d.verif.concat(d.arm).forEach(([t, c]) => all.push(this.tabelaT(run, t, c)));
    run.res.solos.forEach(n => { const q = this.quantTabela(run, n); if (q) all.push({ titulo: q.titulo + '  |  ' + q.groups[2].t + '  |  ' + q.groups[3].t, head: q.head, rows: q.rows }); });
    const cab = '<h2>' + esc(run.tipo || 'Tubulão sem base') + ' — Torre ' + esc(run.torreNome) + ' (' + esc(run.entrada.tipo_fundacao) + ')</h2><p>Stub ' + esc(run.entrada.stub.codigo) + ' · excentricidade vertical ' + this.fmt(run.res.excentricidade_vertical_mm, 3) + ' mm · calculado em ' + new Date(run.t).toLocaleString('pt-BR') + '</p>';
    return '<html><head><meta charset="utf-8"><style>body{font-family:Arial,sans-serif;font-size:10pt;color:#1d1f21;margin:18mm}h2{font-size:15pt;margin:0 0 4pt}h3{font-size:11pt;margin:16pt 0 5pt}table{border-collapse:collapse;width:100%;page-break-inside:avoid}th,td{border:1px solid #bbb;padding:3pt 5pt;font-size:8.5pt;text-align:right}th{background:#eee}td:first-child,th:first-child{text-align:left}p{color:#555;margin:0 0 8pt}</style></head><body>' + cab + all.map(tb).join('') + '</body></html>';
  }
  exportXls = () => {
    const run = this.runAtual(); if (!run) return;
    const blob = new Blob(['\ufeff' + this.htmlRelatorio(run)], { type: 'application/vnd.ms-excel' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
    a.download = (run.tipo || 'Tubulao sem base').normalize('NFD').replace(/[^\w ]/g, '').replace(/ /g, '_') + '_' + run.torreNome + '_' + run.entrada.tipo_fundacao + '.xls'; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
  // relatório em Word (.docx) editável
  exportDocx = async () => {
    const run = this.runAtual(); if (!run) return;
    if (!window.RelatorioDocx) { this.setState({ erro: 'modelo/relatorio.js não carregado' }); return; }
    if (this.state.gerandoDocx) return;
    this.setState({ gerandoDocx: true, erro: null });
    try {
      const blob = await window.RelatorioDocx(run, this.state.doc, window.LOGOS_RELATORIO || {}, this.figurasRelatorio(run));
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
      a.download = 'Memoria_' + (run.tipo || 'Tubulao sem base').normalize('NFD').replace(/[^\w ]/g, '').replace(/ /g, '_') + '_' + run.torreNome + '_' + run.entrada.tipo_fundacao + '.docx';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    } catch (e) { this.setState({ erro: 'Relatório Word: ' + (e.message || e) }); }
    finally { this.setState({ gerandoDocx: false }); }
  };
  // desenhos em DXF (uma prancha A1 por solo, em escala)
  exportDxf = async () => {
    const run = this.runAtual(); if (!run) return;
    if (!window.DxfFundacao) { this.setState({ erro: 'modelo/dxf.js não carregado' }); return; }
    if (!this.motores || !this.motores.dxf) { this.setState({ erro: this.state.dxfErro ? 'Desenho DXF indisponível: ' + this.state.dxfErro : 'O gerador de DXF (biblioteca ezdxf) ainda está carregando. Aguarde alguns segundos e tente de novo.' }); return; }
    if (this.state.gerandoDxf) return;
    this.setState({ gerandoDxf: true, erro: null });
    try {
      const T = this.state.torres.find(x => x.id === run.torreId) || this.torre(), G = window.DxfFundacao.GEOM_PADRAO, geom = {};
      Object.keys(G).forEach(k => { const v = parseFloat(String((T.geom || {})[k]).replace(',', '.')); geom[k] = isFinite(v) && (k === 'deflexao_graus' ? v >= 0 : v > 0) ? v : G[k]; });
      const txt = await window.DxfFundacao(run, this.state.doc, geom, json => this.rodarMotor('dxf', json));
      const blob = new Blob([txt], { type: 'application/dxf;charset=utf-8' });
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
      a.download = 'Desenho_' + (run.tipo || 'Tubulao sem base').normalize('NFD').replace(/[^\w ]/g, '').replace(/ /g, '_') + '_' + run.torreNome + '_' + run.entrada.tipo_fundacao + '.dxf';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    } catch (e) { this.setState({ erro: 'DXF: ' + (e.message || e) }); }
    finally { this.setState({ gerandoDxf: false }); }
  };
  exportPdf = () => {
    const run = this.runAtual(); if (!run) return;
    if (!window.RelatorioTubulao) { this.setState({ erro: 'modelo/relatorio.js não carregado' }); return; }
    try { this.setState({ preview: window.RelatorioTubulao(run, this.state.doc, window.LOGOS_RELATORIO || {}, this.figurasRelatorio(run)) }); }
    catch (e) { this.setState({ erro: 'Relatório: ' + (e.message || e) }); }
  };
  // corte e planta de cada solo, renderizados como SVG para o relatório
  figurasRelatorio(run) {
    const out = {};
    if (!window.ReactDOM || !ReactDOM.createRoot || !ReactDOM.flushSync) return out;
    const svg = el => {
      if (!el) return '';
      const d = document.createElement('div'), root = ReactDOM.createRoot(d);
      try { ReactDOM.flushSync(() => root.render(el)); return d.innerHTML; } catch (e) { return ''; } finally { setTimeout(() => root.unmount(), 0); }
    };
    (run.res.solos || []).filter(n => run.res.resultados[n]).forEach(n => {
      try { out[n] = { corte: svg(this.esquema(run, n)), planta: svg(this.planta(run, n)) }; } catch (e) { out[n] = {}; }
    });
    return out;
  }
  imprimir = () => { const w = this._frame && this._frame.contentWindow; if (w) { w.focus(); w.print(); } };

  // ---------- render ----------
  renderVals() {
    try { return this.renderVals0(); }
    catch (e) {
      console.error('Erro ao montar a tela, restaurando navegação:', e);
      if (!this._cura) {
        this._cura = 1;
        const st = this.state;
        Object.assign(this.state, { runAtivo: null, aba: 'resumo', soloVis: null, preview: null, cmpSel: [],
          torreId: st.torres && st.torres[0] ? st.torres[0].id : st.torreId,
          runs: (st.runs || []).filter(r => r && r.res && r.entrada && r.res.solos) });
        try { return this.renderVals0(); } catch (e2) { console.error(e2); }
        this._cura = 2;
        try { localStorage.setItem('fundacoes_app_v1_backup', JSON.stringify(st)); } catch (x) {}
        const d = this.defaults(); Object.assign(this.state, d, { doc: st.doc || d.doc });
        return this.renderVals0();
      }
      throw e;
    }
  }
  renderVals0() {
    this.componentDidUpdate();
    const s = this.state, T = this.torre(), ti = this.tIdx(), F = this.fundAtual(), f = this.fmt.bind(this);
    const tela = s.tela, go = t => () => this.setState({ tela: t });
    const navDef = [['estruturas', 'Estruturas', s.torres.length], ['solos', 'Solos', s.tipificacoes.length], ['materiais', 'Materiais', ''], ['fundacoes', 'Fundações', ''], ['comparar', 'Comparar', s.runs.length || ''], ['documento', 'Documento', '']];
    const nav = navDef.map(([id, label, count]) => ({ label, count: String(count), onClick: go(id), bg: tela === id ? 'rgba(255,255,255,.1)' : 'transparent', c: tela === id ? '#fff' : '#c9ccce' }));
    const tipF = this.tipFund(), sis = this.sisAtual(), tipE = this.tipEdit(), teI = s.tipificacoes.indexOf(tipE), linhaT = s.linhas.find(l => l.id === T.linhaId) || s.linhas[0], liI = s.linhas.indexOf(linhaT);
    const titulos = { estruturas: ['Estruturas', 'Linhas, estruturas, stub e cargas máximas — base para todas as fundações'], solos: ['Solos', 'Tipificações de solo — cada estrutura pode pertencer a mais de uma'], materiais: ['Materiais', 'Características dos materiais e coeficientes'], fundacoes: ['Fundações · ' + this.MOTORES[this.ft()].nome, (linhaT ? linhaT.nome + ' · ' : '') + 'Torre ' + T.nome + ' · ' + (tipF ? tipF.nome : 'sem tipificação') + ' · cargas ' + (sis === 'ret' ? 'retangulares' : 'ortogonais')], comparar: ['Comparar', 'Cálculos salvos lado a lado'], documento: ['Documento', 'Dados da folha de rosto e do cabeçalho da memória de cálculo'] };
    const pyMap = { idle: ['#8a8e93', 'Python —'], carregando: ['oklch(0.7 0.13 75)', 'Python carregando'], pronto: ['oklch(0.65 0.14 150)', 'Python pronto'], erro: ['oklch(0.6 0.17 30)', 'Python com erro'] };
    const torreSelect = this.sel(T.id, s.torres.map(t => ({ v: t.id, t: t.nome })), v => this.setState({ torreId: v, runAtivo: null }), 150);

    // estruturas
    const novaTorreEm = lid => { const id = 't' + Date.now(), nt = this.defTorre(id, 'NOVA'); nt.linhaId = lid; nt.tips = (T.tips || []).slice(); const z = () => [{ hipotese: '1', vertical_kgf: 0, transversal_kgf: 0, longitudinal_kgf: 0 }]; nt.cargas = { ort: { compressao: z(), tracao: z() }, ret: { compressao: [], tracao: [] } }; this.setState(st => ({ torres: st.torres.concat([nt]), torreId: id, runAtivo: null })); };
    const excluirLinha = (l, ts) => {
      if (s.linhas.length < 2 && ts.length) { window.alert('Não é possível excluir a única linha enquanto houver estruturas nela.'); return; }
      if (ts.length && ts.length >= s.torres.length) { window.alert('Crie outra linha antes: é preciso manter pelo menos uma estrutura.'); return; }
      const msg = ts.length ? 'Excluir a linha ' + l.nome + ' e suas ' + ts.length + ' estrutura(s) (' + ts.map(t => t.nome).join(', ') + ')? Os cálculos dessas estruturas também serão removidos.' : 'Excluir a linha ' + l.nome + '?';
      if (!window.confirm(msg)) return;
      const ids = ts.map(t => t.id);
      this.setState(st => {
        const linhas = st.linhas.filter(x => x.id !== l.id), torres = st.torres.filter(t => ids.indexOf(t.id) < 0);
        const fund = Object.assign({}, st.fund); ids.forEach(id => delete fund[id]);
        return { linhas: linhas.length ? linhas : [{ id: 'l' + Date.now(), nome: 'LT 1' }], torres, fund, runs: st.runs.filter(r => ids.indexOf(r.torreId) < 0), torreId: torres.some(t => t.id === st.torreId) ? st.torreId : torres[0].id, runAtivo: null };
      });
    };
    const linhaList = s.linhas.map(l => { const ts = s.torres.filter(t => (t.linhaId || s.linhas[0].id) === l.id || (!s.linhas.some(x => x.id === t.linhaId) && l === s.linhas[0])); return { nome: l.nome || '(sem nome)', vazia: ts.length === 0, onAdd: () => novaTorreEm(l.id), onDel: () => excluirLinha(l, ts), torres: ts.map(t => { const c = t.cargas || { ort: { compressao: [], tracao: [] }, ret: { compressao: [], tracao: [] } }; return { nome: t.nome || '(sem nome)', sub: (c.ort.compressao.length + c.ort.tracao.length) + ' ort. · ' + (c.ret.compressao.length + c.ret.tracao.length) + ' ret. · ' + (t.tips || []).length + ' tip.', onClick: () => this.setState({ torreId: t.id, runAtivo: null }), bg: t.id === T.id ? '#ecebe5' : 'transparent', bd: t.id === T.id ? 'oklch(0.5 0.12 245)' : 'rgba(29,31,33,.12)' }; }) }; });
    const tp = ['torres', ti];
    const stubDefs = [['altura_real_mm', 'Altura real', 'mm'], ['altura_vertical_mm', 'Altura vertical', 'mm'], ['altura_enterrada_mm', 'Altura enterrada', 'mm'], ['espessura_mm', 'Espessura', 'mm'], ['nivel_concreto_mm', 'Nível do concreto', 'mm'], ['secante_beta_real', 'sec β real', ''], ['secante_alfa_transversal', 'sec α transversal', ''], ['secante_alfa_longitudinal', 'sec α longitudinal', ''], ['e_real_mm', 'E real (projeção)', 'mm'], ['e_trans_mm', 'E transversal', 'mm'], ['e_long_mm', 'E longitudinal', 'mm'], ['e_horiz_mm', 'e2 · excen. horizontal', 'mm']];
    const stubFields = stubDefs.map(([k, l, u]) => this.fld(T.stub[k], v => this.upd(tp.concat(['stub', k]), v), l, u));
    const geomDefs = [['largura_aba_mm', 'Cantoneira do stub · largura da aba', 'mm'], ['base_transversal_m', 'Base da torre · transversal (entre eixos dos pés)', 'm'], ['base_longitudinal_m', 'Base da torre · longitudinal (entre eixos dos pés)', 'm'], ['deflexao_graus', 'Deflexão da LT (0 = sem deflexão)', '°']];
    const geomPadrao = { largura_aba_mm: 150, base_transversal_m: 6, base_longitudinal_m: 6, deflexao_graus: 0 };
    const geomFields = geomDefs.map(([k, l, u]) => this.fld(T.geom && T.geom[k] != null ? T.geom[k] : geomPadrao[k], v => this.upd(tp.concat(['geom', k]), v), l, u));
    const sc = this.stubCalc(T.stub);
    const stubReadout = sc ? [{ label: 'β real', val: f(sc.ang_real, 3) + '°' }, { label: 'Projeção real E' + (sc.dig_real ? ' (digitada)' : ' (pela secante)'), val: f(sc.proj_real, 2) + ' mm' }, { label: 'Inclinação', val: f(sc.inc, 3) + ' %' }, { label: 'e1 = x real (excen. vertical)', val: f(sc.x, 3) + ' mm' }, { label: 'e2 (excen. horizontal)', val: f(this.num(T.stub.e_horiz_mm) || 0, 1) + ' mm' }] : [{ label: 'Secantes', val: 'devem ser ≥ 1' }];
    const cargaRows = (sk, tipo) => T.cargas[sk][tipo].map((c, j) => {
      const p = tp.concat(['cargas', sk, tipo, j]);
      return {
        hip: String(c.hipotese), v: String(c.vertical_kgf), t: String(c.transversal_kgf), l: String(c.longitudinal_kgf),
        h: f(Math.hypot(this.num(c.transversal_kgf) || 0, this.num(c.longitudinal_kgf) || 0), 1),
        onHip: e => this.upd(p.concat(['hipotese']), e.target.value), onV: e => this.upd(p.concat(['vertical_kgf']), e.target.value),
        onT: e => this.upd(p.concat(['transversal_kgf']), e.target.value), onL: e => this.upd(p.concat(['longitudinal_kgf']), e.target.value),
        onDel: () => this.setState(st => this.setIn(st, tp.concat(['cargas', sk, tipo]), st.torres[ti].cargas[sk][tipo].filter((_, k) => k !== j)))
      };
    });
    const addCarga = (sk, tipo) => () => this.setState(st => { const arr = st.torres[ti].cargas[sk][tipo]; return this.setIn(st, tp.concat(['cargas', sk, tipo]), arr.concat([{ hipotese: String(arr.length + 1), vertical_kgf: 0, transversal_kgf: 0, longitudinal_kgf: 0 }])); });
    const cargaGrupos = [['ort', 'compressao', 'ORTOGONAIS', 'Cargas máximas de compressão'], ['ort', 'tracao', 'ORTOGONAIS', 'Cargas máximas de tração'], ['ret', 'compressao', 'RETANGULARES', 'Cargas máximas de compressão'], ['ret', 'tracao', 'RETANGULARES', 'Cargas máximas de tração']].map(([sk, tipo, sisL, titulo]) => { const rows = cargaRows(sk, tipo); return { sis: sisL, titulo, rows, vazia: rows.length === 0, onAdd: addCarga(sk, tipo) }; });

    // solos
    const soloRows = tipE.solos.map((so, j) => {
      const p = ['tipificacoes', teI, 'solos', j], set = k => e => this.upd(p.concat([k]), e.target.value);
      return {
        nome: String(so.nome), gamma: String(so.gamma_kgf_m3), phi: String(so.phi_graus), c: String(so.coesao_kgf_m2), ad: String(so.aderencia_kgf_cm2),
        onNome: set('nome'), onGamma: set('gamma_kgf_m3'), onPhi: set('phi_graus'), onC: set('coesao_kgf_m2'), onAd: set('aderencia_kgf_cm2'),
        subT: so.submerso ? 'Sim' : 'Não', subBg: so.submerso ? 'oklch(0.93 0.04 245)' : '#fff', subC: so.submerso ? 'oklch(0.42 0.12 245)' : '#5d6166',
        onSub: () => this.upd(p.concat(['submerso']), !so.submerso),
        onDel: () => this.setState(st => this.setIn(st, ['tipificacoes', teI, 'solos'], st.tipificacoes[teI].solos.filter((_, k) => k !== j)))
      };
    });

    // fundações — entradas
    const M = s.mat, mf = ([k, l, u]) => this.fld(M[k], v => this.upd(['mat', k], v), l, u);
    const matCarac = [['fck_mpa', 'Resistência característica do concreto fck', 'MPa'], ['fyk_mpa', 'Resistência característica do aço fyk', 'MPa'], ['peso_especifico_concreto_kgf_m3', 'Peso específico do concreto γconc', 'kgf/m³'], ['peso_especifico_aco_kgf_m3', 'Peso específico do aço γaço', 'kgf/m³'], ['cobrimento_cm', 'Cobrimento das armaduras', 'cm']].map(mf);
    const matCoef = [['gamma_concreto_tubulao', 'γc — tubulão', ''], ['gamma_concreto_demais', 'γc — demais fundações', ''], ['gamma_aco', 'γs — aço', ''], ['coef_geotecnico', 'γf — geotécnico', ''], ['coef_estrutural', 'γf — estrutural', '']].map(mf);
    const matResumo = [{ label: 'fck / fyk', val: M.fck_mpa + ' / ' + M.fyk_mpa + ' MPa' }, { label: 'Cobrimento', val: M.cobrimento_cm + ' cm' }, { label: 'γc tubulão / γs', val: M.gamma_concreto_tubulao + ' / ' + M.gamma_aco }, { label: 'γf geot. / estr.', val: M.coef_geotecnico + ' / ' + M.coef_estrutural }, { label: 'γ concreto', val: M.peso_especifico_concreto_kgf_m3 + ' kgf/m³' }, { label: 'γ aço', val: M.peso_especifico_aco_kgf_m3 + ' kgf/m³' }];
    const armListas = [this.fld(F.arm.longs, v => this.updFund(['arm', 'longs'], v), 'Bitolas N1 disponíveis', 'mm'), this.fld(F.arm.estr, v => this.updFund(['arm', 'estr'], v), 'Bitolas N2 disponíveis', 'mm')];
    const armFields = [['espacamento_longitudinal_min_cm', 'Espaç. N1 mín'], ['espacamento_longitudinal_ideal_min_cm', 'Ideal mín'], ['espacamento_longitudinal_ideal_max_cm', 'Ideal máx'], ['espacamento_longitudinal_max_cm', 'Espaç. N1 máx']].map(([k, l]) => this.fld(F.arm[k], v => this.updFund(['arm', k], v), l, 'cm'));
    const FT = this.ft(), isTCB = FT === 'tcb', isSap = FT === 'sap', TBd = this.tbDe(F), SPd = this.sapDe(F);
    const setSap = (tipId, nome, patch) => this.updFund(['sap'], this.setIn(SPd, ['solos', tipId, nome], Object.assign({}, this.sapSolo(F, tipId, nome), patch)));
    const aflFields = isTCB ? [this.fld(TBd.nivel, v => this.updFund(['tb'], Object.assign({}, TBd, { nivel: v })), 'Nivelamento N1', 'm')] : [];
    const geoKeys = isSap ? [['A', 'A'], ['a', 'a'], ['La', 'La'], ['Lb', 'Lb'], ['Lf', 'Lf'], ['gmin', 'G mín'], ['gmax', 'G máx']] : isTCB ? [['diametro_m', 'Df'], ['diametro_base_m', 'Db'], ['comprimento_enterrado_m', 'L enterr.'], ['altura_rodape_m', 'Lb'], ['angulo_base_graus', 'α (°)'], ['afloramento_min_m', 'G mín'], ['afloramento_max_m', 'G máx']] : [['diametro_m', 'D'], ['comprimento_enterrado_m', 'L enterr.'], ['afloramento_min_m', 'G mín'], ['afloramento_max_m', 'G máx']];
    const solosF = tipF ? tipF.solos : [];
    const geoRows = solosF.map((so, i) => {
      const g = isSap ? this.sapSolo(F, tipF.id, so.nome) : isTCB ? this.geoTB(F, so.nome, tipF.id, i) : this.geoDe(F, so.nome, tipF.id);
      const set = k => e => isSap ? setSap(tipF.id, so.nome, { [k]: e.target.value }) : isTCB ? this.updFund(['tb'], this.setIn(TBd, ['geoT', tipF.id, so.nome], Object.assign({}, g, { [k]: e.target.value }))) : this.updFund(['geoT', tipF.id, so.nome], Object.assign({}, g, { [k]: e.target.value }));
      return { nome: String(so.nome), cells: geoKeys.map(([k]) => ({ value: String(g[k] == null ? '' : g[k]), onChange: set(k) })) };
    });
    const profChips = isTCB ? solosF.map((so, i) => { const g = this.geoTB(F, so.nome, tipF.id, i), tot = g.profundidade_tensao_admissivel === 'total'; return { t: so.nome + ' · ' + (tot ? 'L total' : 'L fuste'), bg: tot ? 'oklch(0.93 0.04 245)' : '#fff', c: tot ? 'oklch(0.42 0.12 245)' : '#3d4146', onClick: () => this.updFund(['tb'], this.setIn(TBd, ['geoT', tipF.id, so.nome], Object.assign({}, g, { profundidade_tensao_admissivel: tot ? 'fuste' : 'total' }))) }; }) : [];
    const calcOffF = (F.calcSolos && tipF && F.calcSolos[tipF.id]) || {};
    const calcChips = solosF.map(so => { const on = calcOffF[so.nome] !== false; return { t: so.nome + (on ? ' ✓' : ' —'), bg: on ? '#1f2326' : '#fff', c: on ? '#fff' : '#8a8e93', onClick: () => this.updFund(['calcSolos'], Object.assign({}, F.calcSolos || {}, { [tipF.id]: Object.assign({}, calcOffF, { [so.nome]: !on }) })) }; });
    const fixCh = (chave, lista) => [{ t: 'Auto', on: !(+F.arm[chave] > 0) || lista.indexOf(+F.arm[chave]) < 0, v: '' }].concat(lista.map(b => ({ t: 'Ø' + this.fmt(b, b % 1 ? 1 : 0), on: +F.arm[chave] === b, v: b }))).map(x => ({ t: x.t, bg: x.on ? '#1f2326' : '#fff', c: x.on ? '#fff' : '#1d1f21', onClick: () => this.updFund(['arm', chave], x.v) }));
    const armChips = [{ label: 'Ø N1 (barra longitudinal)', items: fixCh('n1fix', this.lista(F.arm.longs)) }, { label: 'Ø N2 (estribo)', items: fixCh('n2fix', this.lista(F.arm.estr)) }];
    const extraGrids = isSap && tipF ? [{
      titulo: 'Parâmetros da sapata por solo', unid: 'σadm kgf/cm² · γsc kgf/m³ · Ø mm', head: ['σadm', 'γsc', 'Ø base', 'Ø fuste', '+ barras base'], cols: '40px repeat(5,minmax(58px,1fr))', minW: '0px',
      rows: solosF.map(so => { const p = this.sapSolo(F, tipF.id, so.nome); return { nome: String(so.nome), cells: ['sigma_adm', 'gamma_sc', 'barra_base_mm', 'barra_fuste_mm', 'barras_extra_base'].map(k => ({ value: String(p[k]), onChange: e => setSap(tipF.id, so.nome, { [k]: e.target.value }) })) }; }),
      chips: [
        { label: 'Solo-cimento', items: solosF.map(so => { const p = this.sapSolo(F, tipF.id, so.nome), on = p.solo_cimento === 'Sim'; return { t: so.nome + ' · ' + (on ? 'Sim' : 'Não'), bg: on ? 'oklch(0.93 0.04 245)' : '#fff', c: on ? 'oklch(0.42 0.12 245)' : '#3d4146', onClick: () => setSap(tipF.id, so.nome, { solo_cimento: on ? 'Não' : 'Sim' }) }; }) },
        { label: 'Calcular', items: solosF.map(so => { const p = this.sapSolo(F, tipF.id, so.nome), on = !!p.calc; return { t: so.nome + (on ? ' ✓' : ' —'), bg: on ? '#1f2326' : '#fff', c: on ? '#fff' : '#8a8e93', onClick: () => setSap(tipF.id, so.nome, { calc: !on }) }; }) }],
      nota: 'Dimensões da sapata em m. A referência calcula só os solos I, II e III; IV e V começam desmarcados com a geometria do III, revise antes de calcular. A sapata usa γc das demais fundações (' + s.mat.gamma_concreto_demais + ').'
    }] : [];
    const vmax = a => Math.max.apply(null, a.map(c => this.num(c.vertical_kgf) || 0).concat([0]));
    const CS = T.cargas[sis] || { compressao: [], tracao: [] };
    const daEstrutura = [{ label: 'Linha · torre', val: (linhaT ? linhaT.nome + ' · ' : '') + T.nome }, { label: 'Stub', val: (T.stub.codigo || '—').slice(-14) }, { label: 'Compressão máx. (' + (sis === 'ret' ? 'ret.' : 'ort.') + ')', val: f(vmax(CS.compressao), 0) + ' kgf' }, { label: 'Tração máx. (' + (sis === 'ret' ? 'ret.' : 'ort.') + ')', val: f(vmax(CS.tracao), 0) + ' kgf' }, { label: 'Hipóteses', val: CS.compressao.length + ' C · ' + CS.tracao.length + ' T' }, { label: 'Excentricidade', val: sc ? f(sc.x, 3) + ' mm' : '—' }];
    const pronto = s.py === 'pronto';
    const motorOk = !!(s.motOk && s.motOk[FT]);
    const calcLabel = s.rodando ? 'Calculando…' : pronto && !motorOk ? 'Carregando ' + this.MOTORES[FT].nome.toLowerCase() + '…' : pronto ? 'Calcular ' + this.MOTORES[this.ft()].nome.toLowerCase() : s.py === 'erro' ? 'Python indisponível' : 'Carregando Python…';

    // fundações — resultados
    const run = this.runAtual();
    const out = { hasRun: !!run, noRun: !run };
    if (run) {
      const solosOk = run.res.solos.filter(n => run.res.resultados[n]);
      const soloVis = solosOk.indexOf(s.soloVis) >= 0 ? s.soloVis : solosOk[0];
      const rs = this.resumoData(run), nOk = rs.filter(r => r.geral === 'ATENDE').length;
      const abaIds = [['resumo', 'Resumo'], ['verif', 'Verificações'], ['arm', 'Armaduras N1 · N2'], ['quant', 'Quantitativos'], ['esq', 'Esquema'], ['log', 'Log']];
      const aba = s.aba;
      const d = this.defsTabelas(run);
      Object.assign(out, {
        runSelect: this.sel(run.id, s.runs.filter(r => r.torreId === T.id && (r.ft || 'tsb') === this.ft() && (!r.tipId || !tipF || r.tipId === tipF.id)).map(r => ({ v: r.id, t: (r.sistema ? r.sistema.slice(0, 3) + '. · ' : '') + new Date(r.t).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' }) })), v => this.setState({ runAtivo: v }), 170),
        runStatus: nOk + ' / ' + rs.length + ' solos atendem', runStatusC: nOk === rs.length ? this.cor('ATENDE') : this.cor('REVER'),
        errosSolo: Object.keys(run.res.erros || {}).map(k => 'Solo ' + k + ' — ' + run.res.erros[k]), hasErrosSolo: Object.keys(run.res.erros || {}).length > 0,
        abas: abaIds.map(([id, label]) => ({ label, onClick: () => this.setState({ aba: id }), w: aba === id ? 600 : 500, c: aba === id ? '#1d1f21' : '#5d6166', bc: aba === id ? 'oklch(0.5 0.12 245)' : 'transparent' })),
        abaResumo: aba === 'resumo', abaTabelas: aba === 'verif' || aba === 'arm', abaQuant: aba === 'quant', abaEsq: aba === 'esq', abaLog: aba === 'log',
        resumoFrase: nOk === rs.length ? 'Todas as verificações atendem em todos os solos.' : 'Revisar: ' + rs.filter(r => r.geral !== 'ATENDE').map(r => 'solo ' + r.solo).join(', ') + '.',
        resumoHead: run.ft === 'sap' ? ['Solo', 'Situação', 'Compressão', 'Deslizamento', 'Arrancamento', 'Tombamento', 'Punção', 'Fuste N1 · N2', 'Base N3 · N4'] : ['Solo', 'Situação', 'Compressão', 'Tombamento', 'Arrancamento', 'Cisalhamento', 'N1 longitudinal', 'N2 estribos', 'Transpasse'],
        resumoRows: rs.map(r => ({ solo: r.solo, geral: r.geral, gC: this.cor(r.geral), gBg: r.geral === 'ATENDE' ? 'oklch(0.95 0.04 150)' : 'oklch(0.95 0.035 30)', cells: r.cells })),
        tabelas: (aba === 'arm' ? d.arm : d.verif).map(([t, c]) => this.tabelaT(run, t, c)).concat(run.ft === 'sap' ? this.tabelasHipSap(run, aba, soloVis) : []),
        chipsTab: run.ft === 'sap',
        quantExtras: run.ft === 'sap' && (run.res.tabelas || {})[soloVis] ? [this.tabelaH('Ferro da base — nas duas direções', run.res.tabelas[soloVis].ferro_base, [['marca', 'Marca'], ['quantidade', 'Qtd.', 0], ['comprimento_m', 'Compr. (m)', 2], ['phi_mm', 'Ø (mm)', 1], ['peso_kg', 'Peso (kgf)', 1]])] : [],
        soloChips: solosOk.map(n => ({ t: n, onClick: () => this.setState({ soloVis: n }), bg: n === soloVis ? '#1f2326' : '#fff', c: n === soloVis ? '#fff' : '#1d1f21', bd: n === soloVis ? '#1f2326' : 'rgba(29,31,33,.16)' })),
        quant: this.quantTabela(run, soloVis) || { titulo: '', cols: '1fr', minW: '0px', groups: [], head: [], rows: [] },
        esquemaSvg: aba === 'esq' ? this.esquema(run, soloVis) : null,
        envoltoriaSvg: aba === 'verif' ? this.envoltoriaGraf(run) : null,
        mxmySvg: aba === 'verif' ? this.mxmyGraf(run) : null,
        temMxmy: aba === 'verif' && ((run.res || {}).solos || []).some(n => this.mxmyDados(run, n)),
        temEnvoltoria: aba === 'verif' && ((run.res || {}).solos || []).some(n => this.envoltoriaDados(run, n)),
        plantaSvg: aba === 'esq' ? this.planta(run, soloVis) : null,
        ...this.n1Vals(run, soloVis, aba === 'esq'),
        esqReadout: run.ft === 'sap' ? (() => { const st = run.res.stub, sp = (run.entrada.solos || []).find(x => x.nome === soloVis) || {}, r0 = run.res.resultados[soloVis] || {}; return [['Solo', soloVis], ['A × a', f(sp.A, 2) + ' × ' + f(sp.a, 2) + ' m'], ['La · Lb · Lf', f(sp.La, 2) + ' · ' + f(sp.Lb, 2) + ' · ' + f(sp.Lf, 2) + ' m'], ['Profundidade L', f(r0.L_m, 2) + ' m'], ['G máx', f(sp.gmax, 2) + ' m'], ['β real', f(st.beta_graus, 3) + '°'], ['Solo-cimento', sp.solo_cimento], ['Rigidez', r0.rigidez || '—']].map(([label, val]) => ({ label, val })); })() : (() => { const st = run.res.stub, g = run.entrada.geometrias[soloVis] || {}; const r0 = run.res.resultados[soloVis] || {}; return [['Solo', soloVis], ['Diâmetro D', f(g.diametro_m, 2) + ' m']].concat(run.ft === 'tcb' ? [['Diâmetro da base Db', f(g.diametro_base_m, 2) + ' m'], ['La · Lb · Lf', f(r0.La_m, 2) + ' · ' + f(r0.Lb_m, 2) + ' · ' + f(r0.Lf_m, 2) + ' m']] : []).concat([ ['L enterrado', f(g.comprimento_enterrado_m, 2) + ' m'], ['G máx', f(g.afloramento_max_m, 2) + ' m'], ['β real', f(st.angulo_real_graus, 3) + '°'], ['Inclinação real', f(st.inclinacao_real_percentual, 3) + ' %'], ['Projeção E', f(st.projecao_real_mm, 2) + ' mm'], ['Excentricidade vertical', f(run.res.excentricidade_vertical_mm, 3) + ' mm']]).map(([label, val]) => ({ label, val })); })(),
        logTxt: (run.log || []).join('\n') || '(sem saída)',
        entradaTxt: JSON.stringify(run.entrada, null, 2),
        motorArq: 'motor/' + (this.MOTORES[run.ft || 'tsb'] || {}).arq,
        motorTxt: aba === 'log' ? ((this._codigoMotor || {})[run.ft || 'tsb'] || '(código do motor ainda não carregado)') : ''
      });
    }

    // comparar
    const cmpSel = s.cmpSel.filter(id => s.runs.some(r => r.id === id));
    const cmpRuns = s.runs.map(r => {
      const on = cmpSel.indexOf(r.id) >= 0, rs = this.resumoData(r), nOk = rs.filter(x => x.geral === 'ATENDE').length;
      return {
        label: r.torreNome + ' · ' + r.entrada.tipo_fundacao + ' · ' + r.tipo, sub: (r.tipNome ? r.tipNome + ' · ' : '') + (r.sistema ? 'cargas ' + r.sistema.toLowerCase() + ' · ' : '') + new Date(r.t).toLocaleString('pt-BR') + ' · fck ' + r.entrada.materiais.fck_mpa + (r.ft === 'sap' ? ' · A ' + (r.entrada.solos || []).map(x => x.A).join('/') + ' m' : ' · D ' + r.res.solos.map(n => (r.entrada.geometrias[n] || {}).diametro_m).join('/') + ' m'),
        st: nOk + '/' + rs.length + ' atendem', stC: nOk === rs.length ? this.cor('ATENDE') : this.cor('REVER'),
        bg: on ? '#f1f5fa' : 'transparent', chk: on ? 'oklch(0.5 0.12 245)' : '#fff', bd: on ? 'oklch(0.5 0.12 245)' : 'rgba(29,31,33,.3)',
        onToggle: () => this.setState(st => { const c = st.cmpSel.filter(id => st.runs.some(x => x.id === id)); return { cmpSel: c.indexOf(r.id) >= 0 ? c.filter(x => x !== r.id) : c.concat([r.id]).slice(-4) }; }),
        onDel: () => this.setState(st => ({ runs: st.runs.filter(x => x.id !== r.id), cmpSel: st.cmpSel.filter(x => x !== r.id) }))
      };
    });
    const sruns = cmpSel.map(id => s.runs.find(r => r.id === id));
    const solosCmp = []; sruns.forEach(r => r.res.solos.forEach(n => { if (solosCmp.indexOf(n) < 0) solosCmp.push(n); }));
    const ult = (r, n) => { const q = r.res.quantitativos[n]; return q && q.linhas[q.linhas.length - 1]; };
    const metr = [
      ['Situação', r => { const v = this.geralSolo(r); return { t: v, c: this.cor(v), w: 600 }; }],
      ['Dimensões', r => ({ t: r.sap ? 'A ' + f(r.A_m, 2) + ' · a ' + f(r.a_m, 2) + ' · L ' + f(r.L_m, 2) + ' m' : f(r.D_m, 2) + ' × ' + f(r.L_enterrado_m, 2) + ' m' })],
      ['σ sol / σ adm', r => r.sap ? { t: f(r.sigma_borda_max) + ' / ' + f(r.sigma_adm_calc), c: this.cor(r.compressao) } : { t: f(r.sigma_solicitante_kgf_cm2) + ' / ' + f(r.sigma_admissivel_kgf_cm2), c: this.cor(r.compressao) }],
      ['FS tombamento', r => ({ t: f(r.sap ? r.FS_tombamento_min : r.fs_tombamento), c: this.cor(r.tombamento) })],
      ['FS arrancamento', r => ({ t: f(r.sap ? r.FS_arrancamento_min : r.fs_arrancamento), c: this.cor(r.arrancamento) })],
      ['FS cisalhamento / punção', r => r.sap ? { t: f(r.FS_puncao_min), c: this.cor(r.puncao) } : { t: f(r.fs_cisalhamento), c: this.cor(r.cisalhamento) }],
      ['N1', r => ({ t: r.sap ? r.N1_txt : r.quantidade_barras + ' Ø ' + f(r.bitola_longitudinal_mm, 1) })],
      ['N2', r => ({ t: r.sap ? r.N2_txt : 'Ø ' + f(r.bitola_estribo_adotada_mm, 1) + ' c/' + f(r.espacamento_estribo_adotado_cm, 0) })],
      ['Concreto em G máx (m³)', (r, run, n) => { const l = ult(run, n); return { t: l ? f(l.concreto_m3, 2) : '—' }; }],
      ['Aço total em G máx (kgf)', (r, run, n) => { const l = ult(run, n); return { t: l ? f(l.peso_total_kgf, 0) : '—' }; }]];
    const cmp = {
      cols: 'minmax(180px,1.2fr) repeat(' + Math.max(sruns.length, 1) + ',minmax(160px,1fr))', minW: (200 + sruns.length * 170) + 'px',
      head: [{ t: 'Grandeza', s: '' }].concat(sruns.map(r => ({ t: r.torreNome + ' · ' + r.entrada.tipo_fundacao, s: (r.tipNome ? r.tipNome + ' · ' : '') + (r.sistema ? r.sistema.slice(0, 3) + '. · ' : '') + new Date(r.t).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }) }))),
      blocos: solosCmp.map(n => ({ solo: n, rows: metr.map(([m, fn]) => ({ m, cells: sruns.map(run => { const r = run.res.resultados[n]; const c = r ? fn(r, run, n) : { t: '—' }; return { t: c.t, c: c.c || '#1d1f21', w: c.w || 400 }; }) })) }))
    };

    return Object.assign({
      nav, titulo: titulos[tela][0], subtitulo: titulos[tela][1], torreSelect,
      pyDot: pyMap[s.py][0], pyLabel: pyMap[s.py][1], pyMsg: s.pyMsg, pyErro: s.py === 'erro', salvarProj: () => this.salvarProjeto(), abrirProj: () => this.abrirProjeto(), projMsg: s.projMsg || '', hasProjMsg: !!s.projMsg, pyRetry: () => this.initPy(),
      isEst: tela === 'estruturas', isSolos: tela === 'solos', isFund: tela === 'fundacoes', isCmp: tela === 'comparar',
      linhaList, stubFields, stubReadout, geomFields, cargaGrupos,
      novaLinha: () => { const id = 'l' + Date.now(); this.setState(st => ({ linhas: st.linhas.concat([{ id, nome: 'LT ' + (st.linhas.length + 1) }]) })); },
      linhaSelect: this.sel(linhaT ? linhaT.id : '', s.linhas.map(l => ({ v: l.id, t: l.nome })), v => this.upd(tp.concat(['linhaId']), v), 150),
      lNome: this.fld(linhaT ? linhaT.nome : '', v => this.upd(['linhas', liI, 'nome'], v)),
      tipToggles: s.tipificacoes.map(x => Object.assign({ t: x.nome, onClick: () => this.togTip(x.id, T.id) }, this.chip((T.tips || []).indexOf(x.id) >= 0))),
      tipTabs: s.tipificacoes.map(x => Object.assign({ nome: x.nome || '(sem nome)', sub: x.solos.length + ' solos · ' + s.torres.filter(t => (t.tips || []).indexOf(x.id) >= 0).length + ' estruturas', onClick: () => this.setState({ tipSel: x.id }) }, this.chip(x.id === tipE.id))),
      tipAtualNome: tipE.nome,
      tipNomeF: this.fld(tipE.nome, v => this.upd(['tipificacoes', teI, 'nome'], v)),
      tipTorres: s.torres.map(t => Object.assign({ t: t.nome, onClick: () => this.togTip(tipE.id, t.id) }, this.chip((t.tips || []).indexOf(tipE.id) >= 0))),
      novaTip: () => { const id = 'tp' + Date.now(); this.setState(st => ({ tipificacoes: st.tipificacoes.concat([{ id, nome: 'Tipificação ' + (st.tipificacoes.length + 1), solos: JSON.parse(JSON.stringify(this.defaults().tipificacoes[0].solos)) }]), tipSel: id })); },
      dupTip: () => { const id = 'tp' + Date.now(); this.setState(st => ({ tipificacoes: st.tipificacoes.concat([{ id, nome: tipE.nome + ' (cópia)', solos: JSON.parse(JSON.stringify(tipE.solos)) }]), tipSel: id })); },
      excTip: () => { if (s.tipificacoes.length < 2) return; if (!window.confirm('Excluir a tipificação ' + tipE.nome + '?')) return; this.setState(st => ({ tipificacoes: st.tipificacoes.filter(x => x.id !== tipE.id), tipSel: null, torres: st.torres.map(t => Object.assign({}, t, { tips: (t.tips || []).filter(x => x !== tipE.id) })) })); },
      isMat: tela === 'materiais', matCarac, matCoef, matResumo, irMat: go('materiais'),
      tipFundChips: this.tipsDaTorre(T).map(x => Object.assign({ t: x.nome, onClick: () => this.setState(st => ({ tipFund: Object.assign({}, st.tipFund, { [T.id]: x.id }), runAtivo: null })) }, this.chip(tipF && x.id === tipF.id))),
      semTipTorre: !tipF,
      sisOpts: [['ort', 'Ortogonais'], ['ret', 'Retangulares']].map(([k, t]) => ({ t, onClick: () => { this.updFund(['sistema'], k); this.setState({ runAtivo: null }); }, bg: sis === k ? '#1f2326' : '#fff', c: sis === k ? '#fff' : '#1d1f21' })),
      tNome: this.fld(T.nome, v => this.upd(tp.concat(['nome']), v)), tCodigo: this.fld(T.stub.codigo, v => this.upd(tp.concat(['stub', 'codigo']), v)),
      tipoOpts: ['T', 'TE', 'TB', 'TBE'].map(o => ({ t: o, onClick: () => this.upd(tp.concat(['tipo']), o), bg: T.tipo === o ? '#1f2326' : '#fff', c: T.tipo === o ? '#fff' : '#1d1f21' })),
      duplicarTorre: () => { const id = 't' + Date.now(), nt = JSON.parse(JSON.stringify(T)); nt.id = id; nt.nome = T.nome + ' (cópia)'; this.setState(st => ({ torres: st.torres.concat([nt]), torreId: id, fund: Object.assign({}, st.fund, st.fund[T.id] ? { [id]: JSON.parse(JSON.stringify(st.fund[T.id])) } : {}) })); },
      excluirTorre: () => { if (s.torres.length < 2) return; if (!window.confirm('Excluir a torre ' + T.nome + '?')) return; this.setState(st => { const ts = st.torres.filter(t => t.id !== T.id); return { torres: ts, torreId: ts[0].id, runAtivo: null }; }); },
      soloRows, addSolo: () => this.setState(st => this.setIn(st, ['tipificacoes', teI, 'solos'], st.tipificacoes[teI].solos.concat([{ nome: 'VI', gamma_kgf_m3: 1000, phi_graus: 20, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.1, submerso: false }]))),
      tiposAtivos: Object.keys(this.MOTORES).map(k => { const on = k === this.ft(); return { t: this.MOTORES[k].nome, s: 'motor/' + this.MOTORES[k].arq, onClick: () => this.setState({ fundTipo: k, runAtivo: null }), bg: on ? '#1f2326' : '#fff', c: on ? '#fff' : '#1d1f21', bd: on ? '#1f2326' : 'rgba(29,31,33,.2)' }; }),
      isTCB, profChips, calcChips, armChips, geoHead: geoKeys.map(x => x[1]), geoCols: '40px repeat(' + geoKeys.length + ',minmax(58px,1fr))', geoMinW: isTCB ? '520px' : isSap ? '440px' : '0px', geoUnid: isTCB ? 'm · α em graus' : 'm', extraGrids, notSap: !isSap,
      tiposPendentes: ['Bloco ancorado em rocha', 'Viga L', 'Estaca raiz', 'Estaca helicoidal'].map(t => ({ t })),
      irEst: go('estruturas'), daEstrutura, geoRows, armListas, armFields, aflFields, temNivel: isTCB,
      calcular: () => this.calcular(), calcDisabled: !pronto || !motorOk || s.rodando || !tipF, calcLabel, calcBg: pronto && motorOk && !s.rodando && tipF ? 'oklch(0.45 0.11 245)' : '#9aa0a5',
      hasErro: !!s.erro, erro: s.erro || '',
      exportXls: this.exportXls, exportPdf: this.exportPdf, exportDocx: this.exportDocx, exportDxf: this.exportDxf, dxfLabel: s.gerandoDxf ? 'Gerando DXF…' : 'Exportar DXF', docxLabel: s.gerandoDocx ? 'Gerando Word…' : 'Relatório Word',
      semRuns: s.runs.length === 0, cmpRuns, temCmp: sruns.length > 0, cmp,
      isDoc: tela === 'documento',
      docFields: [['numDoc', 'Nº documento / projeto', 2], ['numEmp', 'Nº empreendimento', 1], ['unidade', 'Unidade', 1], ['local', 'Local', 2], ['codInst', 'Cód. instalação', 1], ['tag', 'TAG', 1], ['titulo', 'Título', 2], ['subtitulo', 'Subtítulo (+ “– MEMÓRIA DE CÁLCULO”)', 2], ['numForn', 'Nº fornecedor', 1], ['rev', 'Revisão', 1], ['revDesc', 'Descrição da revisão', 2], ['ref11', 'Referência adicional [10]', 2]].map(([k, l, sp]) => Object.assign(this.fld(s.doc[k], v => this.upd(['doc', k], v), l), { span: sp })),
      gradeFields: [['data', 'Data'], ['projeto', 'Projeto'], ['execucao', 'Execução'], ['verificacao', 'Verificação'], ['aprovacao', 'Aprovação']].map(([k, l]) => this.fld(s.doc[k], v => this.upd(['doc', k], v), l)),
      statusSelect: this.sel(s.doc.status, ['PARA COMENTÁRIOS', 'PARA INFORMAÇÃO', 'PARA COTAÇÃO', 'PARA COMPRA', 'LIBERADO PARA EXECUÇÃO', 'CERTIFICADO', 'CONFORME FORNECIDO', 'CONFORME CONSTRUÍDO', 'CANCELADO'].map(x => ({ v: x, t: x })), v => this.upd(['doc', 'status'], v), 200),
      semRunTorre: !this.runAtual(), prevBg: this.runAtual() ? 'oklch(0.45 0.11 245)' : '#9aa0a5',
      docHint: this.runAtual() ? 'A memória usa o cálculo mais recente da torre ' + T.nome + ' (ou o selecionado em Fundações).' : 'Rode um cálculo em Fundações para a torre ' + T.nome + ' antes de gerar a memória.',
      hasPreview: !!s.preview, previewHtml: s.preview || '', frameRef: el => { this._frame = el; }, fecharPreview: () => this.setState({ preview: null }), imprimir: this.imprimir
    }, out);
  }
}
