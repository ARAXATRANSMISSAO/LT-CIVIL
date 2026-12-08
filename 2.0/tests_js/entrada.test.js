const test = require('node:test');
const assert = require('node:assert/strict');
const { embutidos, caso } = require('./pyodide_util.js');

globalThis.F2_EMBUTIDOS = embutidos();
const estadoMod = require('../app/estado.js');
const { montar } = require('../app/entrada.js');

const FT = { tubulao_sem_base: 'tsb', tubulao_com_base: 'tcb', sapata: 'sap' };

// Monta um projeto 2.0 equivalente a um caso sintético do 1A (o caminho inverso do que montar() faz).
function estadoDeCaso(c) {
  const e = estadoMod.padrao();
  const ft = FT[c.tipo];
  const t = e.torres[0];
  t.nome = c.nome_torre;
  t.stub = JSON.parse(JSON.stringify(c.stub));
  const hip = h => Object.assign({ descricao: '', tipo_carga: 'vento' }, h);
  t.cargas.ort = { compressao: c.cargas_compressao.map(hip), tracao: c.cargas_tracao.map(hip) };
  if (ft === 'sap') {
    e.padrao.materiais.gamma_concreto_demais = c.materiais.gamma_c;
    e.tipificacoes[0].solos = c.solos.map(s => ({ nome: s.nome, gamma_kgf_m3: s.gamma, phi_graus: s.phi, coesao_kgf_m2: s.coesao,
                                                  aderencia_kgf_cm2: 0.2, submerso: false }));
  } else {
    e.padrao.materiais.gamma_concreto_tubulao = c.materiais.gamma_concreto;
    e.tipificacoes[0].solos = c.solos.map(s => { const x = Object.assign({}, s); delete x.ordem; return x; });
  }
  e.fund[t.id] = { tp1: {} };
  for (const s of c.solos) {
    let item;
    if (ft === 'sap') {
      item = Object.assign(estadoMod.itemSolo({ min: s.gmin, max: s.gmax }), { adotado: 'sap',
               sap: { sigma_adm: s.sigma_adm, solo_cimento: s.solo_cimento, gamma_sc: s.gamma_sc, gmin: s.gmin, gmax: s.gmax,
                      barra_base_mm: s.barra_base_mm, barra_fuste_mm: s.barra_fuste_mm, barras_extra_base: s.barras_extra_base } });
      item.tipos.sap = { modo: 'verificar', geometria: { A: s.A, a: s.a, La: s.La, Lb: s.Lb, Lf: s.Lf }, adotada: null, escolhaManual: false };
    } else {
      const g = c.geometrias[s.nome];
      item = Object.assign(estadoMod.itemSolo({ min: g.afloramento_min_m, max: g.afloramento_max_m }), { adotado: ft });
      item.tipos[ft] = { modo: 'verificar', geometria: JSON.parse(JSON.stringify(g)), adotada: null, escolhaManual: false };
    }
    e.fund[t.id].tp1[s.nome] = item;
  }
  return e;
}

function esperadoDe(c) {
  const x = JSON.parse(JSON.stringify(c));
  for (const k of ['cargas_compressao', 'cargas_tracao']) x[k] = x[k].map(h => Object.assign({ descricao: '', tipo_carga: 'vento' }, h));
  return x;
}

for (const nome of ['tubulao_sem_base_1', 'tubulao_com_base_1', 'sapata_1']) {
  test(`modo verificar reproduz a entrada do caso ${nome}`, () => {
    const c = caso(nome);
    const { entrada, erros } = montar(estadoDeCaso(c), 't1', 'tp1', { modo: 'verificar', tipo: FT[c.tipo] });
    assert.deepEqual(erros, []);
    const esperado = esperadoDe(c);
    for (const k of Object.keys(esperado)) assert.deepEqual(entrada[k], esperado[k], `${nome}.${k}`);
  });
}

test('modo dimensionar não envia D nem L e manda a grade do padrão', () => {
  const c = caso('tubulao_sem_base_1');
  const e = estadoDeCaso(c);
  for (const s of Object.values(e.fund.t1.tp1)) s.tipos.tsb.modo = 'dimensionar';
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'dimensionar', tipo: 'tsb' });
  assert.deepEqual(entrada.geometrias.I, { afloramento_min_m: 0.3, afloramento_max_m: 1.5 });
  assert.deepEqual(entrada.grade, e.padrao.grade);
  assert.deepEqual(entrada.solos_dimensionar, ['I', 'II', 'III']);
});

test('tipo_carga null bloqueia', () => {
  const e = estadoDeCaso(caso('sapata_1'));
  e.torres[0].cargas.ort.compressao[1].tipo_carga = null;
  const { erros } = montar(e, 't1', 'tp1', { modo: 'verificar', tipo: 'sap' });
  assert.equal(erros.length, 1);
  assert.match(erros[0], /tipo de carga/i);
  assert.match(erros[0], /2/);
});

