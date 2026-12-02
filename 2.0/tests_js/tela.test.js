const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');
const { embutidos } = require('./pyodide_util.js');

globalThis.F2_EMBUTIDOS = embutidos();
require('../app/formato.js');
require('../app/tipos.js');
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
  assert.deepEqual(srcs.slice(-13), ['app/embutidos.js', 'app/formato.js', 'app/stub.js', 'app/motor.js', 'app/estado.js', 'app/tipos.js', 'app/importacao.js',
    'app/entrada.js', 'app/figuras.js', 'app/relatorio20.js', 'app/saidas.js', 'app/tela.js', 'app/iniciar.js']);
  for (const src of srcs) {
    if (src.startsWith('../modelo/docx')) continue;    // biblioteca grande, só usada no Word
    w.eval(fs.readFileSync(path.join(raiz, src), 'utf8'));
  }
  await new Promise(r => setTimeout(r, 50));
  const menu = w.document.querySelector('nav.menu');
  assert.ok(menu, 'menu lateral');
  const itens = [...menu.querySelectorAll('[data-etapa]')].map(b => b.textContent.replace('✓', '').trim());
  assert.deepEqual(itens, ['Linhas e torres', 'Torre', 'Cargas', 'Solos', 'Resultados', 'Desenho', 'Memória de cálculo']);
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

// ---------------------------------------------------------------- correções da revisão final
async function esperarFim(app) {
  for (let i = 0; i < 900 && (app.rodando || Object.values(app.resultados).some(r => (r.alternativas || []).some(a => a.calculando))); i++) {
    await new Promise(r => setTimeout(r, 100));
  }
}

function prepararCargas(app) {
  const T = app.estado.torres[0];
  T.cargas.ort.compressao = [{ hipotese: 'C1', descricao: '', tipo_carga: 'vento', vertical_kgf: 20500, transversal_kgf: 1800, longitudinal_kgf: 2740 }];
  T.cargas.ort.tracao = [{ hipotese: 'T1', descricao: '', tipo_carga: 'vento', vertical_kgf: 16170, transversal_kgf: 2730, longitudinal_kgf: 960 }];
}

