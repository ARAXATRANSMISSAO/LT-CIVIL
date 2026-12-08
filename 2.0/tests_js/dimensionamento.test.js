const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.F2_EMBUTIDOS = require('./pyodide_util.js').embutidos();
require('../app/formato.js');
require('../app/tipos.js');
const D = require('../app/dimensionamento.js');

const ver = (fsArr, atende = true) => ({ atende, profundidade_m: 4.5, volume_concreto_m3: 3.93,
  governa: { verificacao: 'arrancamento', fs: fsArr },
  quantitativos: { n1: 'N1 — 12 Ø 16 mm', n2: 'N2 — Ø 6,3 mm c/15 cm', linhas: [{ peso_total_kgf: 182, escavacao_m3: 3.53 }] },
  verificacoes: { compressao: { fs: 1.8, hipotese: 'E4 2', atende: true }, tombamento: { fs: 1.35, hipotese: 'E4 2', atende: true },
                  arrancamento: { fs: fsArr, hipotese: 'E6 2R', atende } }, linha_resumo: null });

const POR_TIPO = {
  tsb: { verificacao: ver(1.04), geometria: { diametro_m: 1, comprimento_enterrado_m: 4.5 } },
  tcb: { verificacao: ver(0.92, false), geometria: { diametro_m: 0.8, diametro_base_m: 2, comprimento_enterrado_m: 4 },
         motivo: 'Até L = 4,00 m o arrancamento governa (FS 0,92 com D 0,80, Db 2,00 e L 4,00).' },
  sap: { verificacao: null, erro: 'Seção da base fora da tabela kc/ks.' },
};

test('tabela compara os três tipos com FS por esforço, mínimo e hipótese', () => {
  const html = D.tabelaComparativa('I', POR_TIPO, 'tsb');
  assert.match(html, /Tubulão sem base[\s\S]*Tubulão com base[\s\S]*Sapata/);
  assert.match(html, /Tombamento[\s\S]*1,00[\s\S]*1,35[\s\S]*E4 2/);
  assert.match(html, /class="falha"[^>]*>0,92/);
  assert.match(html, /Deslizamento[\s\S]*—/);
  assert.match(html, /12 Ø 16 mm/); assert.match(html, /182/); assert.match(html, /3,53/);
  assert.match(html, /D 1,00 · L 4,50/);
});

test('tipo com erro ou que não atende não derruba a tabela nem pode ser adotado', () => {
  const html = D.tabelaComparativa('I', POR_TIPO, 'tsb');
  assert.match(html, /erro — Seção da base fora da tabela kc\/ks\./);
  assert.match(html, /não atende — Até L = 4,00 m/);
  assert.doesNotMatch(html, /data-acao="adotarTipo"[^>]*data-tipo="tcb"/);
  assert.doesNotMatch(html, /data-acao="adotarTipo"[^>]*data-tipo="sap"/);
});

test('coluna adotada marcada e os outros tipos que atendem oferecem Adotar', () => {
  const html = D.tabelaComparativa('I', POR_TIPO, 'tsb');
  assert.match(html, /Adotado/);
  assert.doesNotMatch(html, /data-acao="adotarTipo"[^>]*data-tipo="tsb"/);
  const outro = D.tabelaComparativa('I', POR_TIPO, null);
  assert.match(outro, /data-acao="adotarTipo" data-solo="I" data-tipo="tsb"/);
  assert.match(outro, /data-acao="detalhe" data-solo="I" data-tipo="sap"/);
});

test('tipo ainda calculando ou não calculado', () => {
  const html = D.tabelaComparativa('II', { tsb: { calculando: true, progresso: 0.4 }, tcb: {}, sap: {} }, null);
  assert.match(html, /calculando… 40 %/);
  assert.match(html, /não calculado/);
});

const comAutor = (v, esf, autores, autor, criterio = 'conservador') => {
  const c = JSON.parse(JSON.stringify(v));
  c.verificacoes[esf] = Object.assign({}, autores[autor], { autor, criterio, autores });
  return c;
};

test('um autor por esforço: sub-linha com o nome e sem troca', () => {
  const v = comAutor(ver(1.04), 'tombamento', { broms: { fs: 1.35, hipotese: 'E4 2', atende: true } }, 'broms');
  const html = D.tabelaComparativa('I', { tsb: { verificacao: v } }, null);
  assert.match(html, /<tr class="autor">[\s\S]*Broms/);
  assert.doesNotMatch(html, /data-acao-change="trocarAutor"/);
});

test('dois autores: seletor de troca e o que vale marcado', () => {
  const v = comAutor(ver(1.04), 'compressao', { terzaghi: { fs: 1.4, hipotese: 'H1', atende: true }, aoki: { fs: 1.1, hipotese: 'H2', atende: true } }, 'aoki');
  const html = D.tabelaComparativa('I', { tsb: { verificacao: v } }, null);
  const sel = html.match(/<select[^>]*data-acao-change="trocarAutor"[^>]*>/g) || [];
  assert.equal(sel.length, 1);
  assert.match(sel[0], /data-esforco="compressao"/); assert.match(sel[0], /data-tipo="tsb"/); assert.match(sel[0], /data-solo="I"/);
  assert.match(html, /class="[^"]*vale[^"]*"[^>]*>[^<]*Aoki|class="[^"]*vale[^"]*"[^>]*>aoki/i);
  assert.match(html, /\(mais conservador\)/);
});

test('Winkler aparece como informativo (deslocamento e momento) e fica fora da troca de autor', () => {
  const autores = { broms: { fs: 1.35, hipotese: 'E4 2', atende: true }, broms_livro: { fs: 1.2, hipotese: 'E4 2', atende: true, caso: 'longa' },
    winkler_arenoso: { fs: null, atende: true, informativo: true, y_topo_mm: 4.2, M_max_kgfm: 8500, z_M_max_m: 1.5 },
    winkler_argiloso: { fs: null, atende: true, informativo: true, y_topo_mm: 2.1, M_max_kgfm: 7000, z_M_max_m: 1.0 } };
  const v = comAutor(ver(1.04), 'tombamento', autores, 'broms_livro');
  const html = D.tabelaComparativa('I', { tsb: { verificacao: v } }, null);
  assert.match(html, /Winkler, solo arenoso[^<]*: y topo 4,20 mm · Mmáx 8\.500 kgf·m \(z = 1,50 m\)/);
  assert.match(html, /Winkler, solo argiloso[^<]*: y topo 2,10 mm/);
  assert.match(html, /Broms \(Velloso e Lopes\)[^<]*1,20[\s\S]*estaca longa/);
  const sel = html.match(/<select[^>]*data-esforco="tombamento"[^>]*>[\s\S]*?<\/select>/)[0];
  assert.doesNotMatch(sel, /winkler/);
  assert.match(sel, /broms_livro/);
});
