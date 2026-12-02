const test = require('node:test');
const assert = require('node:assert/strict');
const { golden } = require('./pyodide_util.js');
require('../app/formato.js');
const T = require('../app/tabelas.js');

test('tabelas do tubulão: compressão, tombamento, N1 e N2 em pt-BR', () => {
  const h = T.html(golden('tubulao_sem_base_1'), 'tsb', 'I');
  for (const t of ['Verificação à compressão', 'Verificação ao tombamento', 'Armadura longitudinal — N1', 'Cisalhamento e armadura transversal — N2']) assert.ok(h.includes(t), t);
  assert.match(h, /Tensão admissível[\s\S]*kgf\/cm²[\s\S]*\d,\d{2}/);
  assert.doesNotMatch(h, /\d\.\d{2}<\/td>/);
});

test('tabelas da sapata', () => {
  const h = T.html(golden('sapata_1'), 'sap', 'I');
  assert.match(h, /Compressão e deslizamento/); assert.match(h, /σ borda máx\./);
  assert.match(h, /Armaduras adotadas e punção/);
});

test('tubulão com base troca as linhas de geometria', () => {
  assert.match(T.html(golden('tubulao_com_base_1'), 'tcb', 'I'), /Diâmetro da base Db/);
  assert.doesNotMatch(T.html(golden('tubulao_sem_base_1'), 'tsb', 'I'), /Diâmetro da base Db/);
});

test('situação REVER em vermelho e solo sem resultado', () => {
  const res = { resultados: { I: { compressao: 'REVER', D_m: 1 } } };
  assert.match(T.html(res, 'tsb', 'I'), /class="falha">REVER/);
  assert.match(T.html(res, 'tsb', 'II'), /Sem resultado/);
});
