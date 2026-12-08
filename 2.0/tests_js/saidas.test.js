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
require('../app/tipos.js');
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

test('run só leva os solos com o tipo adotado', async () => {
  const c = caso('tubulao_sem_base_1');
  const e = estadoMinimo(c);
  e.fund.t1.tp1.II.adotado = 'sap';
  let recebida = null;
  const motor = { chamar: async (f, args) => { recebida = args[0]; return golden('tubulao_sem_base_1'); } };
  const r = await saidas.run(e, 't1', 'tp1', 'tsb', motor);
  assert.deepEqual(recebida.solos.map(s => s.nome), ['I', 'III']);
  assert.deepEqual(r.extras20.escolhas.map(x => x.solo), ['I', 'III']);
});

test('tiposAdotados lista só os tipos com solo adotado, na ordem do registro', () => {
  const e = F2.estado.padrao();
  e.tipificacoes[0].solos = [{ nome: 'I' }, { nome: 'II' }, { nome: 'III' }];
  const com = tipo => { const it = Object.assign(F2.estado.itemSolo(), { adotado: tipo }); it.tipos[tipo].adotada = { geometria: {} }; return it; };
  e.fund.t1 = { tp1: { I: com('sap'), II: F2.estado.itemSolo(), III: com('tsb') } };
  assert.deepEqual(saidas.tiposAdotados(e, 't1', 'tp1'), [{ tipo: 'tsb', solos: ['III'] }, { tipo: 'sap', solos: ['I'] }]);
  assert.deepEqual(saidas.tiposAdotados(F2.estado.padrao(), 't1', 'tp1'), []);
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
    const it = Object.assign(F2.estado.itemSolo({ min: g.afloramento_min_m, max: g.afloramento_max_m }), { adotado: 'tsb' });
    it.tipos.tsb = { modo: 'dimensionar', geometria: null, escolhaManual: s.nome === 'I',
                     adotada: { geometria: Object.assign({}, g, s.nome === 'I' ? { diametro_m: 1.2 } : {}) } };
    e.fund.t1.tp1[s.nome] = it;
  }
  return e;
}

test('tipo adotado sem geometria não conta como pronto para a memória', () => {
  const e = F2.estado.padrao();
  e.tipificacoes[0].solos = [{ nome: 'I' }, { nome: 'II' }];
  const I = Object.assign(F2.estado.itemSolo(), { adotado: 'tsb' });
  I.tipos.tsb.adotada = { geometria: { diametro_m: 1, comprimento_enterrado_m: 4 } };
  const II = Object.assign(F2.estado.itemSolo(), { adotado: 'tsb' });       // busca não achou opção
  e.fund.t1 = { tp1: { I, II } };
  assert.deepEqual(saidas.tiposAdotados(e, 't1', 'tp1'), [{ tipo: 'tsb', solos: ['I'] }]);
  assert.deepEqual(saidas.adotadosSemGeometria(e, 't1', 'tp1'), [{ solo: 'II', tipo: 'tsb' }]);
  II.tipos.tsb.modo = 'verificar'; II.tipos.tsb.geometria = { diametro_m: 1 };   // digitado incompleto
  assert.deepEqual(saidas.adotadosSemGeometria(e, 't1', 'tp1'), [{ solo: 'II', tipo: 'tsb' }]);
});

test('run lista os autores de cada esforço', async () => {
  const c = caso('tubulao_sem_base_1');
  const e = estadoMinimo(c);
  const motor = { chamar: async () => golden('tubulao_sem_base_1') };
  const r = await saidas.run(e, 't1', 'tp1', 'tsb', motor);
  const doI = r.extras20.autores.filter(a => a.solo === 'I');
  for (const n of ['Terzaghi', 'Biarez (Grenoble)', 'Broms (planilha ARAXA)']) assert.ok(doI.some(a => a.autor === n), n);
  assert.ok(doI.every(a => a.criterio === 'conservador' && a.motivo === null));
});

test('run registra o autor escolhido e o motivo', async () => {
  const c = caso('tubulao_sem_base_1');
  const e = estadoMinimo(c);
  e.fund.t1.tp1.I.tipos.tsb.autores = { tombamento: 'broms' };
  e.fund.t1.tp1.I.tipos.tsb.autoresMotivo = { tombamento: 'x' };
  const motor = { chamar: async () => golden('tubulao_sem_base_1') };
  const r = await saidas.run(e, 't1', 'tp1', 'tsb', motor);
  const t = r.extras20.autores.find(a => a.solo === 'I' && a.esforco === 'tombamento');
  assert.deepEqual([t.autor, t.criterio, t.motivo], ['Broms (planilha ARAXA)', 'escolha', 'x']);
});

test('memória: autor que valeu de verdade e o tombamento pelo cap. 15 (Broms do livro e Winkler)', async () => {
  const c = caso('tubulao_sem_base_1');
  const e = estadoMinimo(c);
  const tomb = { fs: 1.2, hipotese: 'E4', atende: true, autor: 'broms_livro', criterio: 'conservador', autores: {
    broms: { fs: 1.35, atende: true }, broms_livro: { fs: 1.2, atende: true, caso: 'longa', Hu_kgf: 12000, H_kgf: 10000 },
    winkler_arenoso: { fs: null, atende: true, informativo: true, classe_solo: 'areia_media', y_topo_mm: 4.2, M_max_kgfm: 8500, z_M_max_m: 1.5 },
    winkler_argiloso: { fs: null, atende: true, informativo: true, classe_solo: 'argila_rija', y_topo_mm: 2.1, M_max_kgfm: 7000, z_M_max_m: 1.0 } } };
  const motor = { chamar: async f => (f === 'verificar_autores' ? { solos: { I: { tombamento: tomb } }, erros: {} } : golden('tubulao_sem_base_1')) };
  const r = await saidas.run(e, 't1', 'tp1', 'tsb', motor);
  const t = r.extras20.autores.find(a => a.solo === 'I' && a.esforco === 'tombamento');
  assert.equal(t.autor, 'Broms (Velloso e Lopes)');
  assert.equal(r.extras20.tombamento.I.winkler_arenoso.y_topo_mm, 4.2);
  assert.equal(r.extras20.tombamento.I.winkler_argiloso.y_topo_mm, 2.1);
  const html = saidas.memoriaHtml(r, e.doc);
  assert.match(html, /Tombamento pelo cap\. 15/);
  assert.match(html, /arenoso \(areia medianamente compacta\)[\s\S]*4,20/);
  assert.match(html, /argiloso \(argila rija\)[\s\S]*2,10/);
  assert.match(html, /estaca longa/);
});
