const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');
const { embutidos } = require('./pyodide_util.js');

globalThis.F2_EMBUTIDOS = embutidos();
require('../app/formato.js');
const estadoMod = require('../app/estado.js');
const tela = require('../app/tela.js');

test('textoMotivo: exemplo exato da spec', () => {
  const m = { codigo: 'nao_atende', verificacao: 'arrancamento', fs: 0.92,
              geometria: { diametro_m: 1.2, comprimento_enterrado_m: 12 }, sugestao: 'tubulao_com_base' };
  assert.equal(tela.textoMotivo(m, 'tsb'),
    'Até L = 12,00 m o arrancamento governa (FS 0,92 com D 1,20 e L 12,00). Considere tubulão com base.');
});

test('textoMotivo: código do motor e sapata', () => {
  assert.match(tela.textoMotivo({ codigo: 'esbeltez_90', geometria: {} }, 'tsb'), /λ > 90/);
  const s = tela.textoMotivo({ codigo: 'nao_atende', verificacao: 'compressao', fs: 0.81,
                               geometria: { A: 6, a: 0.6, La: 1.6, Lb: 0.2, Lf: 3.2 }, sugestao: null }, 'sap');
  assert.equal(s, 'Até profundidade = 5,00 m a compressão governa (FS 0,81 com A 6,00 e profundidade 5,00).');
});

test('linhasResultado formata FS e marca a adotada', () => {
  const r = {
    adotada: { geometria: { diametro_m: 1, comprimento_enterrado_m: 4.5 },
               verificacao: { atende: true, volume_concreto_m3: 3.93, governa: { verificacao: 'arrancamento', fs: 1.04 },
                              quantitativos: { linhas: [{ peso_total_kgf: 150 }, { peso_total_kgf: 182 }] } } },
    alternativas: [{ geometria: { diametro_m: 1.2, comprimento_enterrado_m: 4.5 },
                     verificacao: { atende: true, volume_concreto_m3: 5.65, governa: { verificacao: 'arrancamento', fs: 1.21 } } }],
    motivo: null,
  };
  const l = tela.linhasResultado(r, 'tsb');
  assert.equal(l.length, 2);
  assert.deepEqual([l[0].rotulo, l[0].fsMin, l[0].concreto, l[0].aco, l[0].governa], ['Adotada', '1,04', '3,93', '182', 'Arrancamento']);
  assert.equal(l[1].aco, '—');
  assert.equal(l[0].geometria, 'D 1,00 · L 4,50');
});

test('etapasConcluidas: cargas só com todas as hipóteses classificadas', () => {
  const e = estadoMod.padrao();
  const t = e.torres[0];
  t.cargas.ort.compressao = [{ hipotese: 'H1', descricao: '', tipo_carga: null, vertical_kgf: 1, transversal_kgf: 0, longitudinal_kgf: 0 }];
  assert.equal(tela.etapasConcluidas(e, 't1').cargas, false);
  t.cargas.ort.compressao[0].tipo_carga = 'vento';
  assert.equal(tela.etapasConcluidas(e, 't1').cargas, true);
});

test('página carrega no navegador simulado: menu C1 sem logo e etapas', async () => {
  const raiz = path.join(__dirname, '..');
  const html = fs.readFileSync(path.join(raiz, 'index.html'), 'utf8');
  const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'file:///C:/fundacoes/2.0/index.html', pretendToBeVisual: true });
  const w = dom.window;
  const srcs = [...w.document.querySelectorAll('script[src]')].map(s => s.getAttribute('src'));
  assert.deepEqual(srcs.slice(-11), ['app/embutidos.js', 'app/formato.js', 'app/motor.js', 'app/estado.js', 'app/importacao.js',
    'app/entrada.js', 'app/figuras.js', 'app/relatorio20.js', 'app/saidas.js', 'app/tela.js', 'app/iniciar.js'].slice(-11));
  for (const src of srcs) {
    if (src.startsWith('../modelo/docx')) continue;    // biblioteca grande, só usada no Word
    w.eval(fs.readFileSync(path.join(raiz, src), 'utf8'));
  }
  await new Promise(r => setTimeout(r, 50));
  const menu = w.document.querySelector('nav.menu');
  assert.ok(menu, 'menu lateral');
  const itens = [...menu.querySelectorAll('[data-etapa]')].map(b => b.textContent.replace('✓', '').trim());
  assert.deepEqual(itens, ['Torre', 'Cargas', 'Solos', 'Resultados', 'Desenho', 'Memória de cálculo']);
  assert.equal(menu.querySelector('img'), null);
  assert.doesNotMatch(menu.textContent, /Fundações 2\.0/);
  menu.querySelector('[data-etapa="cargas"]').click();
  assert.match(w.document.querySelector('main').textContent, /Importar/);
  assert.match(w.document.querySelector('main').textContent, /Baixar modelo/);
});

