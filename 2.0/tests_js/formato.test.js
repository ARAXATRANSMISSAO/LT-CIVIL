const test = require('node:test');
const assert = require('node:assert/strict');
const { fmt, fmtG, num } = require('../app/formato.js');

test('fmt pt-BR', () => {
  assert.equal(fmt(0.8, 2), '0,80');
  assert.equal(fmt(40000, 0), '40.000');
  assert.equal(fmt(6420.15, 2), '6.420,15');
  assert.equal(fmt(null), '—');
  assert.equal(fmt(NaN), '—');
  assert.equal(fmtG(1.04, 'fs'), '1,04');
});

test('num lê formatos brasileiros e recusa ambíguos', () => {
  for (const [t, v] of [['0,8', 0.8], ['0.8', 0.8], ['1.234,5', 1234.5], ['1 234,5', 1234.5], ['40.000', 40000],
                        ['40 000', 40000], ['-0,3', -0.3], ['1,234.5', 1234.5], ['12.5', 12.5], [7, 7],
                        ['1.234.567', 1234567], ['0.250', 0.25], ['\u00a01\u202f234,5', 1234.5]]) {
    assert.equal(num(t), v, String(t));
  }
  for (const t of ['1.23.4', 'abc', '', '1,2,3', null]) assert.ok(Number.isNaN(num(t)), String(t));
});
