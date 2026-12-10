"""Edição única (10/12/2026): cálculo detalhado de cada autor em passos compreensíveis para o engenheiro, no mesmo
layout para todos (dados de entrada → passos numerados com expressão, conta com os números e resultado → conclusão).
Os valores intermediários vêm dos próprios motores de autor (detalhe_* em motor/autores/*/calculo.py)."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


METODO = r"""  // ---------- memória passo a passo de cada autor (mesmo layout para todos) ----------
  passosAutor(ft, esf, autor, run, solo, r) {
    const f = this.fmt.bind(this), N = (v, d) => (v == null || !isFinite(v) ? '—' : f(v, d));
    const so = ((run.entrada || {}).solos || []).find(x => String(x.nome) === String(solo)) || {};
    const phi = so.phi_graus != null ? so.phi_graus : so.phi, gam = so.gamma_kgf_m3 != null ? so.gamma_kgf_m3 : so.gamma, coes = so.coesao_kgf_m2 != null ? so.coesao_kgf_m2 : so.coesao;
    const P = (titulo, formula, conta, resultado, tabela) => ({ titulo, formula: formula || '', conta: conta || '', resultado: resultado || '', tabela: tabela || null });
    const T = (head, rows) => ({ head, rows });
    const ok = (fs, lim) => fs != null && isFinite(fs) && fs >= (lim || 1);
    const conc = (atende, texto) => ({ texto, cor: atende ? 'var(--ax-sucesso)' : 'var(--ax-erro)', bg: atende ? 'var(--ax-sucesso-suave)' : 'var(--ax-erro-suave)', rotulo: atende ? 'ATENDE' : 'NÃO ATENDE' });
    const fat = d => P('Fatores de capacidade de carga (φ = ' + N(phi, 1) + '°)', 'Nq = e^(π·tanφ)·tan²(45° + φ/2) · Nc = (Nq − 1)/tanφ · Nγ = 2·(Nq + 1)·tanφ',
      'Sc = 1 + Nq/Nc · Sq = 1 + tanφ · Sγ = ' + N(d.Sgamma, 2), 'Nc = ' + N(d.Nc, 3) + ' · Nq = ' + N(d.Nq, 3) + ' · Nγ = ' + N(d.Ngamma, 3) + ' · Sc = ' + N(d.Sc, 3) + ' · Sq = ' + N(d.Sq, 3));
    const tb = ((run.res.tabelas || {})[solo]) || {};
    // ---------------- tubulões
    if (ft !== 'sap' && esf === 'compressao') {
      const d = r.detalhe_compressao; if (!d) return null;
      const tcb = ft === 'tcb', A = tcb ? d.area_base_m2 : d.area_m2, larg = tcb ? d.Db_m : d.D_m, prof = tcb ? d.profundidade_m : d.L_m, trecho = tcb ? d.trecho_atrito_m : d.L_m;
      const fs = d.sigma_sol_kgf_cm2 > 0 ? d.sigma_adm_kgf_cm2 / d.sigma_sol_kgf_cm2 : null;
      return { dados: [['D (fuste)', N(d.D_m, 2) + ' m']].concat(tcb ? [['Db (base)', N(d.Db_m, 2) + ' m']] : []).concat([['L enterrado', N(d.L_m, 2) + ' m'], ['γ', N(d.gamma_kgf_m3, 0) + ' kgf/m³'], ['φ', N(phi, 1) + '°'], ['c', N(d.c_kgf_m2, 0) + ' kgf/m²'], ['Aderência', N(d.aderencia_kgf_cm2, 2) + ' kgf/cm²'], ['C máx (compressão)', N(d.C_max_kgf, 0) + ' kgf'], ['γf geotécnico', N(d.gamma_f, 2)]]),
        passos: [fat(d),
          P('Peso próprio e atrito lateral', 'PfM = peso do tubulão em G máx · Ql = aderência · 10⁴ · π · D · ' + (tcb ? '(L − 1,5·Db)' : 'L'), 'Ql = ' + N(d.aderencia_kgf_cm2, 2) + ' × 10⁴ × π × ' + N(d.D_m, 2) + ' × ' + N(trecho, 2), 'PfM = ' + N(d.PfM_kgf, 0) + ' kgf · Ql = ' + N(d.Ql_kgf, 0) + ' kgf'),
          P('Tensão solicitante na base', 'σsol = (γf · C + PfM − Ql) / ' + (tcb ? 'Ab' : 'A'), '(' + N(d.gamma_f, 2) + ' × ' + N(d.C_max_kgf, 0) + ' + ' + N(d.PfM_kgf, 0) + ' − ' + N(d.Ql_kgf, 0) + ') / (' + N(A, 4) + ' m² × 10⁴)', 'σsol = ' + N(d.sigma_sol_kgf_cm2, 2) + ' kgf/cm²'),
          P('Tensão admissível (Terzaghi)', 'σadm = [ c·Nc·Sc + γ·' + (tcb ? 'Lp' : 'L') + '·Nq·Sq + ½·γ·' + (tcb ? 'Db' : 'D') + '·Nγ·Sγ ] / 3' + (tcb ? '  (Lp: profundidade ' + (d.criterio === 'total' ? 'total' : 'do fuste') + ')' : ''),
            '[ ' + N(d.c_kgf_m2, 0) + '×' + N(d.Nc, 3) + '×' + N(d.Sc, 3) + ' + ' + N(d.gamma_kgf_m3, 0) + '×' + N(prof, 2) + '×' + N(d.Nq, 3) + '×' + N(d.Sq, 3) + ' + ½×' + N(d.gamma_kgf_m3, 0) + '×' + N(larg, 2) + '×' + N(d.Ngamma, 3) + '×' + N(d.Sgamma, 2) + ' ] / 3 / 10⁴', 'σadm = ' + N(d.sigma_adm_kgf_cm2, 2) + ' kgf/cm²')],
        conclusao: d.sigma_sol_kgf_cm2 <= 0 ? conc(true, 'σsol ≤ 0: o atrito lateral resiste a toda a carga de compressão.') : conc(d.sigma_adm_kgf_cm2 >= d.sigma_sol_kgf_cm2, 'FS = σadm / σsol = ' + N(d.sigma_adm_kgf_cm2, 2) + ' / ' + N(d.sigma_sol_kgf_cm2, 2) + ' = ' + N(fs, 2) + (fs >= 1 ? ' ≥ 1,00' : ' < 1,00')) };
    }
    if (ft !== 'sap' && esf === 'tombamento' && autor === 'broms') {
      const d = r.detalhe_tombamento; if (!d) return null;
      const fs = d.Mr_kgfm / d.Md_kgfm;
      return { dados: [['D', N(d.D_m, 2) + ' m'], ['L enterrado', N(d.L_m, 2) + ' m'], ['G máx', N(d.G_max_m, 2) + ' m'], ['γ', N(d.gamma_kgf_m3, 0) + ' kgf/m³'], ['φ', N(phi, 1) + '°'], ['H máx (resultante)', N(d.H_max_kgf, 1) + ' kgf'], ['γf geotécnico', N(d.gamma_f, 2)]],
        passos: [P('Momento solicitante', 'Md = γf · Hmáx · (L + Gmáx)', N(d.gamma_f, 2) + ' × ' + N(d.H_max_kgf, 1) + ' × ' + N(d.altura_max_m, 2), 'Md = ' + N(d.Md_kgfm, 1) + ' kgf·m'),
          P('Coeficiente de empuxo passivo (Rankine)', 'Kp = tan²(45° + φ/2)', 'tan²(45° + ' + N(phi / 2, 2) + '°)', 'Kp = ' + N(d.Kp, 3)),
          P('Momento resistente', 'Mr = ½ · D · γ · L³ · Kp', '½ × ' + N(d.D_m, 2) + ' × ' + N(d.gamma_kgf_m3, 0) + ' × ' + N(d.L_m, 2) + '³ × ' + N(d.Kp, 3), 'Mr = ' + N(d.Mr_kgfm, 1) + ' kgf·m')],
        conclusao: conc(d.Mr_kgfm > d.Md_kgfm, 'FS = Mr / Md = ' + N(d.Mr_kgfm, 1) + ' / ' + N(d.Md_kgfm, 1) + ' = ' + N(fs, 2)) };
    }
    if (ft === 'tsb' && esf === 'arrancamento') {
      const d = r.detalhe_arrancamento; if (!d) return null;
      return { dados: [['D', N(d.D_m, 2) + ' m'], ['L enterrado', N(d.L_m, 2) + ' m'], ['γ', N(d.gamma_kgf_m3, 0) + ' kgf/m³'], ['φ', N(d.phi_graus, 1) + '°'], ['c', N(d.c_kgf_m2, 0) + ' kgf/m²'], ['T máx (tração)', N(d.T_max_kgf, 0) + ' kgf'], ['γf geotécnico', N(d.gamma_f, 2)]],
        passos: [P('Geometria da superfície de ruptura (Biarez)', 'D/R = L / (D/2) · α = −φ/8 · m = −45° + φ/2 + α', N(d.L_m, 2) + ' / ' + N(d.D_m / 2, 3) + ' · α = −' + N(d.phi_graus, 1) + '/8', 'D/R = ' + N(d.D_sobre_R, 3) + ' · α = ' + N(d.alfa_graus, 3) + '° · m = ' + N(d.m_graus, 4) + '°'),
          P('Coeficientes de arrancamento', 'f/h, Mc, Mq e Mφγ pelas expressões de Biarez (categoria 2, ruptura generalizada)', '', 'f/h = ' + N(d.f_sobre_h, 4) + ' · Mc = ' + N(d.Mc, 4) + ' · Mq = ' + N(d.Mq, 4) + ' · Mφγ = ' + N(d.Mphi_gamma, 4)),
          P('Peso próprio mínimo', 'Pp,mín = γc,ef · A · (L + Gmín)', N(d.gamma_concreto_efetivo_kgf_m3, 0) + ' × ' + N(d.area_m2, 4) + ' × ' + N(d.altura_min_m, 2), 'Pp,mín = ' + N(d.Pp_min_kgf, 0) + ' kgf'),
          P('Resistência ao arrancamento', 'Qrt = π · D · L · (c·Mc + γ·L·Mφγ + q0·Mq) + Pp,mín', 'π × ' + N(d.D_m, 2) + ' × ' + N(d.L_m, 2) + ' × (' + N(d.c_kgf_m2, 0) + '×' + N(d.Mc, 4) + ' + ' + N(d.gamma_kgf_m3, 0) + '×' + N(d.L_m, 2) + '×' + N(d.Mphi_gamma, 4) + ' + ' + N(d.q0_kgf_m2, 0) + '×' + N(d.Mq, 4) + ') + ' + N(d.Pp_min_kgf, 0), 'Qrt = ' + N(d.Qrt_kgf, 0) + ' kgf'),
          P('Tração solicitante', 'Td = γf · Tmáx', N(d.gamma_f, 2) + ' × ' + N(d.T_max_kgf, 0), 'Td = ' + N(d.Td_kgf, 0) + ' kgf')],
        conclusao: conc(d.Qrt_kgf >= d.Td_kgf, 'FS = Qrt / Td = ' + N(d.Qrt_kgf, 0) + ' / ' + N(d.Td_kgf, 0) + ' = ' + N(d.Qrt_kgf / d.Td_kgf, 2)) };
    }
    if (ft === 'tcb' && esf === 'arrancamento') {
      const d = r.detalhe_arrancamento; if (!d) return null;
      return { dados: [['D (fuste)', N(d.D_m, 2) + ' m'], ['Db (base)', N(d.Db_m, 2) + ' m'], ['Le (comprimento equivalente)', N(d.Le_m, 2) + ' m'], ['γ', N(d.gamma_kgf_m3, 0) + ' kgf/m³'], ['φ', N(d.phi_graus, 1) + '°'], ['c', N(d.c_kgf_m2, 0) + ' kgf/m²'], ['T máx (tração)', N(d.T_max_kgf, 0) + ' kgf'], ['γf geotécnico', N(d.gamma_f, 2)]],
        passos: [P('Resistência da base', 'Qbase = (Ab − A) · fator · coef · (γ·Le·tanφ + c)', '(' + N(d.area_base_m2, 4) + ' − ' + N(d.area_m2, 4) + ') × ' + N(d.fator_base, 4) + ' × ' + N(d.coef_base, 4) + ' × (' + N(d.gamma_kgf_m3, 0) + '×' + N(d.Le_m, 2) + '×tan' + N(d.phi_graus, 1) + '° + ' + N(d.c_kgf_m2, 0) + ')', 'Qbase = ' + N(d.Qbase_kgf, 1) + ' kgf'),
          P('Coeficientes do fuste (Biarez)', 'D/R = Le/(D/2) · α = −φ/8 · m = −45° + φ/2 + α', '', 'D/R = ' + N(d.D_sobre_R, 3) + ' · α = ' + N(d.alfa_graus, 2) + '° · f/h = ' + N(d.f_sobre_h, 4) + ' · Mc = ' + N(d.Mc, 4) + ' · Mφγ = ' + N(d.Mphi_gamma, 4)),
          P('Resistência do fuste', 'Qfuste = π · D · Le · (c·Mc + γ·Le·Mφγ)', 'π × ' + N(d.D_m, 2) + ' × ' + N(d.Le_m, 2) + ' × (' + N(d.c_kgf_m2, 0) + '×' + N(d.Mc, 4) + ' + ' + N(d.gamma_kgf_m3, 0) + '×' + N(d.Le_m, 2) + '×' + N(d.Mphi_gamma, 4) + ')', 'Qfuste = ' + N(d.Qfuste_kgf, 1) + ' kgf'),
          P('Resistência total', 'Qr = Qbase + Qfuste + Pp,mín', N(d.Qbase_kgf, 1) + ' + ' + N(d.Qfuste_kgf, 1) + ' + ' + N(d.Pp_min_kgf, 0), 'Qr = ' + N(d.Qr_kgf, 1) + ' kgf'),
          P('Tração solicitante', 'Td = γf · Tmáx', N(d.gamma_f, 2) + ' × ' + N(d.T_max_kgf, 0), 'Td = ' + N(d.Td_kgf, 1) + ' kgf')],
        conclusao: conc(d.Qr_kgf >= d.Td_kgf, 'FS = Qr / Td = ' + N(d.Qr_kgf, 1) + ' / ' + N(d.Td_kgf, 1) + ' = ' + N(d.Qr_kgf / d.Td_kgf, 2)) };
    }
    if (ft !== 'sap' && esf === 'tombamento' && autor === 'broms_livro') {
      const x = (r.autores_tombamento || {}).broms_livro; if (!x || x.erro) return null;
      return { dados: [['B (D do fuste)', N((r.detalhe_tombamento || {}).D_m, 2) + ' m'], ['L enterrado', N((r.detalhe_tombamento || {}).L_m, 2) + ' m'], ['e (G máx)', N(x.e_m, 2) + ' m'], ["γ′", N(x.gamma_efetivo_kgf_m3, 0) + ' kgf/m³'], ['Kp', N((r.detalhe_tombamento || {}).Kp, 3)], ['Su (= c)', N(coes, 0) + ' kgf/m²'], ['Mu (armadura N1)', x.Mu_kgfm == null ? '—' : N(x.Mu_kgfm, 0) + ' kgf·m'], ['H = γf · resultante', N(x.H_kgf, 0) + ' kgf']],
        passos: [P('Estaca curta: ruptura do solo', x.modelo_solo === 'argila' ? 'Hu·(e + 1,5B + 0,5·z0) = 2,25·B·Su·(L − 1,5B − z0)², z0 = Hu/(9·Su·B)  (Eqs. 15.83–15.85)' : 'Hu = 0,5 · γ′ · B · L³ · Kp / (e + L)  (Eq. 15.77)', '', 'Hu curta = ' + N(x.Hu_curta_kgf, 0) + ' kgf'),
          P('Estaca longa: rótula plástica no fuste', x.modelo_solo === 'argila' ? 'Mu = Hu·(e + 1,5B + 0,5·z0)' : 'Hu · (e + 0,55·√(Hu/(γ′·B·Kp))) = Mu  (Eqs. 15.78 e 15.79)', x.Mu_kgfm == null ? '' : 'Mu = ' + N(x.Mu_kgfm, 0) + ' kgf·m', 'Hu longa = ' + (x.Hu_longa_kgf == null ? '—' : N(x.Hu_longa_kgf, 0) + ' kgf')),
          P('Carga de ruptura que vale', 'Hu = menor entre curta e longa' + (x.Hu_areia_kgf != null && x.Hu_argila_kgf != null ? ' (e entre areia e argila)' : ''), '', 'Hu = ' + N(x.Hu_kgf, 0) + ' kgf · governa a estaca ' + x.caso)],
        conclusao: conc(ok(x.fs), 'FS = Hu / H = ' + N(x.Hu_kgf, 0) + ' / ' + N(x.H_kgf, 0) + ' = ' + N(x.fs, 2) + ' · método novo, validar') };
    }
    if (ft !== 'sap' && esf === 'tombamento' && /^winkler/.test(autor)) {
      const x = (r.autores_tombamento || {})[autor]; if (!x || x.erro) return null;
      if (x.nao_aplica) return { dados: [], passos: [P('Não se aplica', '', '', x.nao_aplica)], conclusao: { texto: 'Hipótese não aplicável a este solo.', cor: 'var(--ax-texto2)', bg: 'var(--ax-cab)', rotulo: 'NÃO SE APLICA' } };
      const CLS = { areia_fofa: 'areia fofa', areia_media: 'areia medianamente compacta', areia_compacta: 'areia compacta', argila_mole: 'argila mole', argila_rija: 'argila rija', argila_muito_rija: 'argila muito rija', argila_dura: 'argila dura' };
      const pf = (x.perfil || []).filter(p => p.z_m >= -1e-9), linhas = []; if (pf.length) { const zmax = pf[pf.length - 1].z_m; for (let z = 0; z <= zmax + 1e-9; z += 0.5) { const p = pf.reduce((m, q) => (Math.abs(q.z_m - z) < Math.abs(m.z_m - z) ? q : m)); linhas.push([N(z, 2), N(p.y_mm, 2), N(p.M_kgfm, 0)]); } }
      return { dados: [['Solo considerado', CLS[x.classe_solo] || x.classe_solo], ['EI do fuste', N(x.EI_kgfm2, 0) + ' kgf·m²'], ['H no topo do concreto', N(x.H_kgf, 0) + ' kgf'], ['Limite de deslocamento', N(x.y_limite_mm, 0) + ' mm']],
        passos: [P('Molas do solo (a cada metro)', 'Areia: K = nh·z·Δz · argila mole: idem · argila rija a dura: K = kh·B·Δz (coeficientes das Tabs. 15.1, 15.2 e 6.1 × 0,30/B)', '', 'classe ' + (CLS[x.classe_solo] || x.classe_solo)),
          P('Fuste como viga elástica sobre as molas', 'EI = Eci · π · D⁴ / 64, Eci = 5600·√fck; topo e ponta livres', '', 'y topo = ' + N(x.y_topo_mm, 2) + ' mm · y no terreno = ' + N(x.y_terreno_mm, 2) + ' mm · Mmáx = ' + N(x.M_max_kgfm, 0) + ' kgf·m a ' + N(x.z_M_max_m, 2) + ' m'),
          P('Deslocamento e momento ao longo do fuste', '', '', '', T(['Profundidade z (m)', 'Deslocamento (mm)', 'Momento (kgf·m)'], linhas))],
        conclusao: conc(!!x.atende, 'Deslocamento máximo = ' + N(x.y_max_mm, 2) + ' mm ' + (x.atende ? '≤ ' : '> ') + N(x.y_limite_mm, 0) + ' mm · método novo, validar') };
    }
    // ---------------- sapata
    if (ft === 'sap') {
      const d = r.detalhe_geotecnia; if (!d) return null;
      const dadosBase = [['A (base)', N(d.A_m, 2) + ' m'], ['a (fuste)', N(d.a_m, 2) + ' m'], ['L (profundidade)', N(d.L_m, 2) + ' m'], ['G máx', N(d.G_max_m, 2) + ' m'], ['γ', N(d.gamma_kgf_m3, 0) + ' kgf/m³'], ['φ', N(d.phi_graus, 1) + '°'], ['c', N(d.c_kgf_m2, 0) + ' kgf/m²'], ['γf geotécnico', N(d.coef_geo, 2)]];
      const comp = tb.compressao || [], trac = tb.tracao || [];
      if (esf === 'compressao') return { dados: dadosBase.concat([['σadm de referência', N(d.sigma_adm_ref_kgf_cm2, 2) + ' kgf/cm²'], ['Solo-cimento', d.solo_cimento]]),
        passos: [fat(d),
          P('Tensão admissível (Terzaghi)', 'σadm = [ c·Nc·Sc + γ·L·Nq·Sq + ½·γ·A·Nγ·0,6 ] / 3', '[ ' + N(d.c_kgf_m2, 0) + '×' + N(d.Nc, 3) + '×' + N(d.Sc, 3) + ' + ' + N(d.gamma_kgf_m3, 0) + '×' + N(d.L_m, 2) + '×' + N(d.Nq, 3) + '×' + N(d.Sq, 3) + ' + ½×' + N(d.gamma_kgf_m3, 0) + '×' + N(d.A_m, 2) + '×' + N(d.Ngamma, 3) + '×0,6 ] / 3 / 10⁴', 'σadm = ' + N(d.sigma_adm_kgf_cm2, 3) + ' kgf/cm²'),
          P('Critério empírico', 'σemp = σadm,ref + γ·L / 10⁴', N(d.sigma_adm_ref_kgf_cm2, 2) + ' + ' + N(d.gamma_kgf_m3, 0) + ' × ' + N(d.L_m, 2) + ' / 10⁴', 'σemp = ' + N(d.sigma_emp_kgf_cm2, 3) + ' kgf/cm²'),
          P('Tensões e FS por hipótese', 'σméd = (γf·V + PfM + Ps)/A² · σborda = σméd + 6·(T + L)·(L + Gmáx)/A³ · FS = mín(σadm/σméd ; fator·σadm/σborda)', 'fator 1,3 nas hipóteses de vento e 1,0 nas sem vento',
            '', T(['Hipótese', 'Tipo', 'V (kgf)', 'σméd', 'σborda', 'Fator', 'FS', 'FS emp.'], comp.map(h => [h.hipotese, h.tipo_carga === 'construcao' ? 'sem vento' : 'vento', N(h.V, 0), N(h.sigma_media, 3), N(h.sigma_borda, 3), h.tipo_carga === 'construcao' ? '1,0' : '1,3', N(h.FS_compressao, 2), N(h.FS_empirico, 2)])))],
        conclusao: conc(ok(r.FS_compressao_min) && ok(r.FS_empirico_min), 'FS mínimo = ' + N(r.FS_compressao_min, 2) + ' (hipótese ' + r.hip_compressao + ') · FS empírico mínimo = ' + N(r.FS_empirico_min, 2)) };
      if (esf === 'arrancamento') return { dados: dadosBase,
        passos: [P('Domínio do método', 'D = La + Lf < Dc = 2,5 · (A − a)', 'Dc = 2,5 × (' + N(d.A_m, 2) + ' − ' + N(d.a_m, 2) + ')', 'D = ' + N(d.D_m, 2) + ' m < Dc = ' + N(d.Dc_m, 2) + ' m'),
          P('Resistência ao arrancamento (Biarez)', 'Qrt = 4 · A · D² · γ · Mγ + Pfm + Ps', '', 'Qrt = ' + N(d.Qrt_kgf, 0) + ' kgf'),
          P('FS por hipótese de tração', 'FS = Qrt / (γf · V)', '', '', T(['Hipótese', 'V (kgf)', 'FS arrancamento'], trac.map(h => [h.hipotese, N(h.V, 0), N(h.FS_arrancamento, 2)])))],
        conclusao: conc(ok(r.FS_arrancamento_min), 'FS mínimo = ' + N(r.FS_arrancamento_min, 2) + ' (hipótese ' + r.hip_arrancamento + ')') };
      if (esf === 'tombamento') return { dados: dadosBase,
        passos: [P('Momentos por hipótese de tração', 'Mtomb = (γf·T − PfM)·A/3 + γf·H·(L + Gmáx) · Meq = Qrt·A/3', 'Qrt = ' + N(d.Qrt_kgf, 0) + ' kgf', '',
            T(['Hipótese', 'V (kgf)', 'H (kgf)', 'Mtomb (kgf·m)', 'Meq (kgf·m)', 'FS', 'FS USBR'], trac.map(h => [h.hipotese, N(h.V, 0), N(h.H_max, 0), N(h.Mtomb, 0), N(h.Meq, 0), N(h.FS_tombamento, 2), N(h.FS_USBR, 2)])))],
        conclusao: conc(ok(r.FS_tombamento_min), 'FS mínimo = Meq / Mtomb = ' + N(r.FS_tombamento_min, 2) + ' (hipótese ' + r.hip_tombamento + ') · USBR informativo') };
      if (esf === 'deslizamento') return { dados: dadosBase,
        passos: [P('Resistência ao deslizamento por hipótese', 'FS = [ (V + Pfm + Ps) · tanφ + A² · c ] / (γf · HR)', 'tanφ = ' + N(Math.tan(d.phi_graus * Math.PI / 180), 4) + ' · A² = ' + N(d.A_m * d.A_m, 3) + ' m²', '',
            T(['Hipótese', 'V (kgf)', 'T (kgf)', 'L (kgf)', 'FS deslizamento'], comp.map(h => [h.hipotese, N(h.V, 0), N(h.T, 0), N(h.L_carga, 0), N(h.FS_deslizamento, 2)])))],
        conclusao: conc(ok(r.FS_deslizamento_min), 'FS mínimo = ' + N(r.FS_deslizamento_min, 2) + ' (hipótese ' + r.hip_deslizamento + ')') };
    }
    return null;
  }

  // ---------- montar entrada / rodar ----------
  montarEntrada() {"""
troca("""  // ---------- montar entrada / rodar ----------
  montarEntrada() {""", METODO)

# o cálculo detalhado usa os passos
troca("""    const calc = d ? { titulo: e.nome + ' · ' + a.nome + ' · solo ' + solo, autorNome: e.nome + ' · ' + a.nome, podeRel,""",
      """    const mem = a ? this.passosAutor(ft, e.id, a.id, run, solo, r) : null;
    const calc = d ? { titulo: e.nome + ' · ' + a.nome + (solo ? ' · solo ' + solo : ''), autorNome: e.nome + ' · ' + a.nome, podeRel,
      temMem: !!mem, semMem: !mem, memDados: mem ? mem.dados.map(([l, v]) => ({ l, v })) : [],
      memPassos: mem ? mem.passos.map((p, k) => Object.assign({ n: k + 1, temFormula: !!p.formula, temConta: !!p.conta, temRes: !!p.resultado, temTab: !!(p.tabela && p.tabela.rows.length),
        tabHead: p.tabela ? p.tabela.head.map(t => ({ t })) : [], tabRows: p.tabela ? p.tabela.rows.map(c => ({ cells: c.map(t => ({ t: String(t) })) })) : [],
        tabCols: 'repeat(' + (p.tabela ? p.tabela.head.length : 1) + ',minmax(90px,1fr))' }, p)) : [],
      memConc: mem ? mem.conclusao : { texto: '', cor: '', bg: '', rotulo: '' },""")

# layout da tela do cálculo detalhado (nível 3)
a = s.index('<sc-if value="{{ nivAutor }}">')
i = s.index('        <div style="padding:12px 16px;display:flex;flex-direction:column;gap:6px;background:var(--ax-cab)">', a)
j = s.index('      </section>', i)
NOVO = """        <sc-if value="{{ calc.temMem }}">
        <div style="padding:14px 16px;border-bottom:1px solid var(--ax-borda)">
          <div style="font:600 11px 'JetBrains Mono',monospace;letter-spacing:.06em;color:var(--ax-texto2);margin-bottom:8px">DADOS DE ENTRADA</div>
          <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:8px">
            <sc-for list="{{ calc.memDados }}" as="dd"><div style="padding:8px 10px;border:1px solid var(--ax-borda);border-radius:8px;background:var(--ax-cab)"><div style="font:500 11px 'Inter',sans-serif;color:var(--ax-texto2)">{{ dd.l }}</div><div style="font:600 13.5px 'JetBrains Mono',monospace;color:var(--ax-texto)">{{ dd.v }}</div></div></sc-for>
          </div>
        </div>
        <div style="display:flex;flex-direction:column">
          <sc-for list="{{ calc.memPassos }}" as="ps">
            <div style="display:grid;grid-template-columns:36px 1fr;gap:12px;padding:14px 16px;border-bottom:1px solid var(--ax-borda)">
              <div style="width:28px;height:28px;border-radius:9999px;background:var(--ax-primaria-suave);color:var(--ax-primaria-texto);display:flex;align-items:center;justify-content:center;font:700 13px 'Inter',sans-serif">{{ ps.n }}</div>
              <div style="display:flex;flex-direction:column;gap:6px;min-width:0">
                <div style="font:600 13.5px 'Inter',sans-serif;color:var(--ax-texto)">{{ ps.titulo }}</div>
                <sc-if value="{{ ps.temFormula }}"><div style="font:500 12.5px/1.6 'JetBrains Mono',monospace;color:var(--ax-texto)">{{ ps.formula }}</div></sc-if>
                <sc-if value="{{ ps.temConta }}"><div style="font:400 12.5px/1.6 'JetBrains Mono',monospace;color:var(--ax-texto2)">= {{ ps.conta }}</div></sc-if>
                <sc-if value="{{ ps.temRes }}"><div style="align-self:flex-start;padding:4px 10px;border-radius:8px;background:var(--ax-cab);font:600 13px 'JetBrains Mono',monospace;color:var(--ax-texto)">{{ ps.resultado }}</div></sc-if>
                <sc-if value="{{ ps.temTab }}">
                <div style="overflow-x:auto;border:1px solid var(--ax-borda);border-radius:8px"><div style="min-width:520px">
                  <div style="display:grid;grid-template-columns:{{ ps.tabCols }};gap:8px;padding:7px 12px;background:var(--ax-cab);font:600 11px 'Inter',sans-serif;color:var(--ax-texto2)"><sc-for list="{{ ps.tabHead }}" as="h"><span>{{ h.t }}</span></sc-for></div>
                  <sc-for list="{{ ps.tabRows }}" as="rw"><div style="display:grid;grid-template-columns:{{ ps.tabCols }};gap:8px;padding:5px 12px;border-top:1px solid var(--ax-borda);font:400 12.5px 'JetBrains Mono',monospace"><sc-for list="{{ rw.cells }}" as="cl"><span>{{ cl.t }}</span></sc-for></div></sc-for>
                </div></div>
                </sc-if>
              </div>
            </div>
          </sc-for>
        </div>
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px;padding:14px 16px;background:{{ calc.memConc.bg }}">
          <span style="padding:3px 12px;border-radius:9999px;background:{{ calc.memConc.cor }};color:#fff;font:700 11.5px 'Inter',sans-serif;letter-spacing:.04em">{{ calc.memConc.rotulo }}</span>
          <span style="font:600 13.5px 'JetBrains Mono',monospace;color:var(--ax-texto)">{{ calc.memConc.texto }}</span>
        </div>
        </sc-if>
        <sc-if value="{{ calc.semMem }}"><div style="padding:16px;font:400 12.5px 'Inter',sans-serif;color:var(--ax-texto2)">Sem resultado deste autor para este solo — calcule a fundação e confira os erros.</div></sc-if>
"""
s = s[:i] + NOVO + s[j:]
# quando nenhum solo foi calculado, o nível 3 avisa em vez de "solo undefined"
troca("""    <sc-if value="{{ temCalc }}">
    <div style="display:flex;flex-direction:column;gap:14px;max-width:1100px">""", """    <sc-if value="{{ semCalc }}"><div style="padding:16px;border:1px dashed var(--ax-borda-forte);border-radius:12px;font:500 13px 'Inter',sans-serif;color:var(--ax-texto2)">Nenhum solo calculado para mostrar — calcule a fundação e confira os erros.</div></sc-if>
    <sc-if value="{{ temCalc }}">
    <div style="display:flex;flex-direction:column;gap:14px;max-width:1100px">""")
# sem solo calculado (ou sem autor calculado) não há cálculo detalhado
troca("""    const d = a && a.detalhe ? a.detalhe(run, solo, r) : null;
    const relA = this.autorRel(ft, e.id) === a.id, podeRel = a.pend""", """    const d = solo && a && a.detalhe ? a.detalhe(run, solo, r) : null;
    const relA = !!a && this.autorRel(ft, e.id) === a.id, podeRel = !!a && a.pend""")
troca("""    const mem = a ? this.passosAutor(""", """    const mem = d ? this.passosAutor(""")
# conta: substituições numéricas ganham "= "; notas explicativas (Ql = …, fator 1,3 …) aparecem sem ele
troca("""      memPassos: mem ? mem.passos.map((p, k) => Object.assign({ n: k + 1,""",
      """      temDados: !!(mem && mem.dados.length),
      memPassos: mem ? mem.passos.map((p, k) => Object.assign({ n: k + 1, contaTxt: (/^([0-9(\\[½π]|tan²\\()/.test(p.conta) ? '= ' : '') + p.conta,""")
troca("""<div style="font:400 12.5px/1.6 'JetBrains Mono',monospace;color:var(--ax-texto2)">= {{ ps.conta }}</div>""",
      """<div style="font:400 12.5px/1.6 'JetBrains Mono',monospace;color:var(--ax-texto2)">{{ ps.contaTxt }}</div>""")
troca("""        <sc-if value="{{ calc.temMem }}">
        <div style="padding:14px 16px;border-bottom:1px solid var(--ax-borda)">""", """        <sc-if value="{{ calc.temMem }}">
        <sc-if value="{{ calc.temDados }}">
        <div style="padding:14px 16px;border-bottom:1px solid var(--ax-borda)">""")
troca("""<div style="font:600 13.5px 'JetBrains Mono',monospace;color:var(--ax-texto)">{{ dd.v }}</div></div></sc-for>
          </div>
        </div>""", """<div style="font:600 13.5px 'JetBrains Mono',monospace;color:var(--ax-texto)">{{ dd.v }}</div></div></sc-for>
          </div>
        </div>
        </sc-if>""")

P.write_text(s, encoding="utf-8")
print("ok")