// ---------------------------------------------------------------- fluxo na página simulada, com o Python de verdade
async function abrirPagina() {
  const raiz = path.join(__dirname, '..');
  const html = fs.readFileSync(path.join(raiz, 'index.html'), 'utf8');
  const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'file:///C:/fundacoes/2.0/index.html', pretendToBeVisual: true });
  const w = dom.window;
  for (const src of [...w.document.querySelectorAll('script[src]')].map(s => s.getAttribute('src'))) {
    if (src.startsWith('../modelo/docx')) continue;
    w.eval(fs.readFileSync(path.join(raiz, src), 'utf8'));
  }
  await new Promise(r => setTimeout(r, 20));
  const { chamarPy } = require('./pyodide_util.js');
  const app = w.F2.app;
  app.motor = { chamar: (f, args, o) => chamarPy(f, JSON.parse(JSON.stringify(args)), o && o.onProgresso), dxf: async () => '' };
  app.motorPronto = Promise.resolve();
  return { w, app, d: w.document };
}

const muda = (w, el, valor) => { el.value = valor; el.dispatchEvent(new w.Event('change', { bubbles: true })); };

test('todas as etapas abrem sem erro', async () => {
  const { d } = await abrirPagina();
  for (const b of [...d.querySelectorAll('nav.menu [data-etapa]')]) {
    b.click();
    const main = d.querySelector('main');
    assert.ok(main.textContent.length > 20, b.dataset.etapa);
    assert.equal(main.querySelector('.aviso-erro'), null, b.dataset.etapa);
  }
});

test('importar CSV, conferir, dimensionar com o Python e mostrar em pt-BR', { timeout: 600000 }, async () => {
  const { w, app, d } = await abrirPagina();
  const imp = w.F2.importacao;
  const csv = 'Unidade;kgf\nFornecedor;ACME\nTorre;Hipótese;Descrição;Tipo;V;T;L\n' +
    'Torre 1;E4 2;Vento máximo;Compressão;20500;1800;2740\nTorre 1;A4 12.2;Montagem;Compressão;20480;3160;1380\n' +
    'Torre 1;E6 2R;Vento transversal;Tração;16170;2730;960\nTorre 1;Z9;;Tração;13620;3210;230\n';
  app.conferencia = imp.interpretar(imp.lerArquivo('c.csv', csv), {});
  app.etapa = 'cargas'; app.render();
  d.querySelector('[data-acao="confirmarImportacao"]').click();
  assert.match(d.querySelector('main').textContent, /Classifique o tipo de carga de 1/);   // Z9 sem classificação
  muda(w, d.querySelector('select[data-conf="Torre 1|tracao|1"]'), 'vento');
  d.querySelector('[data-acao="confirmarImportacao"]').click();
  assert.equal(app.estado.torres[0].cargas.ort.compressao[1].tipo_carga, 'construcao');
  assert.equal(app.estado.codigosFornecedor.ACME['A4 12.2'], 'construcao');

  // solos: dois solos, tubulão sem base dimensionado; o segundo em modo verificar com geometria digitada
  d.querySelector('nav.menu [data-etapa="solos"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  const tId = app.estado.torres[0].id;
  const modoS2 = d.querySelector(`select[data-path="fund.${tId}.tp1.S2.modo"]`);
  muda(w, modoS2, 'verificar');
  muda(w, d.querySelector(`input[data-path="fund.${tId}.tp1.S2.geometria.diametro_m"]`), '0,8');
  muda(w, d.querySelector(`input[data-path="fund.${tId}.tp1.S2.geometria.comprimento_enterrado_m"]`), '6');
  assert.equal(app.estado.fund[tId].tp1.S2.geometria.diametro_m, 0.8);

  d.querySelector('nav.menu [data-etapa="resultados"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  for (let i = 0; i < 600 && (app.rodando || Object.values(app.resultados).some(r => (r.alternativas || []).some(a => a.calculando))); i++) {
    await new Promise(r => setTimeout(r, 100));
  }
  const txt = d.querySelector('main').textContent;
  assert.equal(app.erro, null, app.erro);
  assert.match(txt, /Adotada/);
  assert.match(txt, /D \d,\d{2} · L \d+,\d{2}/);
  assert.match(txt, /Hipóteses que governam/);
  assert.match(txt, /Modo verificar/);
  assert.ok(app.estado.fund[tId].tp1.S1.adotada, 'adotada gravada no projeto');
});
