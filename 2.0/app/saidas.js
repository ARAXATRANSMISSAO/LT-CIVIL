// Saídas: monta o `run` (mesmo formato da v1) com as geometrias adotadas e gera memória (PDF/Word), DXF e .xlsx.
(function (raiz) {
  'use strict';

  const F2 = () => raiz.F2 || {};
  const NOME = { tsb: 'Tubulão sem base', tcb: 'Tubulão com base', sap: 'Sapata' };

  /** Verifica (API `verificar`) a geometria adotada ou digitada dos solos que adotaram o `tipo` e devolve o run da memória.
   *  `opcoes.solos` (detalhe da aba Dimensionamento) verifica só aqueles solos, adotados ou não. */
  async function run(estado, torreId, tipId, tipo, motor, opcoes = {}) {
    const filtro = opcoes.solos ? { solos: opcoes.solos } : { apenasAdotados: true };
    const { entrada, erros, avisos } = F2().entrada.montar(estado, torreId, tipId, Object.assign({ modo: 'verificar', tipo }, filtro));
    if (erros.length) throw new Error(erros.join(' '));
    const res = await motor.chamar('verificar', [entrada]);
    const T = estado.torres.find(t => t.id === torreId);
    const tip = estado.tipificacoes.find(t => t.id === tipId);
    const F = (estado.fund[torreId] || {})[tipId] || {};
    const noRun = entrada.solos.map(s => s.nome);
    const escolhas = noRun.filter(solo => F[solo] && F[solo].tipos).map(solo => {
      const it = F[solo].tipos[tipo];
      return { solo, origem: it.modo === 'verificar' ? 'digitada' : (it.escolhaManual ? 'manual' : 'automatico') };
    });
    // autores de cada esforço por solo, como o motor calculou (qual valeu e por quê); sem a resposta, o registro
    let porSolo = {};
    if (!opcoes.semAutores) try {
      const va = await motor.chamar('verificar_autores', [entrada]);
      porSolo = (va && va.solos && typeof va.solos === 'object' && !Array.isArray(va.solos)) ? va.solos : {};
    } catch (e) { porSolo = {}; }
    const autores = [], tombamento = {};
    for (const solo of noRun) {
      const it = F[solo] && F[solo].tipos && F[solo].tipos[tipo];
      const calc = porSolo[solo] || {};
      for (const [esf] of F2().tipos.ESFORCOS) {
        const lista = F2().tipos.autoresDe(tipo, esf);
        if (!lista.length) continue;
        const v = calc[esf];
        const id = (v && v.autor) || (it && it.autores && it.autores[esf]) || lista[0].id;
        const a = lista.find(x => x.id === id) || { nome: id };
        const crit = (v && v.criterio) || (it && it.autores && it.autores[esf] ? 'escolha' : 'conservador');
        autores.push({ solo, esforco: esf, autor: a.nome, criterio: crit,
                       motivo: crit === 'escolha' ? (((it && it.autoresMotivo) || {})[esf] || null) : null });
      }
      const t = calc.tombamento && calc.tombamento.autores;
      if (t && (t.broms_livro || t.winkler_arenoso)) {
        tombamento[solo] = { broms_livro: t.broms_livro || null, winkler_arenoso: t.winkler_arenoso || null, winkler_argiloso: t.winkler_argiloso || null };
      }
    }
    const tiposCarga = entrada.cargas_compressao.concat(entrada.cargas_tracao)
      .map(h => ({ hipotese: h.hipotese, tipo_carga: h.tipo_carga }));
    return {
      ft: tipo, tipo: NOME[tipo], torreNome: T.nome, entrada, res, avisos, tipNome: tip.nome, sistema: entrada.sistema_cargas,
      linhaNome: entrada.linha, extras20: { alteracoes: estado.alteracoes || {}, escolhas, tiposCarga, autores, tombamento },
    };
  }

  /** Tipos com pelo menos um solo adotado, na ordem do registro: [{tipo, solos}] (botões de Memória e Desenho). */
  function tiposAdotados(estado, torreId, tipId) {
    const tip = estado.tipificacoes.find(t => t.id === tipId);
    const F = (estado.fund[torreId] || {})[tipId] || {};
    if (!tip) return [];
    const pronto = (n, t) => F[n] && F[n].adotado === t && F[n].tipos && F2().tipos.temGeometria(F[n].tipos[t], t);
    return F2().tipos.LISTA.map(t => ({ tipo: t.id, solos: tip.solos.map(s => s.nome).filter(n => pronto(n, t.id)) }))
      .filter(x => x.solos.length);
  }

  /** Solos com tipo adotado mas sem geometria (a busca não achou opção, ou o digitado está incompleto): [{solo, tipo}]. */
  function adotadosSemGeometria(estado, torreId, tipId) {
    const tip = estado.tipificacoes.find(t => t.id === tipId);
    const F = (estado.fund[torreId] || {})[tipId] || {};
    if (!tip) return [];
    return tip.solos.map(s => s.nome).filter(n => F[n] && F[n].adotado && !F2().tipos.temGeometria(F[n].tipos && F[n].tipos[F[n].adotado], F[n].adotado))
      .map(n => ({ solo: n, tipo: F[n].adotado }));
  }

  /** Run de um solo só (painel de detalhe da aba Dimensionamento): mesma verificação da memória. */
  function runSolo(estado, torreId, tipId, tipo, solo, motor) {
    return run(estado, torreId, tipId, tipo, motor, { solos: [solo], semAutores: true });   // detalhe da tela: sem a memória dos autores
  }

  function logos() {
    return (raiz.F2_EMBUTIDOS && raiz.F2_EMBUTIDOS.logos) || {};
  }

  function memoriaHtml(r, doc) {
    return raiz.RelatorioTubulao(r, doc || {}, logos(), F2().figuras.doRun(r));
  }

  function memoriaDocx(r, doc) {
    return raiz.RelatorioDocx(r, doc || {}, logos(), F2().figuras.doRun(r));
  }

  function dxf(r, doc, geom, motor) {
    return raiz.DxfFundacao(r, doc || {}, geom, json => motor.dxf(json));
  }

  // .xlsx com números de verdade (formato #,##0.00 aparece como 1.234,56 no Excel em português)
  function xlsx(r) {
    const X = raiz.XLSX;
    const solos = r.res.solos.filter(n => r.res.resultados[n]);
    const R = n => r.res.resultados[n];
    const linhas = r.ft === 'sap'
      ? [['A (m)', 'A_m'], ['a (m)', 'a_m'], ['La (m)', 'La_m'], ['Lb (m)', 'Lb_m'], ['Lf (m)', 'Lf_m'], ['Profundidade (m)', 'L_m'],
         ['FS compressão', 'FS_compressao_min'], ['FS empírico', 'FS_empirico_min'], ['FS deslizamento', 'FS_deslizamento_min'],
         ['FS arrancamento', 'FS_arrancamento_min'], ['FS tombamento', 'FS_tombamento_min'], ['FS punção', 'FS_puncao_min'],
         ['N1 (barras)', 'N1_n'], ['N1 Ø (mm)', 'N1_phi_mm'], ['N2 Ø (mm)', 'N2_phi_mm'], ['N2 espaçamento (cm)', 'N2_esp_cm'],
         ['Concreto (m³)', 'vent_m3'], ['Situação', 'situacao']]
      : [['D (m)', 'D_m'], ['L enterrado (m)', 'L_enterrado_m']].concat(r.ft === 'tcb' ? [['Db (m)', 'Db_m']] : []).concat([
         ['σ solicitante (kgf/cm²)', 'sigma_solicitante_kgf_cm2'], ['σ admissível (kgf/cm²)', 'sigma_admissivel_kgf_cm2'],
         ['FS tombamento', 'fs_tombamento'], ['FS arrancamento', 'fs_arrancamento'],
         ['N1 (barras)', 'quantidade_barras'], ['N1 Ø (mm)', 'bitola_longitudinal_mm'], ['N2 Ø (mm)', 'bitola_estribo_adotada_mm'],
         ['N2 espaçamento (cm)', 'espacamento_estribo_adotado_cm'], ['Transpasse N1 (cm)', 'transpasse_cm'],
         ['Compressão', 'compressao'], ['Tombamento', 'tombamento'], ['Arrancamento', 'arrancamento']]);
    const resumo = [[NOME[r.ft] + ' — ' + r.torreNome, ...solos.map(n => 'Solo ' + n)]]
      .concat(linhas.map(([rot, k]) => [rot, ...solos.map(n => (R(n)[k] === undefined ? null : R(n)[k]))]));
    const quant = [['Solo', 'G (cm)', 'H (m)', 'Concreto (m³)', 'Escavação (m³)', 'Aço total (kgf)']];
    for (const n of solos) {
      const q = (r.res.quantitativos || {})[n];
      for (const l of (q && q.linhas) || []) quant.push([n, l.G_cm, l.H_m, l.concreto_m3, l.escavacao_m3, l.peso_total_kgf]);
    }
    const wb = X.utils.book_new();
    for (const [nome, aoa] of [['Resumo', resumo], ['Quantitativos', quant]]) {
      const ws = X.utils.aoa_to_sheet(aoa);
      for (const [ref, cel] of Object.entries(ws)) if (ref[0] !== '!' && cel.t === 'n') cel.z = Number.isInteger(cel.v) ? '#,##0' : '#,##0.00';
      X.utils.book_append_sheet(wb, ws, nome);
    }
    return X.write(wb, { type: 'array', bookType: 'xlsx' });
  }

  const api = { NOME, run, runSolo, tiposAdotados, adotadosSemGeometria, memoriaHtml, memoriaDocx, dxf, xlsx };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.saidas = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
