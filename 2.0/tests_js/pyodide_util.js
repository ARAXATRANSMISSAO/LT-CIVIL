// Carrega o pacote Python da 2.0 no pyodide do Node, com a MESMA rotina que o worker usa no navegador.
const path = require('node:path');
const fs = require('node:fs');
const vm = require('node:vm');

const RAIZ = path.resolve(__dirname, '..');
let pronto = null;

function embutidos() {
  const ctx = { window: {} };
  vm.runInNewContext(fs.readFileSync(path.join(RAIZ, 'app', 'embutidos.js'), 'utf8'), ctx);
  return ctx.window.F2_EMBUTIDOS;
}

async function pyodide() {
  if (!pronto) {
    pronto = (async () => {
      const { loadPyodide } = require('pyodide');
      const motor = require('../app/motor.js');
      const py = await loadPyodide();
      await py.loadPackage(['numpy', 'pandas'], { messageCallback: () => {} });
      motor.prepararPython(py, embutidos());
      return py;
    })();
  }
  return pronto;
}

async function chamarPy(funcao, args, onProgresso) {
  const motor = require('../app/motor.js');
  return motor.chamarPython(await pyodide(), funcao, args, onProgresso);
}

function caso(nome) {
  return JSON.parse(fs.readFileSync(path.join(RAIZ, 'tests', 'casos', nome + '.json'), 'utf8'));
}

function golden(nome) {
  return JSON.parse(fs.readFileSync(path.join(RAIZ, 'tests', 'golden', nome + '.json'), 'utf8'));
}

function assertQuaseIgual(obtido, esperado, caminho = '') {
  const assert = require('node:assert/strict');
  if (esperado && typeof esperado === 'object' && !Array.isArray(esperado)) {
    assert.deepEqual(Object.keys(obtido).sort(), Object.keys(esperado).sort(), caminho);
    for (const k of Object.keys(esperado)) assertQuaseIgual(obtido[k], esperado[k], caminho + '.' + k);
  } else if (Array.isArray(esperado)) {
    assert.equal(obtido.length, esperado.length, caminho);
    esperado.forEach((e, i) => assertQuaseIgual(obtido[i], e, `${caminho}[${i}]`));
  } else if (typeof esperado === 'number' && typeof obtido === 'number') {
    assert.ok(Math.abs(obtido - esperado) <= 1e-9 * Math.max(1, Math.abs(esperado)), `${caminho}: ${obtido} != ${esperado}`);
  } else {
    assert.equal(obtido, esperado, caminho);
  }
}

module.exports = { pyodide, chamarPy, caso, golden, assertQuaseIgual, embutidos, RAIZ };
