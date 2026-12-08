const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.F2_EMBUTIDOS = require('./pyodide_util.js').embutidos();
require('../app/formato.js');
const T = require('../app/tipos.js');

const verTsb = { atende: true, profundidade_m: 4.5, volume_concreto_m3: 3.93,
  verificacoes: { compressao: { fs: 1.8, hipotese: 'E4 2', atende: true }, tombamento: { fs: 1.35, hipotese: 'E4 2', atende: true },
                  arrancamento: { fs: 0.95, hipotese: 'E6 2R', atende: false }, n1: { fs: 1.1, hipotese: 'E4 2', atende: true },
                  n2: { fs: 2.4, hipotese: null, atende: true }, vsw: { fs: 1.3, hipotese: null, atende: true } },
  quantitativos: { n1: 'N1 — 12 Ø 16 mm', n2: 'N2 — Ø 6,3 mm c/15 cm — comp. 250 cm',
                   linhas: [{ peso_total_kgf: 150, escavacao_m3: 3.53 }, { peso_total_kgf: 182, escavacao_m3: 3.53 }] }, linha_resumo: null };

test('ordem dos tipos e dos esforços', () => {
  assert.deepEqual(T.LISTA.map(t => t.id), ['tsb', 'tcb', 'sap']);
  assert.deepEqual(T.ESFORCOS.map(e => e[0]), ['compressao', 'tombamento', 'arrancamento', 'deslizamento', 'puncao', 'rigidez', 'n1', 'n2', 'vsw', 'base']);
  assert.equal(T.FS_MINIMO, 1);
  assert.equal(T.porId('tcb').motor, 'tubulao_com_base');
  assert.deepEqual(T.porId('sap').camposDigitados.map(c => c[0]), ['A', 'a', 'La', 'Lb', 'Lf']);
});

test('célula de esforço: FS em pt-BR, falha e traço', () => {
  assert.deepEqual(T.celulaEsforco(verTsb, 'tombamento', 'tsb'), { texto: '1,35', hipotese: 'E4 2', falha: false });
  assert.deepEqual(T.celulaEsforco(verTsb, 'arrancamento', 'tsb'), { texto: '0,95', hipotese: 'E6 2R', falha: true });
  assert.deepEqual(T.celulaEsforco(verTsb, 'deslizamento', 'tsb'), { texto: '—', hipotese: null, falha: false });
  const rig = { verificacoes: { rigidez: { fs: null, hipotese: null, atende: false } } };
  assert.deepEqual(T.celulaEsforco(rig, 'rigidez', 'sap'), { texto: 'não atende', hipotese: null, falha: true });
  assert.deepEqual(T.celulaEsforco(null, 'compressao', 'sap'), { texto: '—', hipotese: null, falha: false });
});

test('resumo do tubulão: valores-chave e armadura sem prefixo', () => {
  assert.deepEqual(T.resumo(verTsb, 'tsb'), { profundidade: 4.5, concreto: 3.93, aco: 182, escavacao: 3.53,
                                             n1: '12 Ø 16 mm', n2: 'Ø 6,3 mm c/15 cm — comp. 250 cm', base: null });
});

test('resumo da sapata usa a linha resumida', () => {
  const v = { profundidade_m: 3, volume_concreto_m3: 4.1, verificacoes: {},
              quantitativos: { linhas: [{ peso_total_kgf: 210 }] },
              linha_resumo: { N1_txt: '8 Ø 16', N2_txt: 'Ø 6,3 c/15', base_txt: '14 Ø 12,5 c/20.0', escavacao_m3: 12.6 } };
  assert.deepEqual(T.resumo(v, 'sap'), { profundidade: 3, concreto: 4.1, aco: 210, escavacao: 12.6, n1: '8 Ø 16', n2: 'Ø 6,3 c/15', base: '14 Ø 12,5 c/20.0' });
});

test('resumo sem quantitativos (só geotecnia) não quebra', () => {
  assert.deepEqual(T.resumo({ profundidade_m: 4, volume_concreto_m3: 2, verificacoes: {} }, 'tsb'),
    { profundidade: 4, concreto: 2, aco: null, escavacao: null, n1: null, n2: null, base: null });
});

test('linhaResumoDe só existe na sapata', () => {
  assert.deepEqual(T.linhaResumoDe({ N1_txt: 'a', N2_txt: 'b', base_txt: 'c', escavacao_m3: 5, outro: 1 }, 'sap'),
    { N1_txt: 'a', N2_txt: 'b', base_txt: 'c', escavacao_m3: 5 });
  assert.equal(T.linhaResumoDe({ x: 1 }, 'tsb'), null);
  assert.equal(T.linhaResumoDe(null, 'sap'), null);
});

test('textoGeometria (movida da tela)', () => {
  assert.equal(T.textoGeometria({ diametro_m: 1, comprimento_enterrado_m: 4.5 }, 'tsb'), 'D 1,00 · L 4,50');
  assert.equal(T.textoGeometria(null, 'sap'), '—');
});

const doisAutores = { atende: true, verificacoes: { compressao: { fs: 1.1, hipotese: 'H2', atende: true, autor: 'aoki', criterio: 'conservador',
  autores: { terzaghi: { fs: 1.4, hipotese: 'H1', atende: true }, aoki: { fs: 1.1, hipotese: 'H2', atende: true } } } } };

test('autores do registro por tipo e esforço', () => {
  assert.deepEqual(T.autoresDe('tsb', 'tombamento').map(a => a.nome), ['Broms (planilha ARAXA)', 'Broms (Velloso e Lopes)', 'Winkler, solo arenoso (Velloso e Lopes)', 'Winkler, solo argiloso (Velloso e Lopes)']);
  assert.equal(T.autoresDe('sap', 'deslizamento')[0].nome, 'Sapata (método da planilha)');
  assert.equal(T.autoresDe('tsb', 'n1').length, 0);
});

test('linhasAutores marca só o autor que vale', () => {
  const l = T.linhasAutores(doisAutores, 'compressao', 'tsb');
  assert.equal(l.length, 2);
  assert.deepEqual(l.filter(x => x.vale).map(x => x.id), ['aoki']);
  assert.equal(l.find(x => x.id === 'terzaghi').nome, 'Terzaghi');
  assert.equal(T.linhasAutores(verTsb, 'compressao', 'tsb').length, 0);
});
