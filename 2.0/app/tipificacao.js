// Tipificação: torres da linha, pé a pé (conjunto de solos, solo típico e afloramento), com os dados do eletromecânico
// digitados ou colados do Excel. Funções puras, sem DOM.
(function (raiz) {
  'use strict';

  const F2 = () => raiz.F2 || {};
  const T = () => F2().tipos || (typeof require === 'function' ? require('./tipos.js') : null);
  const fmt = (v, d) => F2().formato.fmt(v, d);
  const PES = ['A', 'B', 'C', 'D'];
  const COLUNAS = 3 + PES.length * 3;   // Torre, Estrutura, Altura + (Conjunto, Solo, Afloramento) por pé

  const igual = (a, b) => String(a || '').trim().toLowerCase() === String(b || '').trim().toLowerCase();
  function numero(txt) {
    const t = String(txt === undefined || txt === null ? '' : txt).trim().replace(/\s/g, '');
    if (!t) return null;
    const n = Number(t.includes(',') ? t.replace(/\./g, '').replace(',', '.') : t);
    return Number.isFinite(n) ? n : null;
  }
  let contador = 0;
  const novoId = () => 'tl' + Date.now().toString(36) + (++contador);

  /** Linhas copiadas do Excel (TAB) → torres da linha. Linhas com problema entram com o campo problemático nulo. */
  function colar(texto, estado) {
    const linhas = [], problemas = [];
    const brutas = String(texto || '').split(/\r?\n/).filter(l => l.trim());
    brutas.forEach((bruta, i) => {
      const c = bruta.split('\t').map(x => x.trim());
      if (i === 0 && igual(c[0], 'Torre')) return;          // cabeçalho
      const n = linhas.length + 1;
      const msgs = [];
      if (c.length < COLUNAS) msgs.push(`faltam colunas (esperadas ${COLUNAS}, encontradas ${c.length})`);
      const estr = estado.torres.find(t => igual(t.nome, c[1]));
      if (!estr) msgs.push(`estrutura "${c[1] || ''}" não encontrada`);
      const altura = numero(c[2]);
      if (c[2] && altura === null) msgs.push(`altura "${c[2]}" não é número`);
      const pes = {};
      PES.forEach((p, k) => {
        const [cj, so, af] = c.slice(3 + k * 3, 6 + k * 3);
        const tip = cj ? estado.tipificacoes.find(t => igual(t.nome, cj)) : null;
        if (cj && !tip) msgs.push(`pé ${p}: conjunto "${cj}" não encontrado`);
        const solo = tip && so ? (tip.solos.find(s => igual(s.nome, so)) || {}).nome || null : null;
        if (tip && so && !solo) msgs.push(`pé ${p}: solo "${so}" não encontrado`);
        const afl = numero(af);
        if (af && afl === null) msgs.push(`pé ${p}: afloramento "${af}" não é número`);
        pes[p] = { tipId: tip ? tip.id : null, solo, afl_m: afl };
      });
      linhas.push({ id: novoId(), nome: c[0] || '', estruturaId: estr ? estr.id : null, altura_m: altura, pes });
      for (const msg of msgs) problemas.push({ linha: n, msg });
    });
    return { linhas, problemas };
  }

  const linhaDe = (estado, linhaId) => (estado.linhas || []).find(l => l.id === linhaId);
  const itemDe = (estado, estrId, pe) => (((estado.fund[estrId] || {})[pe.tipId]) || {})[pe.solo];

  /** Avisos da tabela (não bloqueiam): [{torre, pe, msg}]. */
  function avisos(estado, linhaId) {
    const l = linhaDe(estado, linhaId);
    const out = [];
    for (const t of (l && l.torresLinha) || []) {
      const estr = estado.torres.find(x => x.id === t.estruturaId);
      if (!estr) { out.push({ torre: t.nome, pe: null, msg: 'sem estrutura' }); continue; }
      if (estr.tipoEstrutura === 'estaiada') { out.push({ torre: t.nome, pe: null, msg: 'estrutura estaiada: a implementar' }); continue; }
      for (const p of PES) {
        const pe = (t.pes || {})[p];
        if (!pe || !pe.tipId) continue;
        const av = msg => out.push({ torre: t.nome, pe: p, msg });
        const tip = estado.tipificacoes.find(x => x.id === pe.tipId);
        if (!tip || !(estr.tips || []).includes(pe.tipId)) { av('conjunto não ligado à estrutura'); continue; }
        if (!tip.solos.some(s => s.nome === pe.solo)) { av('solo inexistente no conjunto'); continue; }
        const it = itemDe(estado, estr.id, pe);
        if (!it || !it.adotado) av('sem tipo adotado');
        const afl = it && it.afl;
        if (afl && typeof pe.afl_m === 'number' && (pe.afl_m < afl.min || pe.afl_m > afl.max)) {
          av(`afloramento fora de G mín/G máx (${fmt(afl.min, 2)} a ${fmt(afl.max, 2)} m)`);
        }
      }
    }
    return out;
  }

  /** Resultado gravado no projeto: a adotada da busca (Programado). Digitado não fica gravado → null. */
  function resultadoSalvo(estado) {
    return (estrId, tipId, solo, tipo) => {
      const it = (((estado.fund[estrId] || {})[tipId]) || {})[solo];
      const t = it && it.tipos && it.tipos[tipo];
      if (!t || t.modo === 'verificar' || !t.adotada) return null;
      return t.adotada.verificacao || null;
    };
  }

  /** Soma concreto, aço e escavação de todos os pés da linha: {concreto, aco, escavacao, pes, pendentes}. */
  function totalLinha(estado, linhaId, resultadoDe) {
    const l = linhaDe(estado, linhaId);
    const tot = { concreto: 0, aco: 0, escavacao: 0, pes: 0, pendentes: [] };
    for (const t of (l && l.torresLinha) || []) {
      for (const p of PES) {
        const pe = (t.pes || {})[p];
        if (!pe || !pe.tipId || !pe.solo) { tot.pendentes.push({ torre: t.nome, pe: p, motivo: 'pé sem solo' }); continue; }
        // só soma o que os avisos aceitam: estrutura autoportante, conjunto ligado e solo que ainda existe
        const estr = estado.torres.find(x => x.id === t.estruturaId);
        const tip = estado.tipificacoes.find(x => x.id === pe.tipId);
        if (!estr || estr.tipoEstrutura === 'estaiada') { tot.pendentes.push({ torre: t.nome, pe: p, motivo: estr ? 'estrutura estaiada' : 'sem estrutura' }); continue; }
        if (!tip || !(estr.tips || []).includes(tip.id)) { tot.pendentes.push({ torre: t.nome, pe: p, motivo: 'conjunto não ligado à estrutura' }); continue; }
        if (!tip.solos.some(s => s.nome === pe.solo)) { tot.pendentes.push({ torre: t.nome, pe: p, motivo: 'solo inexistente no conjunto' }); continue; }
        const it = itemDe(estado, t.estruturaId, pe);
        if (!it || !it.adotado) { tot.pendentes.push({ torre: t.nome, pe: p, motivo: 'sem tipo adotado' }); continue; }
        const v = resultadoDe(t.estruturaId, pe.tipId, pe.solo, it.adotado);
        if (!v) { tot.pendentes.push({ torre: t.nome, pe: p, motivo: 'sem resultado: calcule na aba Dimensionamento' }); continue; }
        const r = T().resumo(v, it.adotado);
        tot.concreto += r.concreto || 0; tot.aco += r.aco || 0; tot.escavacao += r.escavacao || 0; tot.pes += 1;
      }
    }
    return tot;
  }

  const api = { PES, COLUNAS, colar, avisos, totalLinha, resultadoSalvo };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.tipificacao = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