test('sem tração monta sem erro; sem compressão é erro', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  e.torres[0].cargas.ort.tracao = [];
  assert.deepEqual(montar(e, 't1', 'tp1', { modo: 'verificar', tipo: 'tsb' }).erros, []);
  e.torres[0].cargas.ort.compressao = [];
  assert.match(montar(e, 't1', 'tp1', { modo: 'verificar', tipo: 'tsb' }).erros[0], /compressão/i);
});

test('verificar usa a adotada quando o solo foi dimensionado', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  const s = e.fund.t1.tp1.II.tipos.tsb;
  s.modo = 'dimensionar';
  s.adotada = { geometria: { diametro_m: 1.2, comprimento_enterrado_m: 4.5, afloramento_min_m: 0.3, afloramento_max_m: 1.5 } };
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'verificar', tipo: 'tsb' });
  assert.equal(entrada.geometrias.II.diametro_m, 1.2);
});

test('geometria digitada na tela recebe G mín/G máx do solo e os padrões do tubulão com base', () => {
  const e = estadoDeCaso(caso('tubulao_com_base_1'));
  const s = e.fund.t1.tp1.I.tipos.tcb;
  s.geometria = { diametro_m: 1, diametro_base_m: 2.5, comprimento_enterrado_m: 5 };   // só o que a tela pede
  e.fund.t1.tp1.I.afl = { min: 0.4, max: 1.6 };
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'verificar', tipo: 'tcb' });
  assert.deepEqual(entrada.geometrias.I, { diametro_m: 1, diametro_base_m: 2.5, comprimento_enterrado_m: 5,
    afloramento_min_m: 0.4, afloramento_max_m: 1.6, altura_rodape_m: 0.2, angulo_base_graus: 60, profundidade_tensao_admissivel: 'fuste' });
  assert.deepEqual(entrada.afloramentos_cm.I.slice(0, 2), [40, 50]);
});

test('os três tipos montam para o mesmo solo (sem escolha de fundação no solo)', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  for (const tipo of ['tsb', 'tcb', 'sap']) {
    const { entrada, erros } = montar(e, 't1', 'tp1', { modo: 'dimensionar', tipo });
    if (tipo === 'tsb') { assert.match(erros[0], /Nenhum solo/); continue; }   // tsb está em verificar
    assert.deepEqual(erros, [], tipo);
    assert.deepEqual(entrada.solos_dimensionar, ['I', 'II', 'III'], tipo);
  }
});

test('solo novo sem item no estado: sapata monta com os padrões da v1', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  delete e.fund.t1.tp1.III;
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'dimensionar', tipo: 'sap' });
  const s = entrada.solos.find(x => x.nome === 'III');
  assert.deepEqual([s.sigma_adm, s.solo_cimento, s.gamma_sc, s.gmin, s.gmax, s.barra_base_mm, s.barra_fuste_mm, s.barras_extra_base],
                   [2, 'Não', 1800, 0.3, 1.5, 12.5, 16, 0]);
});

test('apenasAdotados restringe aos solos com aquele tipo adotado', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  e.fund.t1.tp1.II.adotado = 'tcb';
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'verificar', tipo: 'tsb', apenasAdotados: true });
  assert.deepEqual(entrada.solos.map(s => s.nome), ['I', 'III']);
});

test('sapata usa o G mín/G máx digitado na aba Solos (o mesmo dos tubulões)', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  const it = e.fund.t1.tp1.I;
  it.afl = { min: 0.4, max: 1.8 };
  it.sap.gmin = 0.3; it.sap.gmax = 1.5;          // valor antigo, copiado na criação do item
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'dimensionar', tipo: 'sap' });
  const s = entrada.solos.find(x => x.nome === 'I');
  assert.deepEqual([s.gmin, s.gmax], [0.4, 1.8]);
});

test('autores escolhidos vão para a entrada do motor', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  e.fund.t1.tp1.I.tipos.tsb.autores = { compressao: 'terzaghi' };
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'verificar', tipo: 'tsb' });
  // os solos do caso são digitados (modo verificar)
  assert.deepEqual(JSON.parse(JSON.stringify(entrada.autores)), { I: { compressao: 'terzaghi' } });
});

test('sem escolhas de autor não há campo autores na entrada', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'dimensionar', tipo: 'tsb' });
  assert.equal('autores' in entrada, false);
});

test('estrutura estaiada não monta entrada', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  e.torres[0].tipoEstrutura = 'estaiada';
  const { entrada, erros } = montar(e, 't1', 'tp1', { modo: 'dimensionar', tipo: 'tsb' });
  assert.equal(entrada, null);
  assert.ok(erros.includes('Estrutura estaiada: dimensionamento a implementar.'));
});

test('classe e coeficiente de reação do solo vão para o motor dos tubulões (só quando informados)', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  e.tipificacoes[0].solos[0].classe_solo = 'areia_fofa';
  e.tipificacoes[0].solos[0].coef_reacao_mn_m3 = 3.5;
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'verificar', tipo: 'tsb' });
  assert.equal(entrada.solos[0].classe_solo, 'areia_fofa');
  assert.equal(entrada.solos[0].coef_reacao_mn_m3, 3.5);
  assert.equal('classe_solo' in entrada.solos[1], false);
});
