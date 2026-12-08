// CSV de cargas → conferência → projeto → dimensionar (Python real) → adotar → run → memória de cálculo.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { embutidos, chamarPy } = require('./pyodide_util.js');

globalThis.window = globalThis;
globalThis.F2_EMBUTIDOS = embutidos();
globalThis.XLSX = require('../vendor/xlsx.full.min.js');
for (const m of ['formato', 'estado', 'tipos', 'importacao', 'entrada', 'figuras']) require(`../app/${m}.js`);
new Function(fs.readFileSync(path.join(__dirname, '..', 'app', 'relatorio20.js'), 'utf8'))();
const saidas = require('../app/saidas.js');
const motor = { chamar: (f, args, o) => chamarPy(f, JSON.parse(JSON.stringify(args)), o && o.onProgresso) };

// dois arquivos: um de vento e um sem vento (construção); o segundo soma ao primeiro
const CSV_VENTO = 'Unidade;tf\nFornecedor;ACME\nTorre;Hipótese;Tipo;V;T;L\n' +
  'Torre 1;E4 2;Compressão;20,5;1,8;2,74\n' +
  'Torre 1;E6 2R;Tração;16,17;2,73;0,96\n';
const CSV_CONSTRUCAO = 'Unidade;tf\nTorre;Hipótese;Tipo;V;T;L\n' +
  'Torre 1;A4 12.2;Compressão;20,48;3,16;1,38\n';

test('do CSV à memória de cálculo da sapata', { timeout: 600000 }, async () => {
  let e = F2.estado.padrao();
  const ler = t => F2.importacao.interpretar(F2.importacao.lerArquivo('cargas.csv', t), {});
  e = F2.importacao.aplicar(e, ler(CSV_VENTO), 'vento');
  e = F2.importacao.aplicar(e, ler(CSV_CONSTRUCAO), 'construcao');
  const T = e.torres[0];
  assert.equal(T.cargas.ort.compressao[0].vertical_kgf, 20500);
  assert.equal(T.cargas.ort.compressao.length, 2);
  e.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  const item = Object.assign(F2.estado.itemSolo({ min: 0.3, max: 1.8 }), { adotado: 'sap',
    sap: { sigma_adm: 4, solo_cimento: 'Sim', gamma_sc: 1800, gmin: 0.3, gmax: 1.8, barra_base_mm: 12.5, barra_fuste_mm: 16, barras_extra_base: 1 } });
  e.fund[T.id] = { tp1: { I: item } };

  const { entrada, erros } = F2.entrada.montar(e, T.id, 'tp1', { modo: 'dimensionar', tipo: 'sap' });
  assert.deepEqual(erros, []);
  const r = await motor.chamar('dimensionar', [entrada]);
  const adot = r.solos.I.adotada;
  assert.ok(adot, JSON.stringify(r.solos.I.motivo));
  e.fund[T.id].tp1.I.tipos.sap.adotada = { geometria: adot.geometria };

  const run = await saidas.run(e, T.id, 'tp1', 'sap', motor);
  assert.equal(run.res.erros && Object.keys(run.res.erros).length, 0);
  const html = saidas.memoriaHtml(run, e.doc);
  const fmt = F2.formato.fmt;
  assert.ok(html.includes(fmt(adot.geometria.A, 2)), 'A adotado em pt-BR na memória');
  assert.match(html, /A4 12\.2[\s\S]{0,120}Construção[\s\S]{0,80}1,0/);
  assert.match(html, /E4 2[\s\S]{0,120}Vento[\s\S]{0,80}1,3/);
  assert.match(html, /Dimensionamento automático/);
  assert.match(html, /Autores dos métodos/);
  assert.match(html, /Biarez \(Grenoble\)/);
  const linhasComp = run.res.tabelas.I.compressao;
  const sadm = run.res.resultados.I.sigma_adm_calc;
  const construcao = linhasComp.find(l => l.hipotese === 'A4 12.2');
  assert.ok(Math.abs(construcao.FS_compressao - Math.min(sadm / construcao.sigma_media, sadm / construcao.sigma_borda)) < 1e-9,
            'hipótese de construção sem o acréscimo de 30 %');
});
