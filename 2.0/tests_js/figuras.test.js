const test = require('node:test');
const assert = require('node:assert/strict');
const { caso, golden } = require('./pyodide_util.js');
const { doRun, paraSvg } = require('../app/figuras.js');

const FT = { tubulao_sem_base: 'tsb', tubulao_com_base: 'tcb', sapata: 'sap' };
const runDe = nome => { const c = caso(nome); return { ft: FT[c.tipo], entrada: c, res: golden(nome) }; };

test('tubulão sem base: corte e planta com cotas em pt-BR', () => {
  const f = doRun(runDe('tubulao_sem_base_1')).I;
  for (const s of [f.corte, f.planta]) { assert.match(s, /^<svg/); assert.match(s, /viewBox="/); }
  assert.match(f.corte, /D = 0,80 m/);
  assert.match(f.corte, /L = 5,00 m/);
  assert.doesNotMatch(f.corte, /\b0\.80 m/);
});

test('tubulão com base: cota da base', () => {
  const f = doRun(runDe('tubulao_com_base_1')).I;
  assert.match(f.corte, /Db = 2,00 m/);
});

test('sapata: corte e planta', () => {
  const f = doRun(runDe('sapata_1')).I;
  assert.match(f.corte, /^<svg/);
  assert.match(f.planta, /^<svg/);
  assert.match(f.corte + f.planta, /2,70/);   // A do solo I
});

test('solo com erro não gera figura', () => {
  const r = runDe('tubulao_sem_base_3');      // solo V tem erro (esbeltez)
  const f = doRun(r);
  assert.ok(f.I && f.I.corte);
  assert.equal(f.V, undefined);
});

test('paraSvg escapa texto e converte atributos', () => {
  const el = { tipo: 'text', props: { x: 1, fontSize: 2, textAnchor: 'middle', key: 'k' }, filhos: ['a < b & c'] };
  assert.equal(paraSvg(el), '<text x="1" font-size="2" text-anchor="middle">a &lt; b &amp; c</text>');
});
