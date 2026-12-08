const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.F2_EMBUTIDOS = require('./pyodide_util.js').embutidos();
require('../app/formato.js');
const E = require('../app/estado.js');
require('../app/tipos.js');
const TP = require('../app/tipificacao.js');

function estado() {
  const e = E.padrao();
  e.tipificacoes[0].solos = [{ nome: 'I' }, { nome: 'II' }];
  const I = Object.assign(E.itemSolo({ min: 0.3, max: 1.5 }), { adotado: 'tsb' });
  I.tipos.tsb.adotada = { geometria: { diametro_m: 1, comprimento_enterrado_m: 4 },
    verificacao: { atende: true, volume_concreto_m3: 3, profundidade_m: 4, quantitativos: { linhas: [{ peso_total_kgf: 200, escavacao_m3: 5 }] } } };
  e.fund.t1 = { tp1: { I, II: E.itemSolo({ min: 0.3, max: 1.5 }) } };
  return e;
}
const pe = (solo, afl) => ({ tipId: 'tp1', solo, afl_m: afl });
const torreLinha = (pes) => ({ id: 'x1', nome: 'T01', estruturaId: 't1', altura_m: 30, pes });

test('colar lê vírgula decimal e casa nomes sem diferenciar maiúsculas', () => {
  const linha = ['T01', 'torre 1', '30', ...['A', 'B', 'C', 'D'].flatMap(() => ['conjunto 1', 'I', '1,20'])].join('\t');
  const r = TP.colar('Torre\tEstrutura\tAltura\n' + linha, estado());
  assert.equal(r.problemas.length, 0);
  assert.equal(r.linhas.length, 1);
  const l = r.linhas[0];
  assert.equal(l.estruturaId, 't1'); assert.equal(l.altura_m, 30);
  assert.equal(l.pes.A.afl_m, 1.2); assert.equal(l.pes.A.tipId, 'tp1'); assert.equal(l.pes.D.solo, 'I');
});

test('colar marca estrutura desconhecida e mantém a linha', () => {
  const linha = ['T02', 'X', '30', ...['A', 'B', 'C', 'D'].flatMap(() => ['Conjunto 1', 'I', '1'])].join('\t');
  const r = TP.colar(linha, estado());
  assert.equal(r.linhas.length, 1);
  assert.equal(r.linhas[0].estruturaId, null);
  assert.equal(r.problemas[0].linha, 1);
  assert.match(r.problemas[0].msg, /estrutura/);
});

test('colar com colunas faltando marca problema e não quebra', () => {
  const r = TP.colar('T03\tTorre 1\t30\tConjunto 1', estado());
  assert.equal(r.linhas.length, 1);
  assert.ok(r.problemas.some(p => /colunas/.test(p.msg)));
});

test('avisos: solo excluído e afloramento fora de G mín/G máx', () => {
  const e = estado();
  e.linhas[0].torresLinha = [torreLinha({ A: pe('V', 1), B: pe('I', 2), C: pe('I', 1), D: pe('I', 1) })];
  const av = TP.avisos(e, 'l1');
  assert.ok(av.some(a => a.pe === 'A' && a.msg === 'solo inexistente no conjunto'));
  assert.ok(av.some(a => a.pe === 'B' && a.msg === 'afloramento fora de G mín/G máx (0,30 a 1,50 m)'));
  assert.equal(av.filter(a => a.pe === 'C' || a.pe === 'D').length, 0);
});

test('avisos: sem tipo adotado, conjunto não ligado e estaiada', () => {
  const e = estado();
  e.tipificacoes.push({ id: 'tp2', nome: 'Conjunto 2', solos: [{ nome: 'I' }] });
  e.linhas[0].torresLinha = [torreLinha({ A: pe('II', 1), B: { tipId: 'tp2', solo: 'I', afl_m: 1 }, C: pe('I', 1), D: pe('I', 1) })];
  let av = TP.avisos(e, 'l1');
  assert.ok(av.some(a => a.pe === 'A' && a.msg === 'sem tipo adotado'));
  assert.ok(av.some(a => a.pe === 'B' && a.msg === 'conjunto não ligado à estrutura'));
  e.torres[0].tipoEstrutura = 'estaiada';
  av = TP.avisos(e, 'l1');
  assert.ok(av.some(a => a.pe === null && a.msg === 'estrutura estaiada: a implementar'));
  e.linhas[0].torresLinha[0].estruturaId = null;
  assert.ok(TP.avisos(e, 'l1').some(a => a.msg === 'sem estrutura'));
});

test('totalLinha soma os pés com resultado e lista pendentes', () => {
  const e = estado();
  e.linhas[0].torresLinha = [torreLinha({ A: pe('I', 1), B: pe('I', 1), C: pe('I', 1), D: pe('I', 1) })];
  let t = TP.totalLinha(e, 'l1', TP.resultadoSalvo(e));
  assert.deepEqual([t.concreto, t.aco, t.escavacao, t.pes, t.pendentes.length], [12, 800, 20, 4, 0]);
  e.linhas[0].torresLinha[0].pes.B = pe('II', 1);
  t = TP.totalLinha(e, 'l1', TP.resultadoSalvo(e));
  assert.equal(t.pendentes.length, 1);
  assert.equal(t.concreto, 9);
  e.linhas[0].torresLinha[0].pes.C = pe('V', 1);           // solo excluído
  assert.equal(TP.totalLinha(e, 'l1', TP.resultadoSalvo(e)).pendentes.length, 2);
});

test('totalLinha: solo renomeado, conjunto desligado ou estaiada viram pendentes (sem somar dado velho)', () => {
  const e = estado();
  e.linhas[0].torresLinha = [torreLinha({ A: pe('I', 1), B: pe('I', 1), C: pe('I', 1), D: pe('I', 1) })];
  e.tipificacoes[0].solos[0].nome = 'Ia';                 // fund.t1.tp1.I continua lá, com adotado
  let t = TP.totalLinha(e, 'l1', TP.resultadoSalvo(e));
  assert.equal(t.pes, 0); assert.equal(t.concreto, 0); assert.equal(t.pendentes.length, 4);
  e.tipificacoes[0].solos[0].nome = 'I';
  e.torres[0].tips = ['tp9'];
  t = TP.totalLinha(e, 'l1', TP.resultadoSalvo(e));
  assert.equal(t.pes, 0);
  e.torres[0].tips = ['tp1']; e.torres[0].tipoEstrutura = 'estaiada';
  assert.equal(TP.totalLinha(e, 'l1', TP.resultadoSalvo(e)).pes, 0);
});
