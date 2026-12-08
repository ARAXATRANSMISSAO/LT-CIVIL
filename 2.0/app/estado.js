// Estado do projeto da 2.0: valores padrão, salvar/abrir (arquivo e localStorage) e conversão de projetos da v1.
(function (raiz) {
  'use strict';

  const CHAVE_LOCAL = 'fundacoes_app_v2';
  const formato = (raiz.F2 && raiz.F2.formato) || (typeof require === 'function' ? require('./formato.js') : null);
  const clonar = o => JSON.parse(JSON.stringify(o));

  function padraoAraxa() {
    const emb = raiz.F2_EMBUTIDOS || (typeof window !== 'undefined' && window.F2_EMBUTIDOS);
    if (!emb) throw new Error('F2_EMBUTIDOS não carregado (app/embutidos.js)');
    return JSON.parse(emb.py['fundacoes/padrao_araxa.json']);
  }

  function torreVazia(id, nome) {
    return {
      id, nome, linhaId: 'l1', tips: ['tp1'], sistema: 'ort', fornecedor: '', tipoEstrutura: 'autoportante',
      stub: { codigo: '', altura_real_mm: 740, altura_vertical_mm: 736.4, altura_enterrada_mm: 200, espessura_mm: 10.2,
              nivel_concreto_mm: 0, secante_beta_real: 1, secante_alfa_transversal: 1, secante_alfa_longitudinal: 1 },
      geom: { largura_aba_mm: 150, base_transversal_m: 6, base_longitudinal_m: 6, deflexao_graus: 0 },
      cargas: { ort: { compressao: [], tracao: [] }, ret: { compressao: [], tracao: [] } },
    };
  }

  const TIPOS_ID = ['tsb', 'tcb', 'sap'];
  const itemTipo = () => ({ modo: 'dimensionar', geometria: null, adotada: null, escolhaManual: false, autores: {}, autoresMotivo: {} });
  const PES = ['A', 'B', 'C', 'D'];
  /** Pés de uma torre da linha (Tipificação), vazios. */
  const pesVazios = () => Object.fromEntries(PES.map(p => [p, { tipId: null, solo: null, afl_m: null }]));

  /** Item de um solo (versão 3): os três tipos de fundação são calculados; `adotado` é a escolha do engenheiro. */
  function itemSolo(afl) {
    const a = afl ? { min: afl.min, max: afl.max } : { min: 0.3, max: 1.5 };
    const tipos = {};
    for (const k of TIPOS_ID) tipos[k] = itemTipo();
    return { adotado: null, afl: a, tipos,
             sap: { sigma_adm: 2, solo_cimento: 'Não', gamma_sc: 1800, gmin: a.min, gmax: a.max,       // padrões da v1 (solo III)
                    barra_base_mm: 12.5, barra_fuste_mm: 16, barras_extra_base: 0 } };
  }

  /** Estado versão 2 (um `tipo` por solo) → versão 3. Itens que já têm `tipos` ficam como estão. */
  function migrarV2(estado) {
    for (const porTip of Object.values(estado.fund || {})) {
      for (const solos of Object.values(porTip || {})) {
        for (const [nome, it] of Object.entries(solos || {})) {
          if (!it || it.tipos) continue;
          const novo = itemSolo(it.afl);
          if (it.tipo && novo.tipos[it.tipo]) {
            novo.tipos[it.tipo] = { modo: it.modo || 'dimensionar', geometria: it.geometria || null, adotada: it.adotada || null,
                                    escolhaManual: !!it.escolhaManual, autores: {}, autoresMotivo: {} };
            novo.adotado = it.tipo;
          }
          if (it.sap) novo.sap = Object.assign(novo.sap, it.sap);
          solos[nome] = novo;
        }
      }
    }
    estado.versao = 3;
    return estado;
  }

  /** Estado v2 ou v3 → v4: tipo de estrutura, torres da linha (Tipificação) e autores escolhidos. Só completa o que falta. */
  function migrar(estado) {
    migrarV2(estado);
    for (const t of estado.torres || []) if (!t.tipoEstrutura) t.tipoEstrutura = 'autoportante';
    for (const l of estado.linhas || []) if (!Array.isArray(l.torresLinha)) l.torresLinha = [];
    for (const porTip of Object.values(estado.fund || {})) {
      for (const solos of Object.values(porTip || {})) {
        for (const it of Object.values(solos || {})) {
          for (const t of Object.values((it && it.tipos) || {})) {
            if (!t.autores) t.autores = {};
            if (!t.autoresMotivo) t.autoresMotivo = {};
          }
        }
      }
    }
    estado.versao = 4;
    return estado;
  }

  function padrao() {
    return {
      versao: 4,
      linhas: [{ id: 'l1', nome: 'LT 1', torresLinha: [] }],
      torres: [torreVazia('t1', 'Torre 1')],
      tipificacoes: [{ id: 'tp1', nome: 'Conjunto 1', solos: [] }],
      fund: {},
      padrao: padraoAraxa(),
      alteracoes: {},
      avancado: false,
      doc: { numDoc: '', numEmp: '', unidade: '', local: '', codInst: '', tag: '', titulo: 'FUNDAÇÕES DAS TORRES — TORRE {torre}',
             subtitulo: '{fundacao} — {torre}-{tipo}', numForn: '', rev: '0', revDesc: 'EMISSÃO INICIAL', status: 'PARA COMENTÁRIOS',
             data: '', projeto: 'EXECUTIVO', execucao: '', verificacao: '', aprovacao: '', ref11: '' },
      codigosFornecedor: {},
    };
  }

  function serializar(estado) {
    return JSON.stringify({ app: 'fundacoes', versao: 4, salvoEm: new Date().toISOString(), estado });
  }

  // ---------------------------------------------------------------- conversão v1 → v2
  // Padrões da v1 para o que o projeto não guardou (defGeoTB e defSap em v1_referencia/ui.js).
  const V1_TB_L = { I: 4, II: 4.6, III: 5.6, IV: 6.6, V: 7.7 };
  const V1_SAP = {
    I: { sigma_adm: 4, solo_cimento: 'Sim', A: 2.7, La: 0.45, gmax: 1.8, extra: 1 },
    II: { sigma_adm: 3, solo_cimento: 'Sim', A: 2.8, La: 0.5, gmax: 1.8, extra: 1 },
    III: { sigma_adm: 2, solo_cimento: 'Não', A: 3.4, La: 0.7, gmax: 1.6, extra: 0 },
  };

  function lista(txt) {
    return String(txt || '').split(/[;\s]+|,\s+/).map(x => Number(String(x).replace(',', '.'))).filter(x => !Number.isNaN(x));
  }

  function hip(c) {
    return { hipotese: String(c.hipotese), descricao: '', tipo_carga: null,
             vertical_kgf: c.vertical_kgf, transversal_kgf: c.transversal_kgf, longitudinal_kgf: c.longitudinal_kgf };
  }

  // A v1 guardava o que o engenheiro digitou como texto ("0,70", "20.500") e só convertia na hora do cálculo.
  const N = v => (v === '' || v === null || v === undefined ? null : (typeof v === 'number' ? v : formato.num(v)));
  function numerizar(o, exceto = []) {
    if (!o || typeof o !== 'object') return o;
    for (const k of Object.keys(o)) if (!exceto.includes(k) && (typeof o[k] === 'string' || o[k] === null)) o[k] = N(o[k]);
    return o;
  }
  function numerizarV1(s) {
    const cada = (obj, f) => Object.values(obj || {}).forEach(f);
    for (const t of s.torres || []) {
      numerizar(t.stub, ['codigo']);
      numerizar(t.geom);
      for (const sis of Object.values(t.cargas || {})) for (const lado of ['compressao', 'tracao']) (sis[lado] || []).forEach(h => numerizar(h, ['hipotese']));
    }
    for (const tp of s.tipificacoes || []) (tp.solos || []).forEach(so => numerizar(so, ['nome', 'submerso']));
    numerizar(s.mat);
    cada(s.fund, F => {
      if (F.arm) numerizar(F.arm, ['longs', 'estr', 'n1fix', 'n2fix']);
      cada(F.geo, g => numerizar(g, ['profundidade_tensao_admissivel']));
      cada(F.geoT, tip => cada(tip, g => numerizar(g, ['profundidade_tensao_admissivel'])));
      if (F.tb) { cada(F.tb.geoT, tip => cada(tip, g => numerizar(g, ['profundidade_tensao_admissivel']))); if (typeof F.tb.nivel === 'string') F.tb.nivel = N(F.tb.nivel); }
      if (F.sap) cada(F.sap.solos, tip => cada(tip, p => numerizar(p, ['solo_cimento', 'calc'])));
    });
    return s;
  }

  function migrarV1(s) {
    // migrações que a própria v1 fazia ao abrir projetos antigos (restaurar/normT)
    s = clonar(s);
    if (!s.tipificacoes && s.solos) s.tipificacoes = [{ id: 'tp1', nome: 'Tipificação 1', solos: s.solos }];
    s.torres = (s.torres || []).map(t => {
      t = Object.assign({}, t);
      if (!t.cargas) t.cargas = { ort: { compressao: t.compressao || [], tracao: t.tracao || [] }, ret: { compressao: [], tracao: [] } };
      delete t.compressao; delete t.tracao;
      if (!t.linhaId) t.linhaId = 'l1';
      if (!t.tips) t.tips = ['tp1'];
      return t;
    });
    if (!s.linhas) s.linhas = [{ id: 'l1', nome: 'LT 1' }];
    return s;
  }

  function geometriaV1(F, tipo, tipId, solo) {
    if (tipo === 'tcb') {
      const g = F.tb && F.tb.geoT && F.tb.geoT[tipId] && F.tb.geoT[tipId][solo];
      if (!g) return null;
      return Object.assign({ diametro_m: 1, diametro_base_m: 2, comprimento_enterrado_m: V1_TB_L[solo] || 5, altura_rodape_m: 0.2,
                             angulo_base_graus: 60, afloramento_min_m: 0.3, afloramento_max_m: 1.8,
                             profundidade_tensao_admissivel: 'fuste' }, g);
    }
    if (tipo === 'sap') {
      const p = F.sap && F.sap.solos && F.sap.solos[tipId] && F.sap.solos[tipId][solo];
      if (!p) return null;
      const d = V1_SAP[solo] || V1_SAP.III;
      return Object.assign({ A: d.A, a: 0.8, La: d.La, Lb: 0.2, Lf: 1.9 }, p);
    }
    const g = (F.geoT && F.geoT[tipId] && F.geoT[tipId][solo]) || (F.geo && F.geo[solo]);
    return g ? Object.assign({}, g) : null;
  }

  function deV1(v1) {
    const s = numerizarV1(migrarV1(v1));
    const e = padrao();
    const pad = padraoAraxa();
    e.linhas = clonar(s.linhas);
    e.tipificacoes = clonar(s.tipificacoes || []);
    if (s.doc) e.doc = Object.assign(e.doc, clonar(s.doc));
    // materiais e armaduras: o que diferir do Padrão ARAXA vira alteração registrada
    const avisos = [];
    const alterar = (caminho, valor) => {
      const [grupo, k] = caminho.split('.');
      if (valor === undefined || JSON.stringify(pad[grupo][k]) === JSON.stringify(valor)) return;
      e.padrao[grupo][k] = valor;
      e.alteracoes[caminho] = { padrao: pad[grupo][k], valor };
    };
    for (const [k, v] of Object.entries(s.mat || {})) if (k in pad.materiais) alterar('materiais.' + k, v);
    const arm = (s.fund && s.torres[0] && s.fund[s.torres[0].id] && s.fund[s.torres[0].id].arm) || null;
    if (arm) {
      alterar('armaduras.bitolas_longitudinais_disponiveis_mm', lista(arm.longs));
      alterar('armaduras.bitolas_estribos_disponiveis_mm', lista(arm.estr));
      for (const k of ['espacamento_longitudinal_min_cm', 'espacamento_longitudinal_ideal_min_cm',
                       'espacamento_longitudinal_ideal_max_cm', 'espacamento_longitudinal_max_cm']) alterar('armaduras.' + k, arm[k]);
    }
    const tipo = s.fundTipo || 'tsb';
    e.torres = s.torres.map(t => {
      const F = (s.fund && s.fund[t.id]) || {};
      const nova = Object.assign(torreVazia(t.id, t.nome), {
        linhaId: t.linhaId, tips: clonar(t.tips), sistema: F.sistema || 'ort',
        stub: Object.assign(torreVazia().stub, clonar(t.stub || {})), geom: Object.assign(torreVazia().geom, clonar(t.geom || {})),
      });
      for (const sis of ['ort', 'ret']) {
        const C = (t.cargas && t.cargas[sis]) || { compressao: [], tracao: [] };
        nova.cargas[sis] = { compressao: (C.compressao || []).map(hip), tracao: (C.tracao || []).map(hip) };
      }
      e.fund[t.id] = {};
      for (const tipId of nova.tips) {
        const tip = e.tipificacoes.find(x => x.id === tipId);
        if (!tip) continue;
        e.fund[t.id][tipId] = {};
        for (const so of tip.solos) {
          const g = geometriaV1(F, tipo, tipId, so.nome);
          const item = itemSolo();
          const it = item.tipos[tipo];
          item.adotado = tipo;
          it.modo = g ? 'verificar' : 'dimensionar';
          if (tipo === 'sap') {
            const d = V1_SAP[so.nome] || V1_SAP.III;
            const p = Object.assign({ sigma_adm: d.sigma_adm, solo_cimento: d.solo_cimento, gamma_sc: 1800, gmin: 0.3, gmax: d.gmax,
                                      barra_base_mm: 12.5, barra_fuste_mm: 16, barras_extra_base: d.extra }, g || {});
            item.sap = { sigma_adm: p.sigma_adm, solo_cimento: p.solo_cimento, gamma_sc: p.gamma_sc, gmin: p.gmin, gmax: p.gmax,
                         barra_base_mm: p.barra_base_mm, barra_fuste_mm: p.barra_fuste_mm, barras_extra_base: p.barras_extra_base };
            item.afl = { min: p.gmin, max: p.gmax };
            if (g) it.geometria = { A: p.A, a: p.a, La: p.La, Lb: p.Lb, Lf: p.Lf };
          } else if (g) {
            item.afl = { min: g.afloramento_min_m, max: g.afloramento_max_m };
            item.sap.gmin = item.afl.min; item.sap.gmax = item.afl.max;
            it.geometria = g;
          }
          e.fund[t.id][tipId][so.nome] = item;
        }
      }
      return nova;
    });
    const nHip = e.torres.reduce((n, t) => n + t.cargas.ort.compressao.length + t.cargas.ort.tracao.length
                                         + t.cargas.ret.compressao.length + t.cargas.ret.tracao.length, 0);
    if (nHip) avisos.push(`Projeto da versão 1: classifique o tipo de carga (vento ou construção) das ${nHip} hipóteses antes de calcular.`);
    if (Object.keys(e.alteracoes).length) avisos.push('Valores diferentes do Padrão ARAXA foram mantidos e ficam marcados.');
    return { estado: migrar(e), avisos };
  }

  function abrir(texto) {
    let j;
    try { j = JSON.parse(texto); } catch (err) { throw new Error('Arquivo não é um projeto de fundações (JSON inválido).'); }
    if (j && j.app === 'fundacoes' && [2, 3, 4].includes(j.versao) && j.estado) return { estado: migrar(j.estado), avisos: [] };
    const v1 = j && j.app === 'fundacoes' && j.estado ? j.estado : j;
    if (!v1 || !Array.isArray(v1.torres) || !v1.torres.length) throw new Error('Arquivo não é um projeto de fundações.');
    if ([2, 3, 4].includes(v1.versao)) return { estado: migrar(v1), avisos: [] };
    return deV1(v1);
  }

  function salvarLocal(estado) {
    try { raiz.localStorage.setItem(CHAVE_LOCAL, JSON.stringify(estado)); } catch (e) { /* sem localStorage */ }
  }

  function carregarLocal() {
    try {
      const t = raiz.localStorage.getItem(CHAVE_LOCAL);
      return t ? migrar(JSON.parse(t)) : null;
    } catch (e) { return null; }
  }

  const api = { CHAVE_LOCAL, padrao, padraoAraxa, torreVazia, itemSolo, pesVazios, migrar, migrarV2, serializar, abrir, deV1, salvarLocal, carregarLocal };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.estado = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
