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

test('etapasConcluidas: série só com todas as hipóteses classificadas', () => {
  const e = estadoMod.padrao();
  const t = e.torres[0];
  t.cargas.ort.compressao = [{ hipotese: 'H1', descricao: '', tipo_carga: null, vertical_kgf: 1, transversal_kgf: 0, longitudinal_kgf: 0 }];
  assert.equal(tela.etapasConcluidas(e, 't1').serie, false);
  t.cargas.ort.compressao[0].tipo_carga = 'vento';
  assert.equal(tela.etapasConcluidas(e, 't1').serie, true);
});

test('página carrega no navegador simulado: menu C1 sem logo e etapas', async () => {
  const raiz = path.join(__dirname, '..');
  const html = fs.readFileSync(path.join(raiz, 'index.html'), 'utf8');
  const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'file:///C:/fundacoes/2.0/index.html', pretendToBeVisual: true });
  const w = dom.window;
  const srcs = [...w.document.querySelectorAll('script[src]')].map(s => s.getAttribute('src'));
  assert.deepEqual(srcs.slice(-16), ['app/embutidos.js', 'app/formato.js', 'app/stub.js', 'app/motor.js', 'app/estado.js', 'app/tipos.js', 'app/importacao.js',
    'app/entrada.js', 'app/figuras.js', 'app/relatorio20.js', 'app/saidas.js', 'app/tabelas.js', 'app/dimensionamento.js', 'app/tipificacao.js', 'app/tela.js', 'app/iniciar.js']);
  for (const src of srcs) {
    if (src.startsWith('../modelo/docx')) continue;    // biblioteca grande, só usada no Word
    w.eval(fs.readFileSync(path.join(raiz, src), 'utf8'));
  }
  await new Promise(r => setTimeout(r, 50));
  const menu = w.document.querySelector('nav.menu');
  assert.ok(menu, 'menu lateral');
  const itens = [...menu.querySelectorAll('[data-etapa] .rot')].map(b => b.textContent.replace('✓', '').trim());
  assert.deepEqual(itens, ['Série de estruturas', 'Solos típicos', 'Materiais', 'Dimensionamento', 'Tipificação', 'Quantitativos e esquemas']);
  assert.equal(menu.querySelector('img'), null);
  assert.doesNotMatch(menu.textContent, /Fundações 2\.0/);
  menu.querySelector('[data-etapa="serie"]').click();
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