test('tipificação com tubulão e sapata: todas as alternativas completam', { timeout: 900000 }, async () => {
  const { w, app, d } = await abrirPagina();
  prepararCargas(app);
  d.querySelector('nav.menu [data-etapa="solos"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  const tId = app.estado.torres[0].id;
  muda(w, d.querySelector(`select[data-path="fund.${tId}.tp1.S2.tipo"]`), 'sap');
  assert.ok(app.estado.fund[tId].tp1.S2.sap && app.estado.fund[tId].tp1.S2.sap.sigma_adm > 0, 'sapata ganha parâmetros padrão');
  d.querySelector('nav.menu [data-etapa="resultados"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  assert.equal(app.erro, null, app.erro);
  for (const [solo, r] of Object.entries(app.resultados)) {
    assert.ok(r.adotada, solo);
    for (const a of r.alternativas || []) assert.ok(a.verificacao.linha || a.verificacao.atende === false, `${solo}: alternativa ficou só na geotecnia`);
  }
});

test('trocar de torre no meio do cálculo não mistura resultados', async () => {
  const { app, d } = await abrirPagina();
  prepararCargas(app);
  const t1 = app.estado.torres[0].id;
  d.querySelector('nav.menu [data-etapa="solos"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  app.estado.torres.push(Object.assign(JSON.parse(JSON.stringify(app.estado.torres[0])), { id: 't2', nome: 'Outra' }));
  let soltar;
  const portao = new Promise(r => { soltar = r; });
  const geo = { diametro_m: 1, comprimento_enterrado_m: 4, afloramento_min_m: 0.3, afloramento_max_m: 1.5 };
  app.motor = { chamar: async f => { if (f !== 'dimensionar') return { atende: true, verificacoes: {}, governa: {}, linha: {} };
    await portao; return { solos: { S1: { adotada: { geometria: geo, verificacao: { atende: true, governa: { verificacao: 'compressao', fs: 2 }, verificacoes: {}, volume_concreto_m3: 3 } }, alternativas: [], motivo: null } }, transpasse: null, erros: {} }; } };
  app.motorPronto = Promise.resolve();
  d.querySelector('nav.menu [data-etapa="resultados"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  app.torreId = 't2'; app.resultados = {}; app.render();          // usuário trocou de torre
  soltar();
  await esperarFim(app);
  assert.deepEqual(app.estado.fund[t1].tp1.S1.adotada.geometria, geo, 'resultado gravado na torre de origem');
  assert.equal(app.resultados.S1, undefined, 'não aparece na torre atual');
});

test('resultado antigo some quando o novo cálculo não traz o solo', async () => {
  const { app, d } = await abrirPagina();
  prepararCargas(app);
  d.querySelector('nav.menu [data-etapa="solos"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  const tId = app.estado.torres[0].id;
  app.estado.fund[tId].tp1.S1.adotada = { geometria: { diametro_m: 9 } };
  app.resultados.S1 = { adotada: { geometria: { diametro_m: 9 }, verificacao: {} }, alternativas: [] };
  app.motor = { chamar: async () => ({ solos: {}, transpasse: null, erros: { S1: 'ValueError: algo' } }) };
  app.motorPronto = Promise.resolve();
  d.querySelector('nav.menu [data-etapa="resultados"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  assert.equal(app.estado.fund[tId].tp1.S1.adotada, null);
  assert.equal(app.resultados.S1, undefined);
});

test('motor que não carrega: a tela mostra o erro e não fica em "Calculando…"', async () => {
  const { app, d } = await abrirPagina();
  prepararCargas(app);
  d.querySelector('nav.menu [data-etapa="solos"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  const falha = Promise.reject(new Error('Falha ao carregar o motor de cálculo: rede'));
  falha.catch(() => {});
  app.motor = { pronto: () => falha, chamar: () => falha };
  app.motorPronto = falha;
  d.querySelector('nav.menu [data-etapa="resultados"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  assert.match(app.erro || '', /rede/);
  assert.equal(app.rodando, false);
});

test('editar um campo não redesenha a tela (o cursor não se perde)', async () => {
  const { w, d } = await abrirPagina();
  d.querySelector('nav.menu [data-etapa="torre"]').click();
  const sel = 'input[data-path="torres.0.stub.altura_real_mm"]';
  const el = d.querySelector(sel);
  muda(w, el, '745,5');
  assert.equal(d.querySelector(sel), el, 'o mesmo campo continua na tela');
  assert.equal(el.value, '745,5');
});

test('arquivo sem unidade: a conferência pede a unidade antes de confirmar', async () => {
  const { w, app, d } = await abrirPagina();
  const imp = w.F2.importacao;
  const linhas = imp.lerArquivo('c.csv', 'Torre;Hipótese;Descrição;Tipo;V;T;L\nTorre 1;E1;Vento;Compressão;20,5;1;1\n');
  app.importacaoLinhas = linhas;
  app.conferencia = imp.interpretar(linhas, {});
  app.etapa = 'cargas'; app.render();
  d.querySelector('[data-acao="confirmarImportacao"]').click();
  assert.match(d.querySelector('main').textContent, /Informe a unidade/);
  assert.equal(app.estado.torres[0].cargas.ort.compressao.length, 0);
  muda(w, d.querySelector('select[data-acao-change="unidadeConf"]'), 'tf');
  muda(w, d.querySelector('select[data-acao-change="tipoArquivo"]'), 'vento');
  d.querySelector('[data-acao="confirmarImportacao"]').click();
  assert.equal(app.estado.torres[0].cargas.ort.compressao[0].vertical_kgf, 20500);
});

test('importação: escolher vento ou sem vento para o arquivo, sem coluna Descrição', async () => {
  const { w, app, d } = await abrirPagina();
  const imp = w.F2.importacao;
  app.importacaoLinhas = imp.lerArquivo('c.csv', 'Unidade;kgf\nTorre;Hipótese;Tipo;V;T;L\nTorre 1;E1;Compressão;100;1;1\nTorre 1;T1;Tração;50;1;1\n');
  app.conferencia = imp.interpretar(app.importacaoLinhas, {});
  app.etapa = 'cargas'; app.render();
  const main = () => d.querySelector('main');
  assert.doesNotMatch(main().querySelector('.destaque').textContent, /Descrição|Origem/);
  d.querySelector('[data-acao="confirmarImportacao"]').click();
  assert.match(main().textContent, /vento ou sem vento/);
  assert.equal(app.estado.torres[0].cargas.ort.compressao.length, 0);
  muda(w, d.querySelector('select[data-acao-change="tipoArquivo"]'), 'construcao');
  d.querySelector('[data-acao="confirmarImportacao"]').click();
  const C = app.estado.torres[0].cargas.ort;
  assert.equal(C.compressao.concat(C.tracao).map(h => h.tipo_carga).join(), 'construcao,construcao');
  assert.doesNotMatch(main().textContent, /Descrição/);          // tabela de hipóteses sem a coluna
  assert.equal(app.tipoArquivo, '');
});

test('aba Linhas e torres: lista tudo, cria e seleciona', async () => {
  const { app, d } = await abrirPagina();
  d.querySelector('nav.menu [data-etapa="linhas"]').click();
  const main = () => d.querySelector('main');
  assert.match(main().textContent, /LT 1/);
  assert.match(main().textContent, /Torre 1/);
  d.querySelector('[data-acao="novaLinha"]').click();
  assert.equal(app.estado.linhas.length, 2);
  const l2 = app.estado.linhas[1].id;
  d.querySelector(`[data-acao="novaTorreNaLinha"][data-linha="${l2}"]`).click();
  d.querySelector(`[data-acao="novaTorreNaLinha"][data-linha="${l2}"]`).click();
  const daL2 = app.estado.torres.filter(t => t.linhaId === l2);
  assert.equal(daL2.length, 2);
  assert.equal(app.etapa, 'linhas', 'continua na aba para ver todas');
  for (const t of app.estado.torres) assert.match(main().textContent, new RegExp(t.nome));
  d.querySelector(`[data-acao="abrirTorre"][data-torre="${app.estado.torres[0].id}"]`).click();
  assert.equal(app.torreId, app.estado.torres[0].id);
  assert.equal(app.etapa, 'torre');
});

test('aba Torre mostra o E calculado em pt-BR', async () => {
  const { app, d } = await abrirPagina();
  Object.assign(app.estado.torres[0].stub, { altura_vertical_mm: 736.4, secante_beta_real: 1.0088 });
  app.etapa = 'torre'; app.render();
  const txt = d.querySelector('main').textContent;
  assert.match(txt, /Calculado pelo programa/);
  assert.match(txt, /E real[\s\S]*97,91/);
  assert.match(txt, /Inclinação[\s\S]*13,295/);
});

test('aba Torre: E digitado aparece junto com o calculado', async () => {
  const { app, d } = await abrirPagina();
  Object.assign(app.estado.torres[0].stub, { altura_vertical_mm: 736.4, secante_beta_real: 1.0088, e_real_mm: 120 });
  app.etapa = 'torre'; app.render();
  assert.match(d.querySelector('main').textContent, /digitado 120,00 · calculado 97,91/);
});

test('aba Torre: mudar a secante refaz só o quadro do E', async () => {
  const { w, app, d } = await abrirPagina();
  app.etapa = 'torre'; app.render();
  const campo = d.querySelector('input[data-path="torres.0.stub.altura_real_mm"]');
  muda(w, d.querySelector('input[data-path="torres.0.stub.secante_beta_real"]'), '1,0088');
  assert.ok(campo.isConnected, 'os campos não foram redesenhados');
  assert.match(d.querySelector('#quadro-stub').textContent, /97,91/);
});
