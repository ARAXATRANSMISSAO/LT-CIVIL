const test = require('node:test');
const assert = require('node:assert/strict');
const { chamarPy, caso, golden, assertQuaseIgual } = require('./pyodide_util.js');

test('verificar no pyodide = golden do 1A', { timeout: 600000 }, async () => {
  const r = await chamarPy('verificar', [caso('tubulao_sem_base_1')]);
  assertQuaseIgual(r, golden('tubulao_sem_base_1'));
});

test('dimensionar devolve adotada e progresso', { timeout: 600000 }, async () => {
  const fr = [];
  const r = await chamarPy('dimensionar', [caso('sapata_1')], p => fr.push(p.fracao));
  assert.ok(r.solos.I.adotada);
  assert.equal(Math.max(...fr), 1);
});

test('função fora da lista é recusada', async () => {
  await assert.rejects(chamarPy('__import__', ['os']), /não permitida/);
});

test('timeout reinicia o worker', async () => {
  const motor = require('../app/motor.js');
  class WorkerFalso {
    postMessage(m) { if (m.tipo === 'iniciar') setTimeout(() => this.onmessage({ data: { tipo: 'pronto' } }), 0); }
    terminate() {}
  }
  const m = motor._criar({ criarWorker: () => new WorkerFalso(), timeoutMs: 50, embutidos: {} });
  await m.iniciar();
  await assert.rejects(m.chamar('verificar', [{}]), /excedeu/);
  assert.equal(m.reinicios, 1);
});

test('progresso e resposta chegam pela mensagem do worker', async () => {
  const motor = require('../app/motor.js');
  class WorkerEco {
    postMessage(m) {
      setTimeout(() => {
        if (m.tipo === 'iniciar') return this.onmessage({ data: { tipo: 'pronto' } });
        this.onmessage({ data: { tipo: 'progresso', id: m.id, solo: 'I', fracao: 0.5 } });
        this.onmessage({ data: { tipo: 'ok', id: m.id, resultado: { eco: m.funcao } } });
      }, 0);
    }
    terminate() {}
  }
  const m = motor._criar({ criarWorker: () => new WorkerEco(), timeoutMs: 1000, embutidos: {} });
  await m.iniciar();
  const prog = [];
  const r = await m.chamar('dimensionar', [{}], { onProgresso: p => prog.push(p) });
  assert.deepEqual(r, { eco: 'dimensionar' });
  assert.deepEqual(prog, [{ solo: 'I', fracao: 0.5 }]);
});

test('fonte do worker é JavaScript válido', () => {
  const motor = require('../app/motor.js');
  assert.doesNotThrow(() => new Function(motor.fonteWorker()));
  assert.match(motor.fonteWorker(), /pyodide\/v0\.26\.4\/full\/pyodide\.js/);
});

test('timeout derruba todas as chamadas pendentes e reinicia uma vez só', async () => {
  const motor = require('../app/motor.js');
  let criados = 0;
  class W {
    constructor() { this.n = ++criados; }
    postMessage(m) {
      setTimeout(() => {
        if (m.tipo === 'iniciar') return this.onmessage({ data: { tipo: 'pronto' } });
        if (this.n > 1) this.onmessage({ data: { tipo: 'ok', id: m.id, resultado: 'ok' } });   // o worker novo responde
      }, 0);
    }
    terminate() {}
  }
  const m = motor._criar({ criarWorker: () => new W(), timeoutMs: 60, embutidos: {} });
  await m.iniciar();
  const a = m.chamar('verificar', [1]), b = m.chamar('verificar', [2]);
  await assert.rejects(a, /excedeu/); await assert.rejects(b, /excedeu/);
  assert.equal(m.reinicios, 1);
  assert.equal(await m.chamar('verificar', [3]), 'ok');
  await new Promise(r => setTimeout(r, 120));
  assert.equal(m.reinicios, 1, 'nenhum relógio antigo derruba o worker novo');
});

test('falha ao carregar o Python não trava a tela', async () => {
  const motor = require('../app/motor.js');
  class W { postMessage() { setTimeout(() => this.onerror({ message: 'importScripts falhou' }), 0); } terminate() {} }
  const m = motor._criar({ criarWorker: () => new W(), timeoutMs: 1000, embutidos: {} });
  await assert.rejects(m.iniciar(), /importScripts falhou/);
  await assert.rejects(m.chamar('verificar', [{}]), /importScripts falhou/);
});

test('início que nunca termina estoura o tempo de início', async () => {
  const motor = require('../app/motor.js');
  class W { postMessage() {} terminate() {} }
  const m = motor._criar({ criarWorker: () => new W(), timeoutMs: 1000, timeoutInicioMs: 50, embutidos: {} });
  await assert.rejects(m.iniciar(), /não terminou de carregar/);
});
