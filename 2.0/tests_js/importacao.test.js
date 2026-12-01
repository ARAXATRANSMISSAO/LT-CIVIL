const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.XLSX = require('../vendor/xlsx.full.min.js');
const { lerArquivo, interpretar, aplicar, modeloXlsx, classificar } = require('../app/importacao.js');

const CSV = '﻿Unidade;tf\nFornecedor;ACME\nSistema;Ortogonais\n\n' +
  'Hipótese;Torre;V;T;L;Tipo;Descrição\n' +
  'E4 2;M5SL;44,172;2,675;0,71;Compressão;Vento máximo 90°\n' +
  '\n' +
  'A4 12.2;M5SL;18,594;1,681;2,704;Compressão;Montagem\n' +
  'E6 2R;M5SL;31,429;1,126;0,389;Tração;Vento transversal\n';

test('csv com BOM, colunas fora de ordem e linha vazia', () => {
  const c = interpretar(lerArquivo('c.csv', CSV), { codigosFornecedor: {} });
  assert.equal(c.unidade, 'tf'); assert.equal(c.fornecedor, 'ACME'); assert.equal(c.sistema, 'ort');
  const h = c.torres.M5SL.compressao;
  assert.equal(h.length, 2);
  assert.equal(h[0].vertical_kgf, 44172); assert.equal(h[0].transversal_kgf, 2675); assert.equal(h[0].longitudinal_kgf, 710);
  assert.equal(h[0].tipo_carga, 'vento'); assert.equal(h[0].origem, 'descrição');
  assert.equal(h[1].tipo_carga, 'construcao');
  assert.equal(c.torres.M5SL.tracao[0].vertical_kgf, 31429);
  assert.deepEqual(c.problemas, []); assert.deepEqual(c.naoClassificadas, []);
});

test('converte tf e kN para kgf', () => {
  const linhas = u => lerArquivo('c.csv', `Unidade;${u}\nTorre;Hipótese;Tipo;Carga;V;T;L\nT1;H1;Compressão;Vento;1;10;0\n`);
  assert.equal(interpretar(linhas('tf'), {}).torres.T1.compressao[0].vertical_kgf, 1000);
  const kn = interpretar(linhas('kN'), {}).torres.T1.compressao[0];
  assert.ok(Math.abs(kn.vertical_kgf - 101.971621) < 1e-6 && Math.abs(kn.transversal_kgf - 1019.71621) < 1e-5);
  assert.equal(interpretar(linhas('kgf'), {}).torres.T1.compressao[0].vertical_kgf, 1);
});

test('código já conhecido do fornecedor classifica sem descrição', () => {
  const l = lerArquivo('c.csv', 'Fornecedor;ACME\nTorre;Hipótese;Tipo;V;T;L\nM5SL;A4 12.2;Compressão;100;1;1\n');
  const c = interpretar(l, { codigosFornecedor: { ACME: { 'A4 12.2': 'construcao' } } });
  assert.equal(c.torres.M5SL.compressao[0].tipo_carga, 'construcao');
  assert.equal(c.torres.M5SL.compressao[0].origem, 'código do fornecedor');
});

test('coluna Carga prevalece sobre a descrição', () => {
  const l = lerArquivo('c.csv', 'Torre;Hipótese;Tipo;Carga;Descrição;V;T;L\nT1;X;Compressão;Construção;vento forte;100;1;1\n');
  assert.equal(interpretar(l, {}).torres.T1.compressao[0].tipo_carga, 'construcao');
});

test('hipótese sem classificação vai para naoClassificadas e não assume vento', () => {
  const l = lerArquivo('c.csv', 'Torre;Hipótese;Tipo;V;T;L\nT1;Z9;Compressão;100;1;1\n');
  const c = interpretar(l, {});
  assert.equal(c.torres.T1.compressao[0].tipo_carga, null);
  assert.deepEqual(c.naoClassificadas, [{ torre: 'T1', hipotese: 'Z9' }]);
});

test('linha incompleta vira problema e não entra', () => {
  const l = lerArquivo('c.csv', 'Torre;Hipótese;Tipo;Carga;V;T;L\nT1;H1;Compressão;Vento;;1;1\nT1;H2;Lateral;Vento;5;1;1\nT1;H3;Tração;Vento;abc;1;1\n');
  const c = interpretar(l, {});
  assert.equal((c.torres.T1 || { compressao: [] }).compressao.length, 0);
  assert.equal(c.problemas.length, 3);
  assert.match(c.problemas[0].msg, /V/);
});

test('aplicar grava hipóteses e o mapa código → tipo do fornecedor', () => {
  const estado = { torres: [{ id: 't1', nome: 'M5SL', fornecedor: '', sistema: 'ort', cargas: { ort: { compressao: [], tracao: [] }, ret: { compressao: [], tracao: [] } } }], codigosFornecedor: {} };
  const c = interpretar(lerArquivo('c.csv', CSV), {});
  const e = aplicar(estado, c);
  assert.equal(e.torres[0].cargas.ort.compressao.length, 2);
  assert.equal(e.torres[0].fornecedor, 'ACME');
  assert.deepEqual(e.codigosFornecedor.ACME, { 'E4 2': 'vento', 'A4 12.2': 'construcao', 'E6 2R': 'vento' });
});

