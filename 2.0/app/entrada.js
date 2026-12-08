// Projeto (estado 2.0) → `entrada` da API Python (mesmo formato do montarEntrada da v1, mais o tipo de carga).
(function (raiz) {
  'use strict';

  const TIPO = { tsb: 'tubulao_sem_base', tcb: 'tubulao_com_base', sap: 'sapata' };
  const FUND = { tsb: 'T', tcb: 'TB', sap: 'S' };
  const clonar = o => JSON.parse(JSON.stringify(o));
  const estadoMod = () => (raiz.F2 && raiz.F2.estado) || require('./estado.js');

  function afloramentosCm(min, max) {
    const mn = Math.round(min * 100), mx = Math.round(max * 100), l = [];
    if (Number.isFinite(mn) && Number.isFinite(mx) && mx >= mn) {
      for (let x = mn; x <= mx && l.length < 200; x += 10) l.push(x);
      if (l[l.length - 1] !== mx) l.push(mx);
    }
    return l;
  }

  // `item` é o ItemTipo (estado v3: F[solo].tipos[tipo])
  function geometriaDoSolo(item, modo) {
    if (modo === 'dimensionar') return null;
    if (item.modo === 'verificar') return item.geometria;
    return item.adotada ? item.adotada.geometria : null;
  }

  /**
   * montar(estado, torreId, tipId, {modo: 'verificar'|'dimensionar', tipo: 'tsb'|'tcb'|'sap', solos?: string[], apenasAdotados?: boolean})
   * → {entrada, erros, avisos}
   * - verificar: geometria digitada (modo verificar) ou a adotada (modo dimensionar); solo sem nenhuma fica de fora (aviso).
   * - dimensionar: só os afloramentos; a geometria vem da busca (grade do Padrão ARAXA do projeto).
   */
  function montar(estado, torreId, tipId, { modo, tipo, solos: filtro, apenasAdotados = false } = {}) {
    const erros = [], avisos = [];
    const T = estado.torres.find(t => t.id === torreId);
    const tip = estado.tipificacoes.find(t => t.id === tipId);
    if (!T) return { entrada: null, erros: ['torre não encontrada'], avisos };
    if (!tip) return { entrada: null, erros: ['tipificação não encontrada'], avisos };
    if (T.tipoEstrutura === 'estaiada') return { entrada: null, erros: ['Estrutura estaiada: dimensionamento a implementar.'], avisos };
    const P = estado.padrao, M = P.materiais;
    const F0 = (estado.fund[torreId] || {})[tipId] || {};
    const F = {};      // solo sem item no estado usa os padrões (itemSolo)
    for (const s of tip.solos) F[s.nome] = F0[s.nome] || estadoMod().itemSolo();
    const doTipo = nome => F[nome].tipos[tipo];
    const sis = T.sistema || 'ort';
    const C = (T.cargas && T.cargas[sis]) || { compressao: [], tracao: [] };

    const hip = h => ({ hipotese: String(h.hipotese), descricao: h.descricao || '', tipo_carga: h.tipo_carga,
                        vertical_kgf: h.vertical_kgf, transversal_kgf: h.transversal_kgf, longitudinal_kgf: h.longitudinal_kgf });
    if (!C.compressao.length) erros.push('Informe ao menos uma hipótese de compressão.');
    const semTipo = C.compressao.concat(C.tracao).filter(h => !h.tipo_carga).map(h => h.hipotese);
    if (semTipo.length) erros.push(`Classifique o tipo de carga (vento ou construção) das hipóteses: ${semTipo.join(', ')}.`);

    const ordem = {};
    tip.solos.forEach((s, i) => { ordem[s.nome] = i; });
    const escolhidos = tip.solos.filter(s => {
      const it = doTipo(s.nome);
      if (!it) return false;
      if (filtro && !filtro.includes(s.nome)) return false;
      if (apenasAdotados && F[s.nome].adotado !== tipo) return false;
      if (modo === 'dimensionar') return it.modo === 'dimensionar';
      if (!geometriaDoSolo(it, modo)) { avisos.push(`Solo ${s.nome}: sem geometria digitada nem adotada.`); return false; }
      return true;
    });
    if (!escolhidos.length) erros.push('Nenhum solo para calcular com este tipo de fundação.');

    const stub = clonar(T.stub);
    const base = {
      tipo: TIPO[tipo], nome_torre: T.nome, tipo_fundacao: FUND[tipo], stub,
      cargas_compressao: C.compressao.map(hip), cargas_tracao: C.tracao.map(hip),
      tipificacao: tip.nome, sistema_cargas: sis === 'ret' ? 'Retangulares' : 'Ortogonais',
      linha: ((estado.linhas || []).find(l => l.id === T.linhaId) || {}).nome || '',
    };

    let entrada;
    if (tipo === 'sap') {
      entrada = Object.assign(base, {
        stub_sapata: { h_mm: stub.altura_real_mm, H_mm: stub.altura_vertical_mm, enterrado_vertical_mm: stub.altura_enterrada_mm,
                       nivel_concreto_mm: stub.nivel_concreto_mm, sec_beta: stub.secante_beta_real,
                       sec_alfa_long: stub.secante_alfa_longitudinal, sec_alfa_trans: stub.secante_alfa_transversal },
        materiais: { fck_mpa: M.fck_mpa, fck_kgf_cm2: M.fck_mpa * 10, fyk_kgf_cm2: M.fyk_mpa * 10, gamma_c: M.gamma_concreto_demais,
                     gamma_s: M.gamma_aco, gamma_concreto: M.peso_especifico_concreto_kgf_m3, gamma_aco: M.peso_especifico_aco_kgf_m3,
                     cob_cm: M.cobrimento_cm },
        coef_geo: M.coef_geotecnico, coef_estr: M.coef_estrutural, geometrias: {},
        solos: escolhidos.map(s => {
          const sp = F[s.nome].sap || {};
          const o = { nome: s.nome, gamma: s.gamma_kgf_m3, phi: s.phi_graus, coesao: s.coesao_kgf_m2,
                      solo_cimento: sp.solo_cimento === 'Sim' ? 'Sim' : 'Não', sigma_adm: sp.sigma_adm, gamma_sc: sp.gamma_sc,
                      gmin: F[s.nome].afl.min, gmax: F[s.nome].afl.max, barra_base_mm: sp.barra_base_mm, barra_fuste_mm: sp.barra_fuste_mm,
                      barras_extra_base: sp.barras_extra_base };
          const g = geometriaDoSolo(doTipo(s.nome), modo);
          if (g) for (const k of ['A', 'a', 'La', 'Lb', 'Lf']) o[k] = g[k];
          return o;
        }),
      });
    } else {
      const geometrias = {}, afl = {};
      for (const s of escolhidos) {
        const it = doTipo(s.nome), aflSolo = F[s.nome].afl;
        const g = geometriaDoSolo(it, modo);
        if (g) {
          // a tela guarda G mín/G máx no solo (it.afl); no tubulão com base completa rodapé, ângulo e critério do padrão
          geometrias[s.nome] = Object.assign(
            tipo === 'tcb' ? { altura_rodape_m: P.tubulao_com_base.altura_rodape_m, angulo_base_graus: P.tubulao_com_base.angulo_base_graus,
                               profundidade_tensao_admissivel: 'fuste' } : {},
            clonar(g), aflSolo ? { afloramento_min_m: aflSolo.min, afloramento_max_m: aflSolo.max } : {});
          for (const k of Object.keys(geometrias[s.nome])) if (geometrias[s.nome][k] === null) delete geometrias[s.nome][k];
        } else {
          geometrias[s.nome] = { afloramento_min_m: aflSolo.min, afloramento_max_m: aflSolo.max };
          if (tipo === 'tcb') Object.assign(geometrias[s.nome], {
            profundidade_tensao_admissivel: (it.geometria && it.geometria.profundidade_tensao_admissivel) || 'fuste',
            altura_rodape_m: P.tubulao_com_base.altura_rodape_m, angulo_base_graus: P.tubulao_com_base.angulo_base_graus });
        }
        const gg = geometrias[s.nome];
        afl[s.nome] = afloramentosCm(gg.afloramento_min_m, gg.afloramento_max_m);
      }
      entrada = Object.assign(base, {
        materiais: { fck_mpa: M.fck_mpa, fyk_mpa: M.fyk_mpa, gamma_aco: M.gamma_aco, gamma_concreto: M.gamma_concreto_tubulao,
                     peso_especifico_concreto_kgf_m3: M.peso_especifico_concreto_kgf_m3,
                     peso_especifico_aco_kgf_m3: M.peso_especifico_aco_kgf_m3, cobrimento_cm: M.cobrimento_cm,
                     coef_geotecnico: M.coef_geotecnico, coef_estrutural: M.coef_estrutural },
        solos: escolhidos.map(s => Object.assign({ ordem: ordem[s.nome], nome: s.nome, gamma_kgf_m3: s.gamma_kgf_m3, phi_graus: s.phi_graus,
                                      coesao_kgf_m2: s.coesao_kgf_m2, aderencia_kgf_cm2: s.aderencia_kgf_cm2, submerso: !!s.submerso },
          // molas do Winkler (cap. 15): só quando informados; sem eles o motor usa a tabela do livro pela coesão
          s.classe_solo ? { classe_solo: s.classe_solo } : {},
          typeof s.coef_reacao_mn_m3 === 'number' ? { coef_reacao_mn_m3: s.coef_reacao_mn_m3 } : {})),
        geometrias, armaduras: clonar(P.armaduras), afloramentos_cm: afl,
        excentricidade_horizontal_mm: stub.e_horiz_mm != null ? stub.e_horiz_mm : 0,
        acrescimo_nivelamento_n1_m: tipo === 'tcb' ? (T.nivelamento_n1_m || 0) : 0,
      });
    }
    // autores escolhidos pelo engenheiro, por solo e esforço (sem escolha vale o mais conservador, no motor)
    const autores = {};
    for (const s of escolhidos) {
      const a = doTipo(s.nome).autores;
      if (a && Object.keys(a).length) autores[s.nome] = clonar(a);
    }
    if (Object.keys(autores).length) entrada.autores = autores;
    if (modo === 'dimensionar') {
      entrada.grade = clonar(P.grade);
      entrada.solos_dimensionar = escolhidos.map(s => s.nome);
    }
    return { entrada, erros, avisos };
  }

  const api = { montar, afloramentosCm, TIPO };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.entrada = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
