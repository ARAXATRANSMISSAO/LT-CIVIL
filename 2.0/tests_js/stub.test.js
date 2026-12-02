const test = require('node:test');
const assert = require('node:assert/strict');
const { calcular } = require('../app/stub.js');

// valores do calcular_stub do motor Python com o stub de tests/casos/tubulao_sem_base_1.json
const STUB = { altura_vertical_mm: 736.4, altura_enterrada_mm: 200, nivel_concreto_mm: 0,
               secante_beta_real: 1.0088, secante_alfa_transversal: 1.0038, secante_alfa_longitudinal: 1.005 };
const perto = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} ≠ ${b}`);

test('igual ao calcular_stub do motor', () => {
  const c = calcular(STUB);
  perto(c.E_real_mm, 97.90919182233282); perto(c.E_trans_mm, 64.25882266912757); perto(c.E_long_mm, 73.73199254055089);
  assert.equal(c.inclinacao_pct, 13.295); perto(c.e1_mm, 13.295000000000002); assert.equal(c.erro, null);
});

test('E digitado prevalece e o calculado continua disponível', () => {
  const c = calcular(Object.assign({}, STUB, { e_real_mm: 120 }));
  assert.equal(c.E_real_mm, 120); perto(c.E_real_calc_mm, 97.90919182233282);
  assert.equal(c.inclinacao_pct, 16.295);
});

test('secante menor que 1 vira erro legível', () => {
  const c = calcular(Object.assign({}, STUB, { secante_beta_real: 0.99 }));
  assert.match(c.erro, /sec β real/); assert.equal(c.E_real_mm, null);
});
