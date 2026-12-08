// Registro dos tipos de fundação da 2.0. Um tipo novo (bloco ancorado, viga L…) entra aqui e no motor Python (api.MOTORES).
(function (raiz) {
  'use strict';

  const formato = (raiz.F2 && raiz.F2.formato) || (typeof require === 'function' ? require('./formato.js') : null);
  const fmt = (v, d) => formato.fmt(v, d);

  const M2 = (k, r) => [k, r, 2];
  const LISTA = [
    { id: 'tsb', nome: 'Tubulão sem base', motor: 'tubulao_sem_base',
      esforcos: ['compressao', 'tombamento', 'arrancamento', 'n1', 'n2', 'vsw'],
      camposDigitados: [M2('diametro_m', 'D (m)'), M2('comprimento_enterrado_m', 'L (m)')] },
    { id: 'tcb', nome: 'Tubulão com base', motor: 'tubulao_com_base',
      esforcos: ['compressao', 'tombamento', 'arrancamento', 'n1', 'n2', 'vsw'],
      camposDigitados: [M2('diametro_m', 'D (m)'), M2('comprimento_enterrado_m', 'L (m)'), M2('diametro_base_m', 'Db (m)'),
                        M2('altura_rodape_m', 'Rodapé (m)'), ['angulo_base_graus', 'Ângulo (°)', 0]] },
    { id: 'sap', nome: 'Sapata', motor: 'sapata',
      esforcos: ['compressao', 'tombamento', 'arrancamento', 'deslizamento', 'puncao', 'rigidez', 'n1', 'n2', 'base'],
      camposDigitados: ['A', 'a', 'La', 'Lb', 'Lf'].map(k => M2(k, k + ' (m)')) },
  ];

  const ESFORCOS = [['compressao', 'Compressão'], ['tombamento', 'Tombamento'], ['arrancamento', 'Arrancamento'],
    ['deslizamento', 'Deslizamento'], ['puncao', 'Punção'], ['rigidez', 'Rigidez'], ['n1', 'Armadura N1 (fuste)'],
    ['n2', 'Estribo N2 (cisalhamento)'], ['vsw', 'Vsw > Vd'], ['base', 'Armadura da base']];

  // As cargas entram no motor já majoradas por γf (geotécnico/estrutural): o FS exigido é 1,00 em todos os esforços.
  const FS_MINIMO = 1;

  const porId = id => LISTA.find(t => t.id === id);

  function textoGeometria(g, tipo) {
    if (!g) return '—';
    if (tipo === 'sap') return `A ${fmt(g.A, 2)} · a ${fmt(g.a, 2)} · La ${fmt(g.La, 2)} · prof. ${fmt(g.La + g.Lb + g.Lf, 2)}`;
    if (tipo === 'tcb') return `D ${fmt(g.diametro_m, 2)} · Db ${fmt(g.diametro_base_m, 2)} · L ${fmt(g.comprimento_enterrado_m, 2)}`;
    return `D ${fmt(g.diametro_m, 2)} · L ${fmt(g.comprimento_enterrado_m, 2)}`;
  }

  function celulaEsforco(verificacao, chave, tipo) {
    const t = porId(tipo);
    const v = verificacao && verificacao.verificacoes && verificacao.verificacoes[chave];
    if (!t || !t.esforcos.includes(chave) || !v) return { texto: '—', hipotese: null, falha: false };
    const texto = v.fs === null || v.fs === undefined ? (v.atende ? 'atende' : 'não atende') : fmt(v.fs, 2);
    return { texto, hipotese: v.hipotese || null, falha: !v.atende };
  }

  const maximo = (linhas, k) => {
    const xs = (linhas || []).map(l => l[k]).filter(x => typeof x === 'number');
    return xs.length ? Math.max(...xs) : null;
  };
  const semPrefixo = t => (t ? String(t).replace(/^N\d\s+—\s+/, '') : null);

  function resumo(verificacao, tipo) {
    const v = verificacao || {};
    const q = v.quantitativos || {};
    const lr = v.linha_resumo || {};
    const sap = tipo === 'sap';
    const n = x => (x === undefined ? null : x);
    return {
      profundidade: n(v.profundidade_m), concreto: n(v.volume_concreto_m3), aco: maximo(q.linhas, 'peso_total_kgf'),
      escavacao: sap ? n(lr.escavacao_m3) : maximo(q.linhas, 'escavacao_m3'),
      n1: sap ? n(lr.N1_txt) : semPrefixo(q.n1), n2: sap ? n(lr.N2_txt) : semPrefixo(q.n2), base: sap ? n(lr.base_txt) : null,
    };
  }

  function linhaResumoDe(linha, tipo) {
    if (tipo !== 'sap' || !linha) return null;
    return { N1_txt: linha.N1_txt, N2_txt: linha.N2_txt, base_txt: linha.base_txt, escavacao_m3: linha.escavacao_m3 };
  }

  /** Geometria digitada completa (todos os campos do tipo com número)? */
  function digitadaCompleta(itemTipo, tipo) {
    const g = (itemTipo && itemTipo.geometria) || {};
    return porId(tipo).camposDigitados.every(([k]) => typeof g[k] === 'number' && Number.isFinite(g[k]));
  }

  /** O tipo tem geometria para verificar: a digitada completa (Digitado) ou a adotada da busca (Programado). */
  function temGeometria(itemTipo, tipo) {
    if (!itemTipo) return false;
    return itemTipo.modo === 'verificar' ? digitadaCompleta(itemTipo, tipo) : !!itemTipo.adotada;
  }

  /** Registro de autores (motor/fundacoes/autores.json, embutido): {tipo_motor: {esforço: [{id, nome, situacao}]}}. */
  let registro = null;
  function registroAutores() {
    if (registro) return registro;
    const emb = raiz.F2_EMBUTIDOS || (typeof window !== 'undefined' && window.F2_EMBUTIDOS);
    registro = emb && emb.py && emb.py['fundacoes/autores.json'] ? JSON.parse(emb.py['fundacoes/autores.json']) : {};
    return registro;
  }

  /** Autores de um esforço de um tipo, na ordem do registro ([] quando o esforço não tem autores). */
  function autoresDe(tipo, esforco) {
    const t = porId(tipo);
    return ((t && registroAutores()[t.motor]) || {})[esforco] || [];
  }

  /** Uma linha por autor calculado: [{id, nome, situacao, fs, hipotese, atende, vale, criterio}] (registro primeiro, depois extras). */
  function linhasAutores(verificacao, esforco, tipo) {
    const v = verificacao && verificacao.verificacoes && verificacao.verificacoes[esforco];
    if (!v || !v.autores) return [];
    const reg = autoresDe(tipo, esforco);
    const ids = reg.map(a => a.id).filter(id => id in v.autores).concat(Object.keys(v.autores).filter(id => !reg.some(a => a.id === id)));
    return ids.map(id => {
      const a = reg.find(x => x.id === id) || { nome: id, situacao: 'validado' };
      const r = v.autores[id];
      return { id, nome: a.nome, situacao: a.situacao, fs: r.fs, hipotese: r.hipotese || null, atende: !!r.atende,
               vale: id === v.autor, criterio: id === v.autor ? v.criterio : null, informativo: !!(a.informativo || r.informativo), dados: r };
    });
  }

  // tipo de solo para as molas do Winkler (Velloso e Lopes, Tabs. 15.1, 15.2 e 6.1): [id, nome, tipo, acima do NA, abaixo do NA] em MN/m³
  const CLASSES_SOLO = [
    ['areia_fofa', 'Areia fofa', 'nh', 2.3, 1.5], ['areia_media', 'Areia medianamente compacta', 'nh', 7.1, 4.4],
    ['areia_compacta', 'Areia compacta', 'nh', 17.8, 11.1], ['argila_mole', 'Argila mole', 'nh', 0.055, 0.055],
    ['argila_rija', 'Argila rija', 'kh', 23.54, 23.54], ['argila_muito_rija', 'Argila muito rija', 'kh', 47.07, 47.07],
    ['argila_dura', 'Argila dura', 'kh', 94.14, 94.14]];
  /** Classe usada no cálculo: a informada ou, sem ela, argila rija com coesão e areia média sem. */
  const classeDoSolo = s => (CLASSES_SOLO.find(c => c[0] === s.classe_solo) || CLASSES_SOLO.find(c => c[0] === ((s.coesao_kgf_m2 || 0) > 0 ? 'argila_rija' : 'areia_media')));

  const api = { CLASSES_SOLO, classeDoSolo, LISTA, ESFORCOS, FS_MINIMO, porId, textoGeometria, celulaEsforco, resumo, linhaResumoDe, digitadaCompleta, temGeometria,
                registroAutores, autoresDe, linhasAutores };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.tipos = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
