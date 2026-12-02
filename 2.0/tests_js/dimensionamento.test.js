const test = require('node:test');
const assert = require('node:assert/strict');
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