test('classificar por palavras', () => {
  assert.equal(classificar('Vento a 45°'), 'vento');
  assert.equal(classificar('CONSTRUÇÃO E MONTAGEM'), 'construcao');
  assert.equal(classificar('manutenção'), 'construcao');
  assert.equal(classificar('ruptura de cabo'), null);
});

test('xlsx do próprio modelo é lido de volta', () => {
  const c = interpretar(lerArquivo('modelo.xlsx', modeloXlsx()), {});
  assert.deepEqual(c.problemas, []); assert.deepEqual(Object.keys(c.torres), []);
  assert.equal(c.unidade, 'kgf');
});

test('xlsx com números nativos e texto é lido', () => {
  const X = globalThis.XLSX;
  const ws = X.utils.aoa_to_sheet([['Unidade', 'kgf'], ['Torre', 'Hipótese', 'Tipo', 'Carga', 'V', 'T', 'L'], ['T1', 'H1', 'Compressão', 'Vento', 20500, '1.800', '2740,5']]);
  const wb = X.utils.book_new(); X.utils.book_append_sheet(wb, ws, 'Cargas');
  const buf = X.write(wb, { type: 'array', bookType: 'xlsx' });
  const h = interpretar(lerArquivo('c.xlsx', buf), {}).torres.T1.compressao[0];
  assert.deepEqual([h.vertical_kgf, h.transversal_kgf, h.longitudinal_kgf], [20500, 1800, 2740.5]);
});

test('arquivo com dados mas sem cabeçalho vira problema', () => {
  const c = interpretar(lerArquivo('c.csv', 'Unidade;kgf\nT1;H1;Compressão;100;1;1\n'), {});
  assert.equal(c.problemas.length, 1);
  assert.match(c.problemas[0].msg, /Cabeçalho/);
});

test('unidade numa célula só ("Unidade: kN") e título "Cargas em tf"', () => {
  const a = interpretar(lerArquivo('c.csv', 'Unidade: kN\nTorre;Hipótese;Tipo;Carga;V;T;L\nT1;H;Compressão;Vento;10;0;0\n'), {});
  assert.equal(a.unidade, 'kN'); assert.equal(a.unidadeLida, true);
  const b = interpretar(lerArquivo('c.csv', 'Cargas da torre em tf\nTorre;Hipótese;Tipo;Carga;V;T;L\nT1;H;Compressão;Vento;10;0;0\n'), {});
  assert.equal(b.unidade, 'tf'); assert.equal(b.torres.T1.compressao[0].vertical_kgf, 10000);
});

test('sem unidade no arquivo: unidadeLida falso; unidade forçada reconverte', () => {
  const l = lerArquivo('c.csv', 'Torre;Hipótese;Tipo;Carga;V;T;L\nT1;H;Compressão;Vento;10;0;0\n');
  assert.equal(interpretar(l, {}).unidadeLida, false);
  const c = interpretar(l, { unidade: 'tf' });
  assert.equal(c.unidadeLida, true); assert.equal(c.torres.T1.compressao[0].vertical_kgf, 10000);
});

test('unidade desconhecida é problema de unidade', () => {
  const c = interpretar(lerArquivo('c.csv', 'Unidade;tonf\nTorre;Hipótese;Tipo;Carga;V;T;L\nT1;H;Compressão;Vento;10;0;0\n'), {});
  assert.equal(c.unidadeLida, false);
  assert.ok(c.problemas.some(p => /Unidade/.test(p.msg)));
});

test('CSV do Excel em português (Windows-1252) é lido', () => {
  const txt = 'Unidade;kgf\nTorre;Hipótese;Descrição;Tipo;V;T;L\nT1;A4;Construção;Compressão;100;1;1\n';
  const bytes = Uint8Array.from([...txt].map(ch => ch.charCodeAt(0)));   // latin-1 ≈ windows-1252 para estes caracteres
  const c = interpretar(lerArquivo('c.csv', bytes.buffer), {});
  assert.deepEqual(c.problemas, []);
  assert.equal(c.torres.T1.compressao[0].tipo_carga, 'construcao');
});

test('sistema Oblíquas é lido e gravado à parte', () => {
  const c = interpretar(lerArquivo('c.csv', 'Unidade;kgf\nSistema;Oblíquas\nTorre;Hipótese;Tipo;Carga;V;T;L\nM5SL;O1;Compressão;Vento;100;1;1\n'), {});
  assert.equal(c.sistema, 'obl');
  const estado = { torres: [{ id: 't1', nome: 'M5SL', fornecedor: '', sistema: 'ort', cargas: { ort: { compressao: [], tracao: [] }, ret: { compressao: [], tracao: [] } } }], codigosFornecedor: {} };
  const e = aplicar(estado, c);
  assert.equal(e.torres[0].sistema, 'obl');
  assert.equal(e.torres[0].cargas.obl.compressao[0].hipotese, 'O1');
});
