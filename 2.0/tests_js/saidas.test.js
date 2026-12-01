const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { embutidos, caso, golden } = require('./pyodide_util.js');

// ambiente de navegador mínimo para os scripts clássicos (relatorio20.js usa window)
globalThis.window = globalThis;
globalThis.F2_EMBUTIDOS = embutidos();
globalThis.XLSX = require('../vendor/xlsx.full.min.js');
require('../app/formato.js');
require('../app/estado.js');
require('../app/entrada.js');
require('../app/figuras.js');
new Function(fs.readFileSync(path.join(__dirname, '..', 'app', 'relatorio20.js'), 'utf8'))();
const saidas = require('../app/saidas.js');

const FT = { tubulao_sem_base: 'tsb', tubulao_com_base: 'tcb', sapata: 'sap' };
function runDe(nome, extras) {
  const c = caso(nome);
  return { ft: FT[c.tipo], tipo: saidas.NOME[FT[c.tipo]], torreNome: c.nome_torre, entrada: c, res: golden(nome),
           tipNome: 'Tipificação 1', sistema: 'Ortogonais', linhaNome: '', extras20: extras };
}

test('memória traz números pt-BR e a seção da 2.0', () => {
  const extras = { alteracoes: { 'materiais.fck_mpa': { padrao: 25, valor: 30 } },
                   escolhas: [{ solo: 'I', origem: 'manual' }, { solo: 'II', origem: 'automatico' }],
                   tiposCarga: [{ hipotese: '1', tipo_carga: 'vento' }, { hipotese: '2', tipo_carga: 'construcao' }] };
  const html = saidas.memoriaHtml(runDe('sapata_1', extras), {});
  assert.match(html, /CRITÉRIOS DA 2\.0/);
  assert.match(html, /Padrão ARAXA/);
  assert.match(html, /Adotada manualmente/);
  assert.match(html, /Construção[\s\S]{0,80}1,0/);
  assert.match(html, /Vento[\s\S]{0,80}1,3/);
  assert.match(html, /\d,\d{2}/);
  assert.doesNotMatch(html, /\d\.\d{2} m\b/);
});

test('memória sem extras não quebra (projeto sem marcas)', () => {
  const html = saidas.memoriaHtml(runDe('tubulao_sem_base_1'), {});
  assert.match(html, /CRITÉRIOS DA 2\.0/);
  assert.match(html, /seguem o Padrão ARAXA/);
});

test('run usa a geometria adotada e registra as marcas', async () => {
  const c = caso('tubulao_sem_base_1');
  const e = estadoMinimo(c);
  let recebida = null;
  const motor = { chamar: async (f, args) => { recebida = args[0]; return golden('tubulao_sem_base_1'); } };
  const r = await saidas.run(e, 't1', 'tp1', 'tsb', motor);
  assert.equal(recebida.geometrias.I.diametro_m, 1.2);
  assert.equal(r.ft, 'tsb'); assert.equal(r.tipo, 'Tubulão sem base');
  assert.deepEqual(r.extras20.escolhas.find(x => x.solo === 'I'), { solo: 'I', origem: 'manual' });
  assert.equal(r.extras20.tiposCarga.length, 4);
});

test('xlsx com células numéricas', () => {
  const buf = saidas.xlsx(runDe('tubulao_sem_base_1'));
  const wb = XLSX.read(buf, { type: 'array' });
  assert.deepEqual(wb.SheetNames, ['Resumo', 'Quantitativos']);
  const linhas = XLSX.utils.sheet_to_json(wb.Sheets.Resumo, { header: 1, raw: true });
  const fs = linhas.find(l => l[0] === 'FS tombamento');
  assert.ok(fs && typeof fs[1] === 'number', JSON.stringify(fs));
});

function estadoMinimo(c) {
  const e = F2.estado.padrao();
  const t = e.torres[0];
  t.nome = c.nome_torre; t.stub = c.stub;
  const hip = h => Object.assign({ descricao: '', tipo_carga: 'vento' }, h);
  t.cargas.ort = { compressao: c.cargas_compressao.map(hip), tracao: c.cargas_tracao.map(hip) };
  e.tipificacoes[0].solos = c.solos.map(s => { const x = Object.assign({}, s); delete x.ordem; return x; });
  e.fund.t1 = { tp1: {} };
  for (const s of c.solos) {
    const g = c.geometrias[s.nome];
    e.fund.t1.tp1[s.nome] = { tipo: 'tsb', modo: 'dimensionar', geometria: null, escolhaManual: s.nome === 'I',
                              adotada: { geometria: Object.assign({}, g, s.nome === 'I' ? { diametro_m: 1.2 } : {}) },
                              sap: null, afl: { min: g.afloramento_min_m, max: g.afloramento_max_m } };
  }
  return e;
}
