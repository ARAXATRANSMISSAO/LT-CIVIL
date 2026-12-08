const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { embutidos } = require('./pyodide_util.js');

globalThis.F2_EMBUTIDOS = embutidos();
const estadoMod = require('../app/estado.js');
const { padrao, serializar, abrir } = estadoMod;

const lerFixture = n => fs.readFileSync(path.join(__dirname, 'fixtures', n), 'utf8');

test('projeto v1 abre em modo verificar com a geometria digitada', () => {
  const { estado } = abrir(lerFixture('projeto_v1.json'));
  const it = estado.fund.t1.tp1.I, s = it.tipos.tsb;
  assert.equal(it.adotado, 'tsb');
  assert.equal(s.modo, 'verificar');
  assert.equal(s.geometria.diametro_m, 0.7);
  assert.equal(s.geometria.comprimento_enterrado_m, 7.3);
  assert.deepEqual(it.afl, { min: 0.3, max: 1.5 });
});

test('torre sem geometria na v1 entra em modo dimensionar', () => {
  const { estado } = abrir(lerFixture('projeto_v1.json'));
  const s = estado.fund.t2.tp1.I.tipos.tsb;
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

test('ida e volta v3', () => {
  const e = padrao();
  e.tipificacoes[0].solos = [{ nome: 'I' }];
  e.fund.t1 = { tp1: { I: estadoMod.itemSolo() } };
  assert.deepEqual(abrir(serializar(e)).estado, e);
  assert.equal(JSON.parse(serializar(e)).versao, 4);
  assert.equal(e.versao, 4);
});

test('itemSolo traz os três tipos em modo dimensionar e padrões da sapata', () => {
  const it = estadoMod.itemSolo();
  assert.equal(it.adotado, null);
  assert.deepEqual(Object.keys(it.tipos), ['tsb', 'tcb', 'sap']);
  for (const k of ['tsb', 'tcb', 'sap']) assert.deepEqual(it.tipos[k], { modo: 'dimensionar', geometria: null, adotada: null, escolhaManual: false, autores: {}, autoresMotivo: {} });
  assert.deepEqual(it.sap, { sigma_adm: 2, solo_cimento: 'Não', gamma_sc: 1800, gmin: 0.3, gmax: 1.5, barra_base_mm: 12.5, barra_fuste_mm: 16, barras_extra_base: 0 });
  assert.deepEqual(it.afl, { min: 0.3, max: 1.5 });
});

test('projeto v2 (um tipo por solo) migra para v3 sem perder geometria nem adotada', () => {
  const e = padrao(); e.versao = 2;
  e.tipificacoes[0].solos = [{ nome: 'I' }, { nome: 'II' }];
  e.fund.t1 = { tp1: {
    I: { tipo: 'tcb', modo: 'verificar', geometria: { diametro_m: 1, diametro_base_m: 2.5, comprimento_enterrado_m: 5 }, adotada: null, escolhaManual: false, sap: null, afl: { min: 0.4, max: 1.6 } },
    II: { tipo: 'sap', modo: 'dimensionar', geometria: null, adotada: { geometria: { A: 3 } }, escolhaManual: true,
          sap: { sigma_adm: 3, solo_cimento: 'Sim', gamma_sc: 1800, gmin: 0.3, gmax: 1.8, barra_base_mm: 12.5, barra_fuste_mm: 16, barras_extra_base: 1 }, afl: { min: 0.3, max: 1.8 } } } };
  const { estado } = abrir(JSON.stringify({ app: 'fundacoes', versao: 2, estado: e }));
  assert.equal(estado.versao, 4);
  const I = estado.fund.t1.tp1.I, II = estado.fund.t1.tp1.II;
  assert.equal(I.adotado, 'tcb');
  assert.deepEqual(I.tipos.tcb.geometria, { diametro_m: 1, diametro_base_m: 2.5, comprimento_enterrado_m: 5 });
  assert.equal(I.tipos.tcb.modo, 'verificar');
  assert.equal(I.tipos.tsb.modo, 'dimensionar');
  assert.deepEqual(I.afl, { min: 0.4, max: 1.6 });
  assert.equal(I.sap.sigma_adm, 2);
  assert.equal(II.adotado, 'sap'); assert.equal(II.tipos.sap.escolhaManual, true);
  assert.deepEqual(II.tipos.sap.adotada, { geometria: { A: 3 } });
  assert.equal(II.sap.sigma_adm, 3);
  assert.equal('tipo' in I, false);
});

test('localStorage com estado v2 também migra', () => {
  const e = padrao(); e.versao = 2;
  e.fund.t1 = { tp1: { I: { tipo: 'tsb', modo: 'dimensionar', geometria: null, adotada: null, escolhaManual: false, sap: null, afl: { min: 0.3, max: 1.5 } } } };
  const mem = {}; globalThis.localStorage = { getItem: k => mem[k] || null, setItem: (k, v) => { mem[k] = v; } };
  try {
    estadoMod.salvarLocal(e);
    const c = estadoMod.carregarLocal();
    assert.equal(c.versao, 4); assert.equal(c.fund.t1.tp1.I.adotado, 'tsb');
  } finally { delete globalThis.localStorage; }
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
  const it = estado.fund.t1.tp1.I, s = it.tipos.tsb;
  assert.equal(s.geometria.diametro_m, 0.7); assert.equal(s.geometria.comprimento_enterrado_m, 7.3);
  assert.deepEqual(it.afl, { min: 0.3, max: 1.5 });
  assert.equal(estado.torres[0].cargas.ort.compressao[0].vertical_kgf, 20500);
  assert.equal(estado.torres[0].stub.altura_vertical_mm, 736.4);
  assert.equal(estado.torres[0].stub.e_real_mm, null);
  assert.equal(estado.tipificacoes[0].solos[0].phi_graus, 30);
  assert.equal(estado.alteracoes['materiais.fck_mpa'], undefined, 'fck "25" é o padrão, não alteração');
});

test('padrão é versão 4 com estrutura autoportante e tipificação vazia', () => {
  const e = padrao();
  assert.equal(e.versao, 4);
  assert.equal(e.torres[0].tipoEstrutura, 'autoportante');
  assert.equal(e.linhas[0].torresLinha.length, 0);
  assert.equal(e.tipificacoes[0].nome, 'Conjunto 1');
  assert.equal(JSON.stringify(estadoMod.itemSolo().tipos.tsb.autores), '{}');
  assert.equal(JSON.stringify(estadoMod.itemSolo().tipos.tsb.autoresMotivo), '{}');
  assert.deepEqual(Object.keys(estadoMod.pesVazios()), ['A', 'B', 'C', 'D']);
});

test('projeto v3 abre como v4 sem perder adotado, geometria digitada nem alternativas', () => {
  const e = padrao();
  delete e.torres[0].tipoEstrutura; delete e.linhas[0].torresLinha; e.versao = 3;
  const it = estadoMod.itemSolo();
  for (const t of Object.values(it.tipos)) { delete t.autores; delete t.autoresMotivo; }
  it.adotado = 'tcb';
  it.tipos.tcb = { modo: 'verificar', geometria: { diametro_m: 1 }, adotada: { geometria: { diametro_m: 1.2 }, alternativas: [1] }, escolhaManual: true };
  e.fund.t1 = { tp1: { I: it } };
  const { estado } = abrir(JSON.stringify({ app: 'fundacoes', versao: 3, estado: e }));
  const I = estado.fund.t1.tp1.I;
  assert.equal(estado.versao, 4);
  assert.equal(I.adotado, 'tcb');
  assert.equal(I.tipos.tcb.geometria.diametro_m, 1);
  assert.equal(I.tipos.tcb.adotada.geometria.diametro_m, 1.2);
  assert.equal(I.tipos.tcb.adotada.alternativas.length, 1);
  assert.equal(I.tipos.tcb.escolhaManual, true);
  assert.equal(JSON.stringify(I.tipos.tcb.autores), '{}');
  assert.equal(estado.torres[0].tipoEstrutura, 'autoportante');
  assert.equal(estado.linhas[0].torresLinha.length, 0);
});

test('migrar não sobrescreve autores nem torresLinha existentes', () => {
  const e = padrao();
  const it = estadoMod.itemSolo();
  it.tipos.tsb.autores = { tombamento: 'broms' }; it.tipos.tsb.autoresMotivo = { tombamento: 'x' };
  e.fund.t1 = { tp1: { I: it } };
  e.linhas[0].torresLinha = [{ id: 'a', nome: 'T01', estruturaId: 't1', altura_m: 30, pes: estadoMod.pesVazios() }];
  estadoMod.migrar(estadoMod.migrar(e));
  assert.equal(e.fund.t1.tp1.I.tipos.tsb.autores.tombamento, 'broms');
  assert.equal(e.fund.t1.tp1.I.tipos.tsb.autoresMotivo.tombamento, 'x');
  assert.equal(e.linhas[0].torresLinha[0].nome, 'T01');
});
