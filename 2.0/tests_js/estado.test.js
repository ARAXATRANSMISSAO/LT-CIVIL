const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { embutidos } = require('./pyodide_util.js');

globalThis.F2_EMBUTIDOS = embutidos();
const { padrao, serializar, abrir } = require('../app/estado.js');

const lerFixture = n => fs.readFileSync(path.join(__dirname, 'fixtures', n), 'utf8');

test('projeto v1 abre em modo verificar com a geometria digitada', () => {
  const { estado } = abrir(lerFixture('projeto_v1.json'));
  const s = estado.fund.t1.tp1.I;
  assert.equal(s.tipo, 'tsb');
  assert.equal(s.modo, 'verificar');
  assert.equal(s.geometria.diametro_m, 0.7);
  assert.equal(s.geometria.comprimento_enterrado_m, 7.3);
  assert.deepEqual(s.afl, { min: 0.3, max: 1.5 });
});

test('torre sem geometria na v1 entra em modo dimensionar', () => {
  const { estado } = abrir(lerFixture('projeto_v1.json'));
  const s = estado.fund.t2.tp1.I;
  assert.equal(s.modo, 'dimensionar');
  assert.equal(s.geometria, null);
});

test('hipóteses da v1 chegam sem tipo de carga', () => {
  const { estado, avisos } = abrir(lerFixture('projeto_v1.json'));
  const hs = estado.torres[0].cargas.ort.compressao;
  assert.ok(hs.length === 2 && hs.every(h => h.tipo_carga === null && h.descricao === ''));
  assert.ok(avisos.some(a => /tipo de carga/i.test(a)));
});

test('material diferente do padrão vira alteração', () => {
  const { estado } = abrir(lerFixture('projeto_v1.json'));
  assert.deepEqual(estado.alteracoes['materiais.fck_mpa'], { padrao: 25, valor: 30 });
  assert.equal(estado.padrao.materiais.fck_mpa, 30);
  assert.equal(Object.keys(estado.alteracoes).length, 1);
});

test('estado v1 sem envelope e migrações antigas da v1', () => {
  const v1 = JSON.parse(lerFixture('projeto_v1.json')).estado;
  const antigo = Object.assign({}, v1, { solos: v1.tipificacoes[0].solos });
  delete antigo.tipificacoes;
  antigo.torres = v1.torres.map(t => { const x = Object.assign({}, t, { compressao: t.cargas.ort.compressao, tracao: t.cargas.ort.tracao }); delete x.cargas; delete x.tips; return x; });
  const { estado } = abrir(JSON.stringify(antigo));
  assert.equal(estado.tipificacoes[0].id, 'tp1');
  assert.equal(estado.torres[0].cargas.ort.compressao.length, 2);
  assert.deepEqual(estado.torres[0].tips, ['tp1']);
});

test('ida e volta v2', () => {
  const e = padrao();
  assert.deepEqual(abrir(serializar(e)).estado, e);
  assert.equal(JSON.parse(serializar(e)).versao, 2);
});

test('arquivo que não é projeto é recusado', () => {
  assert.throws(() => abrir('{"x": 1}'), /não é um projeto/);
});

test('projeto v1 real (valores salvos como texto) vira números', () => {
  const j = JSON.parse(lerFixture('projeto_v1.json'));
  const v = j.estado;
  v.fund.t1.geoT.tp1.I = { diametro_m: '0,70', comprimento_enterrado_m: '7,30', afloramento_min_m: '0,3', afloramento_max_m: '1,5' };
  v.torres[0].cargas.ort.compressao[0].vertical_kgf = '20.500';
  v.torres[0].stub.altura_vertical_mm = '736,4';
  v.torres[0].stub.e_real_mm = '';
  v.tipificacoes[0].solos[0].phi_graus = '30';
  v.mat.fck_mpa = '25';
  const { estado } = abrir(JSON.stringify(j));
  const s = estado.fund.t1.tp1.I;
  assert.equal(s.geometria.diametro_m, 0.7); assert.equal(s.geometria.comprimento_enterrado_m, 7.3);
  assert.deepEqual(s.afl, { min: 0.3, max: 1.5 });
  assert.equal(estado.torres[0].cargas.ort.compressao[0].vertical_kgf, 20500);
  assert.equal(estado.torres[0].stub.altura_vertical_mm, 736.4);
  assert.equal(estado.torres[0].stub.e_real_mm, null);
  assert.equal(estado.tipificacoes[0].solos[0].phi_graus, 30);
  assert.equal(estado.alteracoes['materiais.fck_mpa'], undefined, 'fck "25" é o padrão, não alteração');
});