test('importar CSV, dimensionar os três tipos com o Python e adotar um', { timeout: 900000 }, async () => {
  const { w, app, d } = await abrirPagina();
  const imp = w.F2.importacao;
  const csv = 'Unidade;kgf\nTorre;Hipótese;Tipo;V;T;L\n' +
    'Torre 1;E4 2;Compressão;20500;1800;2740\nTorre 1;A4 12.2;Compressão;20480;3160;1380\n' +
    'Torre 1;E6 2R;Tração;16170;2730;960\n';
  app.conferencia = imp.interpretar(imp.lerArquivo('c.csv', csv), {});
  app.etapa = 'serie'; app.render();
  muda(w, d.querySelector('select[data-acao-change="tipoArquivo"]'), 'vento');
  d.querySelector('[data-acao="confirmarImportacao"]').click();
  assert.equal(app.estado.torres[0].cargas.ort.compressao.length, 2);

  d.querySelector('nav.menu [data-etapa="solos"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  const tId = app.estado.torres[0].id;
  d.querySelector('nav.menu [data-etapa="dimensionamento"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  const txt = d.querySelector('main').textContent;
  assert.equal(app.erro, null, app.erro);
  for (const t of ['Tubulão sem base', 'Tubulão com base', 'Sapata', 'Tombamento', 'Arrancamento', 'Deslizamento']) assert.match(txt, new RegExp(t));
  assert.match(txt, /\d,\d{2}/);
  const S1 = app.estado.fund[tId].tp1.S1;
  assert.equal(S1.adotado, null, 'o programa não escolhe o tipo');
  assert.ok(S1.tipos.tsb.adotada && S1.tipos.tsb.adotada.verificacao.verificacoes.tombamento, 'tsb dimensionado e gravado com as verificações');
  d.querySelector('[data-acao="adotarTipo"][data-solo="S1"][data-tipo="tsb"]').click();
  assert.equal(app.estado.fund[tId].tp1.S1.adotado, 'tsb');
  assert.match(d.querySelector('main').textContent, /Adotado/);
  assert.equal(w.F2.tela.etapasConcluidas(app.estado, tId).dimensionamento, true);
});

// ---------------------------------------------------------------- correções da revisão final
const calculandoAlgo = app => Object.values(app.resultados).some(porSolo =>
  Object.values(porSolo || {}).some(r => (r.alternativas || []).some(a => a.calculando)));
async function esperarFim(app) {
  for (let i = 0; i < 3000 && (app.rodando || calculandoAlgo(app)); i++) {
    await new Promise(r => setTimeout(r, 100));
  }
}

function prepararCargas(app) {
  const T = app.estado.torres[0];
  T.cargas.ort.compressao = [{ hipotese: 'C1', descricao: '', tipo_carga: 'vento', vertical_kgf: 20500, transversal_kgf: 1800, longitudinal_kgf: 2740 }];
  T.cargas.ort.tracao = [{ hipotese: 'T1', descricao: '', tipo_carga: 'vento', vertical_kgf: 16170, transversal_kgf: 2730, longitudinal_kgf: 960 }];
}

test('dois solos, três tipos: todas as alternativas completam', { timeout: 900000 }, async () => {
  const { app, d } = await abrirPagina();
  prepararCargas(app);
  d.querySelector('nav.menu [data-etapa="solos"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  const tId = app.estado.torres[0].id;
  assert.ok(app.estado.fund[tId].tp1.S2.sap.sigma_adm > 0, 'solo novo já tem os parâmetros da sapata');
  d.querySelector('nav.menu [data-etapa="dimensionamento"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  assert.equal(app.erro, null, app.erro);
  for (const tipo of ['tsb', 'tcb', 'sap']) {
    for (const [solo, r] of Object.entries(app.resultados[tipo] || {})) {
      for (const a of r.alternativas || []) assert.ok(a.verificacao.linha || a.verificacao.atende === false, `${tipo} ${solo}: alternativa ficou só na geotecnia`);
    }
  }
  assert.ok(Object.keys(app.resultados.tsb).length && Object.keys(app.resultados.sap).length);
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
  d.querySelector('nav.menu [data-etapa="dimensionamento"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  app.torreId = 't2'; app.resultados = {}; app.render();          // usuário trocou de torre
  soltar();
  await esperarFim(app);
  assert.deepEqual(JSON.parse(JSON.stringify(app.estado.fund[t1].tp1.S1.tipos.tsb.adotada.geometria)), geo, 'resultado gravado na torre de origem');
  assert.equal((app.resultados.tsb || {}).S1, undefined, 'não aparece na torre atual');
});

test('resultado antigo some quando o novo cálculo não traz o solo', async () => {
  const { app, d } = await abrirPagina();
  prepararCargas(app);
  d.querySelector('nav.menu [data-etapa="solos"]').click();
  d.querySelector('[data-acao="novoSolo"]').click();
  const tId = app.estado.torres[0].id;
  app.estado.fund[tId].tp1.S1.tipos.tsb.adotada = { geometria: { diametro_m: 9 } };
  app.resultados.tsb = { S1: { adotada: { geometria: { diametro_m: 9 }, verificacao: {} }, alternativas: [] } };
  app.motor = { chamar: async () => ({ solos: {}, transpasse: null, erros: { S1: 'ValueError: algo' } }) };
  app.motorPronto = Promise.resolve();
  d.querySelector('nav.menu [data-etapa="dimensionamento"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  assert.equal(app.estado.fund[tId].tp1.S1.tipos.tsb.adotada, null);
  assert.equal(app.resultados.tsb.S1, undefined);
  assert.match(d.querySelector('main').textContent, /erro — ValueError: algo/);   // o erro aparece na coluna do tipo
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
  d.querySelector('nav.menu [data-etapa="dimensionamento"]').click();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  assert.match(app.erro || '', /rede/);
  assert.equal(app.rodando, false);
});

test('editar um campo não redesenha a tela (o cursor não se perde)', async () => {
  const { w, d } = await abrirPagina();
  d.querySelector('nav.menu [data-etapa="serie"]').click();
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
  app.etapa = 'serie'; app.render();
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
  app.etapa = 'serie'; app.render();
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

test('aba Série: lista as estruturas do empreendimento, cria e seleciona', async () => {
  const { app, d } = await abrirPagina();
  d.querySelector('nav.menu [data-etapa="serie"]').click();
  const main = () => d.querySelector('main');
  assert.match(main().textContent, /LT 1/);
  assert.match(main().textContent, /Torre 1/);
  d.querySelector('[data-acao="novaLinha"]').click();
  assert.equal(app.estado.linhas.length, 2);
  const l2 = app.estado.linhas[1].id;
  app.estado.torres[0].linhaId = l2; app.render();        // a série mostra o empreendimento da estrutura atual
  d.querySelector(`[data-acao="novaTorreNaLinha"][data-linha="${l2}"]`).click();
  d.querySelector(`[data-acao="novaTorreNaLinha"][data-linha="${l2}"]`).click();
  const daL2 = app.estado.torres.filter(t => t.linhaId === l2);
  assert.equal(daL2.length, 3);
  assert.equal(app.etapa, 'serie', 'continua na aba para ver todas');
  for (const t of daL2) assert.match(main().textContent, new RegExp(t.nome));
  d.querySelector(`[data-acao="abrirTorre"][data-torre="${app.estado.torres[0].id}"]`).click();
  assert.equal(app.torreId, app.estado.torres[0].id);
  assert.equal(app.etapa, 'serie');
});

test('aba Série (estrutura) mostra o E calculado em pt-BR', async () => {
  const { app, d } = await abrirPagina();
  Object.assign(app.estado.torres[0].stub, { altura_vertical_mm: 736.4, secante_beta_real: 1.0088 });
  app.etapa = 'serie'; app.render();
  const txt = d.querySelector('main').textContent;
  assert.match(txt, /Calculado pelo programa/);
  assert.match(txt, /E real[\s\S]*97,91/);
  assert.match(txt, /Inclinação[\s\S]*13,295/);
});

test('aba Série (estrutura): E digitado aparece junto com o calculado', async () => {
  const { app, d } = await abrirPagina();
  Object.assign(app.estado.torres[0].stub, { altura_vertical_mm: 736.4, secante_beta_real: 1.0088, e_real_mm: 120 });
  app.etapa = 'serie'; app.render();
  assert.match(d.querySelector('main').textContent, /digitado 120,00 · calculado 97,91/);
});

test('aba Série (estrutura): mudar a secante refaz só o quadro do E', async () => {
  const { w, app, d } = await abrirPagina();
  app.etapa = 'serie'; app.render();
  const campo = d.querySelector('input[data-path="torres.0.stub.altura_real_mm"]');
  muda(w, d.querySelector('input[data-path="torres.0.stub.secante_beta_real"]'), '1,0088');
  assert.ok(campo.isConnected, 'os campos não foram redesenhados');
  assert.match(d.querySelector('#quadro-stub').textContent, /97,91/);
});

test('Solos não tem mais escolha de fundação nem modo', async () => {
  const { app, d } = await abrirPagina();
  app.estado.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  app.etapa = 'solos'; app.render();
  assert.equal(d.querySelector('select[data-path$=".tipo"]'), null);
  assert.equal(d.querySelector('select[data-path$=".modo"]'), null);
  assert.ok(d.querySelector('input[data-path$=".sap.sigma_adm"]'));
  assert.ok(d.querySelector('input[data-path$=".afl.min"]'));
});

test('um tipo que dá erro num solo não esconde os outros', async () => {
  const { app, d } = await abrirPagina();
  prepararCargas(app);
  app.estado.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  const geo = { diametro_m: 1, comprimento_enterrado_m: 4, afloramento_min_m: 0.3, afloramento_max_m: 1.5 };
  const v = { atende: true, governa: { verificacao: 'tombamento', fs: 1.2 }, volume_concreto_m3: 3, profundidade_m: 4,
              verificacoes: { tombamento: { fs: 1.2, hipotese: 'C1', atende: true } } };
  app.motor = { chamar: async (f, args) => {
    if (f !== 'dimensionar') return v;
    if (args[0].tipo === 'sapata') return { solos: {}, transpasse: null, erros: { I: 'NaoAtende: fora da tabela' } };
    return { solos: { I: { adotada: { geometria: geo, verificacao: v }, alternativas: [], motivo: null } }, transpasse: null, erros: {} };
  } };
  app.motorPronto = Promise.resolve();
  app.etapa = 'dimensionamento'; app.render();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  const txt = d.querySelector('main').textContent;
  assert.match(txt, /erro — NaoAtende: fora da tabela/);
  assert.ok(d.querySelector('[data-acao="adotarTipo"][data-tipo="tsb"]'));
  assert.ok(d.querySelector('[data-acao="adotarTipo"][data-tipo="tcb"]'));
  assert.equal(d.querySelector('[data-acao="adotarTipo"][data-tipo="sap"]'), null);
});

test('detalhe: digitado mostra desenho e cálculo executado na tela', { timeout: 600000 }, async () => {
  const { w, app, d } = await abrirPagina();
  prepararCargas(app);
  app.estado.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  const tId = app.estado.torres[0].id;
  app.estado.fund[tId] = { tp1: { I: w.F2.estado.itemSolo() } };
  app.etapa = 'dimensionamento'; app.render();
  d.querySelector('[data-acao="detalhe"][data-solo="I"][data-tipo="tsb"]').click();
  assert.match(d.querySelector('main').textContent, /Dimensione ou digite a geometria/);
  muda(w, d.querySelector(`select[data-path="fund.${tId}.tp1.I.tipos.tsb.modo"]`), 'verificar');
  muda(w, d.querySelector(`input[data-path="fund.${tId}.tp1.I.tipos.tsb.geometria.diametro_m"]`), '1');
  muda(w, d.querySelector(`input[data-path="fund.${tId}.tp1.I.tipos.tsb.geometria.comprimento_enterrado_m"]`), '5');
  d.querySelector('[data-acao="verificarDigitado"][data-solo="I"][data-tipo="tsb"]').click();
  for (let i = 0; i < 1200 && !d.querySelector('.figuras svg'); i++) await new Promise(r => setTimeout(r, 100));
  const txt = d.querySelector('main').textContent;
  assert.equal(app.erro, null, app.erro);
  assert.ok(d.querySelector('.figuras svg'), 'corte/planta na tela');
  assert.match(txt, /Verificação ao tombamento/);
  assert.match(txt, /D = 1,00 m/);
  assert.match(d.querySelector('table.comparacao').textContent, /D 1,00 · L 5,00/);   // a comparação usa a verificação do digitado
});

test('detalhe: programado lista as alternativas e o adotar da alternativa não troca o tipo do solo', async () => {
  const { app, d } = await abrirPagina();
  prepararCargas(app);
  app.estado.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  const geo = l => ({ diametro_m: 1, comprimento_enterrado_m: l, afloramento_min_m: 0.3, afloramento_max_m: 1.5 });
  const v = { atende: true, governa: { verificacao: 'tombamento', fs: 1.2 }, volume_concreto_m3: 3, profundidade_m: 4, linha: {},
              verificacoes: { tombamento: { fs: 1.2, hipotese: 'C1', atende: true } } };
  app.motor = { chamar: async (f, args) => {
    if (f === 'dimensionar') return { solos: { I: { adotada: { geometria: geo(4), verificacao: v }, alternativas: [{ geometria: geo(4.5), verificacao: v }], motivo: null } }, transpasse: null, erros: {} };
    if (f === 'verificar') return { solos: ['I'], resultados: {}, erros: { I: 'sem desenho no teste' } };
    return v;
  } };
  app.motorPronto = Promise.resolve();
  app.etapa = 'dimensionamento'; app.render();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  d.querySelector('[data-acao="detalhe"][data-solo="I"][data-tipo="tsb"]').click();
  assert.match(d.querySelector('main').textContent, /Programado/);
  d.querySelector('[data-acao="adotar"][data-solo="I"][data-tipo="tsb"]').click();
  const it = app.estado.fund[app.estado.torres[0].id].tp1.I;
  assert.equal(it.tipos.tsb.adotada.geometria.comprimento_enterrado_m, 4.5);
  assert.equal(it.tipos.tsb.escolhaManual, true);
  assert.equal(it.adotado, null);
});

test('Memória e Desenho sem nenhum solo adotado mostram o aviso', async () => {
  const { app, d } = await abrirPagina();
  for (const etapa of ['quantitativos']) {
    app.etapa = etapa; app.render();
    assert.match(d.querySelector('main').textContent, /Adote um tipo de fundação na aba Dimensionamento/, etapa);
    assert.equal(d.querySelector('[data-acao="previa"]'), null, etapa);
    assert.equal(d.querySelector('[data-acao="dxf"]'), null, etapa);
  }
});

test('Memória mostra um botão por tipo adotado, com os solos', async () => {
  const { w, app, d } = await abrirPagina();
  app.estado.tipificacoes[0].solos = [{ nome: 'I' }, { nome: 'II' }];
  const tId = app.estado.torres[0].id;
  const com = () => { const it = Object.assign(w.F2.estado.itemSolo(), { adotado: 'sap' }); it.tipos.sap.adotada = { geometria: {} }; return it; };
  app.estado.fund[tId] = { tp1: { I: com(), II: com() } };
  app.etapa = 'quantitativos'; app.render();
  const b = [...d.querySelectorAll('[data-acao="previa"]')];
  assert.equal(b.length, 1);
  assert.equal(b[0].dataset.tipo, 'sap');
  assert.match(b[0].textContent, /Sapata — solos I, II/);
});

test('Memória avisa o solo adotado sem geometria', async () => {
  const { w, app, d } = await abrirPagina();
  app.estado.tipificacoes[0].solos = [{ nome: 'I' }];
  app.estado.fund[app.estado.torres[0].id] = { tp1: { I: Object.assign(w.F2.estado.itemSolo(), { adotado: 'tsb' }) } };
  app.etapa = 'quantitativos'; app.render();
  assert.match(d.querySelector('main').textContent, /Solo I: Tubulão sem base adotado, mas sem geometria/);
  assert.equal(d.querySelector('[data-acao="previa"]'), null);
  assert.equal(w.F2.tela.etapasConcluidas(app.estado, app.estado.torres[0].id).dimensionamento, false);
});

test('detalhe: resultado antigo que chega depois de uma edição não fica na tela', async () => {
  const { w, app, d } = await abrirPagina();
  prepararCargas(app);
  app.estado.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  const tId = app.estado.torres[0].id;
  const it = w.F2.estado.itemSolo();
  it.tipos.tsb = { modo: 'verificar', geometria: { diametro_m: 1, comprimento_enterrado_m: 5 }, adotada: null, escolhaManual: false };
  app.estado.fund[tId] = { tp1: { I: it } };
  const portoes = [];
  app.motor = { chamar: async (f, args) => {
    if (f !== 'verificar') return { atende: true, verificacoes: {}, governa: {} };
    const D = args[0].geometrias.I.diametro_m;
    await new Promise(r => portoes.push(r));
    return { solos: ['I'], resultados: {}, erros: { I: 'calculado com D=' + D } };
  } };
  app.motorPronto = Promise.resolve();
  app.etapa = 'dimensionamento'; app.render();
  d.querySelector('[data-acao="detalhe"][data-solo="I"][data-tipo="tsb"]').click();
  await new Promise(r => setTimeout(r, 20));
  muda(w, d.querySelector(`input[data-path="fund.${tId}.tp1.I.tipos.tsb.geometria.diametro_m"]`), '1,2');
  app.render();
  await new Promise(r => setTimeout(r, 20));
  assert.equal(portoes.length, 2, "duas cargas do detalhe: antes e depois da edição");
  while (portoes.length) { portoes.pop()(); await new Promise(r => setTimeout(r, 20)); }   // a antiga chega por último
  const txt = d.querySelector('main').textContent;
  assert.match(txt, /calculado com D=1\.2/);
  assert.doesNotMatch(txt, /calculado com D=1\b(?!\.)/);
});

test('alternativas só completam depois das buscas dos três tipos (sem fila atrás de uma busca longa)', async () => {
  const { app, d } = await abrirPagina();
  prepararCargas(app);
  app.estado.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  const geo = { diametro_m: 1, comprimento_enterrado_m: 4, afloramento_min_m: 0.3, afloramento_max_m: 1.5 };
  const v = { atende: true, governa: { verificacao: 'tombamento', fs: 1.2 }, volume_concreto_m3: 3, profundidade_m: 4, linha: {}, verificacoes: {} };
  const ordem = [];
  app.motor = { chamar: async (f, args) => {
    ordem.push(f === 'dimensionar' ? 'dim:' + args[0].tipo : f);
    if (f === 'dimensionar') { await new Promise(r => setTimeout(r, 10));
      return { solos: { I: { adotada: { geometria: geo, verificacao: v }, alternativas: [{ geometria: geo, verificacao: v }], motivo: null } }, transpasse: null, erros: {} }; }
    return v;
  } };
  app.motorPronto = Promise.resolve();
  app.etapa = 'dimensionamento'; app.render();
  d.querySelector('[data-acao="calcular"]').click();
  await esperarFim(app);
  const ultimaBusca = ordem.lastIndexOf('dim:sapata');
  assert.ok(ultimaBusca >= 0);
  assert.equal(ordem.slice(0, ultimaBusca).filter(x => x === 'completar_alternativa').length, 0, ordem.join(' '));
  assert.equal(ordem.filter(x => x === 'completar_alternativa').length, 3);
});

// ---------------------------------------------------------------- abas do fluxograma (2026-12-08)
test('menu tem as seis abas do fluxograma, na ordem', async () => {
  const { d } = await abrirPagina();
  const itens = [...d.querySelectorAll('nav.menu [data-etapa] .rot')].map(b => b.textContent.replace('✓', '').trim());
  assert.deepEqual(itens, ['Série de estruturas', 'Solos típicos', 'Materiais', 'Dimensionamento', 'Tipificação', 'Quantitativos e esquemas']);
});

test('Série mostra empreendimento, tipo de estrutura, stub e cargas', async () => {
  const { app, d } = await abrirPagina();
  app.etapa = 'serie'; app.render();
  const main = d.querySelector('main');
  assert.match(main.textContent, /Empreendimento/);
  assert.ok(main.querySelector('select[data-path="torres.0.tipoEstrutura"]'));
  assert.ok(main.querySelector('#quadro-stub'));
  assert.match(main.textContent, /Importar/);
  assert.ok(main.querySelector('input[data-path="doc.numDoc"]'), 'dados do documento ficam no empreendimento');
});

test('Solos típicos edita G mín por estrutura', async () => {
  const { w, app, d } = await abrirPagina();
  const t2 = w.F2.estado.torreVazia('t2', 'Torre 2');
  app.estado.torres.push(t2);
  app.estado.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  app.etapa = 'solos'; app.render();
  const t1 = app.estado.torres[0].id;
  assert.ok(d.querySelector(`input[data-path="fund.${t1}.tp1.I.afl.min"]`));
  muda(w, d.querySelector('input[data-path="fund.t2.tp1.I.afl.min"]'), '0,5');
  assert.equal(app.estado.fund.t2.tp1.I.afl.min, 0.5);
  assert.notEqual(app.estado.fund[t1].tp1.I.afl.min, 0.5);
});

test('Materiais tem fck travado fora do modo avançado', async () => {
  const { app, d } = await abrirPagina();
  app.etapa = 'materiais'; app.render();
  const fck = d.querySelector('input[data-path="padrao.materiais.fck_mpa"]');
  assert.ok(fck && fck.disabled);
  assert.ok(d.querySelector('input[data-path="padrao.armaduras.bitolas_longitudinais_disponiveis_mm"]'));
});

// ---------------------------------------------------------------- Dimensionamento: estaiada, resumo por solo e troca de autor
const SOLO_I = { nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false };
const verDoisAutores = () => ({ atende: true, volume_concreto_m3: 3, profundidade_m: 4, governa: { verificacao: 'compressao', fs: 1.1, hipotese: 'H2' },
  quantitativos: { linhas: [{ peso_total_kgf: 200, escavacao_m3: 5 }] },
  verificacoes: { compressao: { fs: 1.1, hipotese: 'H2', atende: true, autor: 'aoki', criterio: 'conservador',
    autores: { terzaghi: { fs: 1.4, hipotese: 'H1', atende: true }, aoki: { fs: 1.1, hipotese: 'H2', atende: true } } } } });

test('estaiada mostra aviso e não chama o motor', async () => {
  const { app, d } = await abrirPagina();
  let chamadas = 0;
  app.motor = { chamar: async () => { chamadas++; return {}; } };
  app.estado.tipificacoes[0].solos = [SOLO_I];
  app.estado.torres[0].tipoEstrutura = 'estaiada';
  app.etapa = 'dimensionamento'; app.render();
  assert.match(d.querySelector('main').textContent, /Estrutura estaiada: dimensionamento a implementar\./);
  assert.equal(d.querySelector('[data-acao="calcular"]'), null);
  assert.equal(chamadas, 0);
});

test('resumo por solo mostra tipo adotado e autor que governa', async () => {
  const { w, app, d } = await abrirPagina();
  app.estado.tipificacoes[0].solos = [SOLO_I];
  const it = Object.assign(w.F2.estado.itemSolo(), { adotado: 'tsb' });
  it.tipos.tsb.adotada = { geometria: { diametro_m: 1, comprimento_enterrado_m: 4 },
    verificacao: { atende: true, governa: { verificacao: 'tombamento', fs: 1.2 }, verificacoes: { tombamento: { fs: 1.2, hipotese: 'E4', atende: true, autor: 'broms', criterio: 'conservador', autores: { broms: { fs: 1.2, atende: true } } } } } };
  app.estado.fund[app.estado.torres[0].id] = { tp1: { I: it } };
  app.etapa = 'dimensionamento'; app.render();
  const tab = d.querySelector('table.resumo-solos');
  assert.ok(tab);
  assert.match(tab.textContent, /Tubulão sem base/);
  assert.match(tab.textContent, /Tombamento[\s\S]*Broms/);
});

async function comDoisAutores() {
  const ctx = await abrirPagina();
  const { app } = ctx;
  app.estado.tipificacoes[0].solos = [SOLO_I];
  const tId = app.estado.torres[0].id;
  const it = ctx.w.F2.estado.itemSolo();
  it.tipos.tsb.adotada = { geometria: { diametro_m: 1, comprimento_enterrado_m: 4 }, verificacao: verDoisAutores() };
  app.estado.fund[tId] = { tp1: { I: it } };
  app.resultados = { tsb: { I: { adotada: { geometria: { diametro_m: 1, comprimento_enterrado_m: 4 }, verificacao: verDoisAutores() }, alternativas: [], motivo: null } } };
  app.etapa = 'dimensionamento'; app.render();
  return Object.assign(ctx, { it });
}

test('trocar autor sem motivo não aplica', async () => {
  const { w, d, it } = await comDoisAutores();
  muda(w, d.querySelector('select[data-acao-change="trocarAutor"][data-tipo="tsb"][data-esforco="compressao"]'), 'terzaghi');
  const motivo = d.querySelector('input[data-campo="motivoAutor"]');
  assert.ok(motivo);
  motivo.value = '   ';
  d.querySelector('[data-acao="confirmarAutor"]').click();
  assert.equal(JSON.stringify(it.tipos.tsb.autores), '{}');
  assert.ok(d.querySelector('input[data-campo="motivoAutor"]').classList.contains('invalido'));
});

test('trocar autor com motivo grava e pede recálculo', async () => {
  const { w, d, it } = await comDoisAutores();
  muda(w, d.querySelector('select[data-acao-change="trocarAutor"][data-tipo="tsb"][data-esforco="compressao"]'), 'terzaghi');
  d.querySelector('input[data-campo="motivoAutor"]').value = 'ensaio local';
  d.querySelector('[data-acao="confirmarAutor"]').click();
  assert.equal(it.tipos.tsb.autores.compressao, 'terzaghi');
  assert.equal(it.tipos.tsb.autoresMotivo.compressao, 'ensaio local');
  assert.equal(it.tipos.tsb.adotada, null);
  assert.match(d.querySelector('main').textContent, /Autor trocado: recalcule o solo I\./);
});

// ---------------------------------------------------------------- Tipificação e Quantitativos
function estadoComAdotado(w, app, tipo = 'tsb') {
  app.estado.tipificacoes[0].solos = [SOLO_I, Object.assign({}, SOLO_I, { nome: 'II' })];
  const tId = app.estado.torres[0].id;
  const I = Object.assign(w.F2.estado.itemSolo({ min: 0.3, max: 1.5 }), { adotado: tipo });
  I.tipos[tipo].adotada = { geometria: tipo === 'sap' ? { A: 2, a: 0.8, La: 0.4, Lb: 0.2, Lf: 2 } : { diametro_m: 1, comprimento_enterrado_m: 4 },
    verificacao: { atende: true, volume_concreto_m3: 3, profundidade_m: 4, quantitativos: { linhas: [{ peso_total_kgf: 200, escavacao_m3: 5 }] },
                   linha_resumo: tipo === 'sap' ? { escavacao_m3: 5 } : null } };
  app.estado.fund[tId] = { tp1: { I } };
  return tId;
}
const linhaColada = (estr, solo) => ['T01', estr, '30', ...['A', 'B', 'C', 'D'].flatMap(() => ['Conjunto 1', solo, '1'])].join('\t');

test('Tipificação: colar acrescenta torres e mostra problemas', async () => {
  const { w, app, d } = await abrirPagina();
  estadoComAdotado(w, app);
  app.etapa = 'tipificacao'; app.render();
  d.querySelector('textarea[data-campo="colarTipificacao"]').value = linhaColada('Torre 1', 'I') + '\n' + linhaColada('X', 'I');
  d.querySelector('[data-acao="colarTipificacao"]').click();
  assert.equal(app.estado.linhas[0].torresLinha.length, 2);
  assert.match(d.querySelector('main').textContent, /estrutura "X"/);
  assert.equal(d.querySelectorAll('table.tipificacao tbody tr').length, 2);
});

test('Tipificação mostra a fundação adotada de cada pé', async () => {
  const { w, app, d } = await abrirPagina();
  const tId = estadoComAdotado(w, app, 'sap');
  app.estado.linhas[0].torresLinha = [{ id: 'x', nome: 'T01', estruturaId: tId, altura_m: 30,
    pes: { A: { tipId: 'tp1', solo: 'I', afl_m: 1 }, B: { tipId: 'tp1', solo: 'I', afl_m: 1 }, C: { tipId: 'tp1', solo: 'I', afl_m: 1 }, D: { tipId: 'tp1', solo: 'I', afl_m: 1 } } }];
  app.etapa = 'tipificacao'; app.render();
  assert.match(d.querySelector('table.tipificacao').textContent, /Sapata/);
});

test('Quantitativos soma o total da linha', async () => {
  const { w, app, d } = await abrirPagina();
  const tId = estadoComAdotado(w, app);
  const p = { tipId: 'tp1', solo: 'I', afl_m: 1 };
  app.estado.linhas[0].torresLinha = [{ id: 'x', nome: 'T01', estruturaId: tId, altura_m: 30, pes: { A: p, B: p, C: p, D: p } }];
  app.etapa = 'quantitativos'; app.render();
  const total = [...d.querySelectorAll('section.cartao')].find(s => /Total da linha/.test(s.textContent));
  assert.ok(total);
  assert.match(total.textContent, /12,00/);
  assert.match(total.textContent, /800/);
  assert.doesNotMatch(total.textContent, /pendente/i);
  assert.ok(d.querySelector('[data-acao="esquema"][data-solo="I"][data-tipo="tsb"]'));
});

test('Quantitativos mantém memória e DXF', async () => {
  const { w, app, d } = await abrirPagina();
  estadoComAdotado(w, app);
  app.etapa = 'quantitativos'; app.render();
  assert.ok(d.querySelector('[data-acao="previa"]'));
  assert.ok(d.querySelector('[data-acao="dxf"]'));
});

// ---------------------------------------------------------------- correções da revisão final
test('trocar de estrutura leva o conjunto de solos para um ligado a ela', async () => {
  const { w, app, d } = await abrirPagina();
  app.estado.tipificacoes.push({ id: 'tp2', nome: 'Conjunto 2', solos: [Object.assign({}, SOLO_I, { nome: 'Z9' })] });
  app.estado.tipificacoes[0].solos = [SOLO_I];
  const t2 = Object.assign(w.F2.estado.torreVazia('t2', 'Torre 2'), { tips: ['tp2'] });
  app.estado.torres.push(t2);
  app.etapa = 'dimensionamento'; app.render();
  muda(w, d.querySelector('select[data-acao-change="trocarTorre"]'), 't2');
  assert.equal(app.tipId, 'tp2');
  assert.match(d.querySelector('main').textContent, /Solo Z9/);
});

test('Série: escolher outro empreendimento navega, sem mover a estrutura', async () => {
  const { w, app, d } = await abrirPagina();
  app.estado.linhas.push({ id: 'l2', nome: 'LT Dois', torresLinha: [] });
  app.etapa = 'serie'; app.render();
  muda(w, d.querySelector('select[data-acao-change="trocarLinha"]'), 'l2');
  assert.equal(app.estado.torres[0].linhaId, 'l1');
  assert.match(d.querySelector('main').textContent, /LT Dois/);
  assert.match(d.querySelector('main').textContent, /Nenhuma estrutura neste empreendimento/);
});

test('Quantitativos: carregar o esquema não recarrega a prévia da memória', async () => {
  const { w, app, d } = await abrirPagina();
  prepararCargas(app);
  estadoComAdotado(w, app);
  let soltar;
  app.motor = { chamar: async () => { await new Promise(r => { soltar = r; }); return { solos: ['I'], resultados: {}, erros: { I: 'sem desenho' } }; } };
  app.preview = { run: { ft: 'tsb' }, html: '<p>memória</p>' };
  app.etapa = 'quantitativos'; app.render();
  d.querySelector('[data-acao="esquema"][data-solo="I"]').click();
  const fr = d.querySelector('iframe.previa');
  assert.ok(fr);
  await new Promise(r => setTimeout(r, 20));
  soltar();
  await new Promise(r => setTimeout(r, 30));
  assert.equal(d.querySelector('iframe.previa'), fr, 'a mesma prévia continua na tela');
  assert.match(d.querySelector('#cartao-esquemas').textContent, /sem desenho/);
});

test('Solos típicos não classifica o solo como arenoso ou argiloso (varia ao longo da linha)', async () => {
  const { app, d } = await abrirPagina();
  app.estado.tipificacoes[0].solos = [SOLO_I];
  app.etapa = 'solos'; app.render();
  assert.equal(d.querySelector('[data-path$=".classe_solo"]'), null);
  assert.equal(d.querySelector('[data-path$=".coef_reacao_mn_m3"]'), null);
});

test('visual da primeira versão: marca no menu, contagens e tipos de fundação no Dimensionamento', async () => {
  const { w, app, d } = await abrirPagina();
  app.estado.tipificacoes[0].solos = [SOLO_I];
  app.estado.fund[app.estado.torres[0].id] = { tp1: { I: Object.assign(w.F2.estado.itemSolo(), { adotado: 'sap' }) } };
  app.etapa = 'dimensionamento'; app.render();
  assert.match(d.querySelector('nav.menu .marca').textContent, /LT · FUNDAÇÕES/);
  assert.equal(d.querySelector('nav.menu [data-etapa="solos"] .cont').textContent, '1');
  const tipos = [...d.querySelectorAll('.tipos .tipo')];
  assert.equal(tipos.length, 7);
  assert.match(d.querySelector('.tipo.usado').textContent, /Sapata[\s\S]*adotado em I/);
  assert.equal(d.querySelectorAll('.tipo.futuro').length, 4);
});
