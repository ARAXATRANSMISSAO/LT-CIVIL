# Fundações 2.0 — Revisão de 02/12 (três tipos por solo, aba Dimensionamento) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Calcular tubulão sem base, tubulão com base e sapata para cada solo. A nova aba Dimensionamento compara os três (FS por esforço, valores-chave, armadura), mostra o detalhe com desenhos e o cálculo executado, e deixa o engenheiro adotar um tipo. A aba Torre mostra E/inclinação/e1 calculados, e a importação de cargas passa a ser por arquivo (vento / sem vento).

**Architecture:** O motor Python não muda: `api.dimensionar`, `api.verificar` e `api.completar_alternativa` já devolvem `verificacoes` por esforço. A mudança fica na tela (JS):
- **Estado:** passa à versão 3. Cada solo guarda `tipos.{tsb,tcb,sap}` e `adotado`.
- **Registro de tipos:** um novo módulo, `app/tipos.js`, descreve cada fundação. Novos tipos (bloco ancorado, viga L) entram por ele.
- **Aba Dimensionamento:** sai de `tela.js` para `app/dimensionamento.js`.
- **Tabelas do cálculo:** `app/tabelas.js` porta as tabelas da v1.

**Tech Stack:**
- JS clássico (scripts com `window.F2.*` + `module.exports`) e Pyodide 0.26.4 num Web Worker;
- testes com `node --test` + jsdom 25 (`npm --prefix 2.0 test`) e pytest para o motor.

**Spec:** `docs/superpowers/specs/2026-11-30-fundacoes-2-0-design.md`, seção 11 (e 6.5 para tipo de carga).

## Global Constraints

- Números na tela sempre em pt-BR via `F2.formato.fmt` (vírgula decimal, ponto de milhar).
- Cores do layout C1 (`#16191b`, `#00b0b0`, `#00756f`, `#eef8f6`, `#f4f6f6`, `#dde3e3`, `#b3261e`); sem logo nem nome "Fundações 2.0".
- Fator de borda da sapata: 1,3 para vento, 1,0 para construção — vem do `tipo_carga` de cada hipótese (sem mudança no motor).
- Arquivos da v1 (`index.html` da raiz, `motor/`, `modelo/`) não são modificados. `2.0/v1_referencia/` é só leitura.
- Nada de `git push`; commits locais na branch `fundacoes-2.0-design`.
- Fixtures só com números (sem nomes de cliente, códigos de documento ou pessoas).
- O programa **não escolhe** o tipo: calcula os três e o engenheiro clica em "Adotar".
- FS exigido: 1,00 para todos os esforços (as cargas já entram majoradas por γf geotécnico/estrutural no motor). A tela mostra o FS obtido, o mínimo 1,00 e a hipótese que governa.
- Ordem fixa das linhas de esforço: compressão, tombamento, arrancamento, deslizamento, punção, rigidez, N1, N2, Vsw, base.
- Depois de mudar qualquer arquivo de `2.0/motor/`, rodar `python 2.0/ferramentas/embutir.py` (não deve ser necessário neste plano).
- PATH do Node no bash: `export PATH="/c/Users/ana.urnauer/AppData/Local/Programs/node/node-v26.14.0-win-x64:$PATH"`.

## Review Focus

1. Um projeto salvo antes desta revisão (estado versão 2, com um `tipo` por solo) tem que abrir com a geometria digitada e a adotada preservadas no tipo certo, e com esse tipo já marcado como adotado (teste na Task 1).
2. Num solo em que um tipo dá erro ou não atende (ex.: sapata fora da tabela), a comparação continua mostrando os outros tipos. A coluna com problema mostra o motivo em vez de quebrar a tabela (teste na Task 6).
3. Ao importar um segundo arquivo, uma hipótese com o mesmo nome noutro lado (compressão × tração) é outra hipótese: só atualiza quando nome **e** lado coincidem (teste na Task 5).
4. Um solo novo, criado sem os parâmetros de sapata, ainda calcula a sapata com os padrões da v1 (σadm 2, solo-cimento "Não", γsc 1800, Ø base 12,5, Ø fuste 16, extras 0). Os tubulões nunca são bloqueados por campo de sapata vazio (teste na Task 1 e na Task 3).
5. A Memória e o Desenho, sem nenhum solo adotado, mostram um aviso ("Adote um tipo de fundação na aba Dimensionamento") em vez de erro ou botão quebrado (teste na Task 8).

---

### Task 1: Estado versão 3 (três tipos por solo) e migração

**Files:**
- Modify: `2.0/app/estado.js`
- Test: `2.0/tests_js/estado.test.js`

**Interfaces:**
- Produces:
  - `itemSolo(afl?: {min,max}) -> ItemSolo`, com o formato
    `{ adotado: null|'tsb'|'tcb'|'sap', afl: {min,max}, sap: {sigma_adm, solo_cimento, gamma_sc, gmin, gmax, barra_base_mm, barra_fuste_mm, barras_extra_base}, tipos: { tsb: ItemTipo, tcb: ItemTipo, sap: ItemTipo } }`.
    Cada `ItemTipo` é `{ modo: 'dimensionar'|'verificar', geometria: object|null, adotada: Adotada|null, escolhaManual: boolean }`.
  - `Adotada = { geometria, verificacao: { atende, governa, verificacoes, volume_concreto_m3, profundidade_m, quantitativos: {n1, n2, linhas}|null, linha_resumo: {N1_txt?, N2_txt?, base_txt?, escavacao_m3?}|null } }`. O estado guarda as verificações completas e os quantitativos (sem `tabelas`), para a comparação sobreviver a salvar e abrir.
  - `migrarV2(estado) -> estado v3`.
  - `padrao().versao === 3`; `serializar` grava `versao: 3`.
  - `abrir` aceita versões 2 e 3, e projetos da v1.
  - `carregarLocal` também passa por `migrarV2`.
  - `api` exporta `itemSolo` e `migrarV2`.
- Defaults de `sap` (padrões da v1, solo III): `{ sigma_adm: 2, solo_cimento: 'Não', gamma_sc: 1800, gmin: afl.min, gmax: afl.max, barra_base_mm: 12.5, barra_fuste_mm: 16, barras_extra_base: 0 }`. `afl` default `{min: 0.3, max: 1.5}`.

- [ ] **Step 1: Escrever os testes que falham**

```js
test('itemSolo traz os três tipos em modo dimensionar e padrões da sapata', () => {
  const it = estadoMod.itemSolo();
  assert.equal(it.adotado, null);
  assert.deepEqual(Object.keys(it.tipos), ['tsb', 'tcb', 'sap']);
  for (const k of ['tsb', 'tcb', 'sap']) assert.deepEqual(it.tipos[k], { modo: 'dimensionar', geometria: null, adotada: null, escolhaManual: false });
  assert.deepEqual(it.sap, { sigma_adm: 2, solo_cimento: 'Não', gamma_sc: 1800, gmin: 0.3, gmax: 1.5, barra_base_mm: 12.5, barra_fuste_mm: 16, barras_extra_base: 0 });
});

test('projeto v2 (um tipo por solo) migra para v3 sem perder geometria nem adotada', () => {
  const e = estadoMod.padrao(); e.versao = 2;
  e.tipificacoes[0].solos = [{ nome: 'I' }, { nome: 'II' }];
  e.fund.t1 = { tp1: {
    I: { tipo: 'tcb', modo: 'verificar', geometria: { diametro_m: 1, diametro_base_m: 2.5, comprimento_enterrado_m: 5 }, adotada: null, escolhaManual: false, sap: null, afl: { min: 0.4, max: 1.6 } },
    II: { tipo: 'sap', modo: 'dimensionar', geometria: null, adotada: { geometria: { A: 3 } }, escolhaManual: true,
          sap: { sigma_adm: 3, solo_cimento: 'Sim', gamma_sc: 1800, gmin: 0.3, gmax: 1.8, barra_base_mm: 12.5, barra_fuste_mm: 16, barras_extra_base: 1 }, afl: { min: 0.3, max: 1.8 } } } };
  const { estado } = estadoMod.abrir(JSON.stringify({ app: 'fundacoes', versao: 2, estado: e }));
  assert.equal(estado.versao, 3);
  const I = estado.fund.t1.tp1.I, II = estado.fund.t1.tp1.II;
  assert.equal(I.adotado, 'tcb');
  assert.deepEqual(I.tipos.tcb.geometria, { diametro_m: 1, diametro_base_m: 2.5, comprimento_enterrado_m: 5 });
  assert.equal(I.tipos.tcb.modo, 'verificar');
  assert.equal(I.tipos.tsb.modo, 'dimensionar');
  assert.deepEqual(I.afl, { min: 0.4, max: 1.6 });
  assert.equal(I.sap.sigma_adm, 2);                       // sem sap no v2 → padrão
  assert.equal(II.adotado, 'sap'); assert.equal(II.tipos.sap.escolhaManual, true);
  assert.equal(II.sap.sigma_adm, 3);
  assert.equal('tipo' in I, false);
});

test('ida e volta v3', () => {
  const e = estadoMod.padrao();
  e.tipificacoes[0].solos = [{ nome: 'I' }];
  e.fund.t1 = { tp1: { I: estadoMod.itemSolo() } };
  assert.deepEqual(estadoMod.abrir(estadoMod.serializar(e)).estado, e);
});
```

Ajuste os testes que já existem para a v1. `projeto v1 abre em modo verificar com a geometria digitada` passa a ler `fund[t][tp][solo].tipos[<tipo da v1>].geometria` e espera `adotado === <tipo da v1>`. `torre sem geometria na v1 entra em modo dimensionar` passa a ler `.tipos[<tipo>].modo`.

- [ ] **Step 2: Rodar e ver falhar**

Run: `npm --prefix 2.0 test -- --test-name-pattern="itemSolo|v2|v3|v1 abre|sem geometria"`
Expected: FAIL (`itemSolo is not a function`).

- [ ] **Step 3: Implementar `itemSolo`, `migrarV2` e ajustar `padrao`/`serializar`/`abrir`/`carregarLocal`/`deV1` em `2.0/app/estado.js`**

Em `migrarV2`, cada item antigo com `tipo` vira:
- `itemSolo(item.afl)`;
- `tipos[item.tipo] = {modo, geometria, adotada, escolhaManual}`;
- `adotado = item.tipo`;
- `sap = item.sap || padrão`.

Um item que já tem `tipos` fica como está. `deV1` passa a montar o item com `itemSolo` e preenche `tipos[tipo]`. `adotado` fica igual ao tipo da v1, porque era a escolha do engenheiro.

- [ ] **Step 4: Rodar o arquivo inteiro**

Run: `npm --prefix 2.0 test -- tests_js/estado.test.js` (ou `node --test 2.0/tests_js/estado.test.js`)
Expected: PASS em todos.

- [ ] **Step 5: Commit**

```bash
git add 2.0/app/estado.js 2.0/tests_js/estado.test.js
git commit -m "2.0: estado v3 com os três tipos de fundação por solo"
```

---

### Task 2: Registro de tipos e resumo da comparação

**Files:**
- Create: `2.0/app/tipos.js`
- Modify: `2.0/index.html` (`<script src="app/tipos.js">` logo depois de `app/estado.js`)
- Modify: `2.0/tests_js/tela.test.js` (a lista de scripts do teste "página carrega…" passa a incluir `app/tipos.js`)
- Test: `2.0/tests_js/tipos.test.js`

**Interfaces:**
- Produces (`window.F2.tipos` / `module.exports`):
  - `LISTA`: array na ordem de exibição. Cada elemento tem o formato
    `{ id: 'tsb'|'tcb'|'sap', nome: string, motor: 'tubulao_sem_base'|'tubulao_com_base'|'sapata', esforcos: string[], camposDigitados: [[chave, rotulo, casas]] }`.
    - `tsb.esforcos = ['compressao','tombamento','arrancamento','n1','n2','vsw']`;
    - `tcb` igual ao `tsb`;
    - `sap.esforcos = ['compressao','tombamento','arrancamento','deslizamento','puncao','rigidez','n1','n2','base']`;
    - `camposDigitados`:
      - tsb: `[['diametro_m','D (m)',2],['comprimento_enterrado_m','L (m)',2]]`;
      - tcb: os mesmos, mais `['diametro_base_m','Db (m)',2],['altura_rodape_m','Rodapé (m)',2],['angulo_base_graus','Ângulo (°)',0]`;
      - sap: `A, a, La, Lb, Lf` com rótulo `'<k> (m)'` e 2 casas.
  - `porId(id) -> tipo`.
  - `ESFORCOS`: `[[chave, rotulo]]` na ordem fixa das Global Constraints. Rótulos:
    `Compressão, Tombamento, Arrancamento, Deslizamento, Punção, Rigidez, Armadura N1 (fuste), Estribo N2 (cisalhamento), Vsw > Vd, Armadura da base`.
  - `FS_MINIMO = 1`.
  - `textoGeometria(g, tipoId) -> string`, movida de `tela.js` com o mesmo texto. `tela.js` passa a usar esta.
  - `resumo(verificacao, tipoId) -> { profundidade, concreto, aco, escavacao, n1, n2, base }`:
    - números em kg/m³/m, ou `null`; textos de armadura ou `null`;
    - `aco` = máximo de `quantitativos.linhas[].peso_total_kgf`;
    - `escavacao`: na sapata, `linha_resumo.escavacao_m3`; nos tubulões, o máximo de `quantitativos.linhas[].escavacao_m3`;
    - `n1`/`n2`: nos tubulões, vêm de `quantitativos.n1`/`.n2` sem o prefixo `"N1 — "`/`"N2 — "`; na sapata, de `linha_resumo.N1_txt`/`N2_txt`;
    - `base`: só na sapata, de `linha_resumo.base_txt`.
  - `linhaResumoDe(linha, tipoId) -> object|null`: na sapata `{N1_txt, N2_txt, base_txt, escavacao_m3}`; nos tubulões `null`.
  - `celulaEsforco(verificacao, chave, tipoId) -> { texto, hipotese, falha }`:
    - `texto` = `'—'` quando o tipo não tem o esforço ou a verificação não existe;
    - `texto` = `fmt(fs, 2)` quando há FS;
    - `texto` = `'atende'`/`'não atende'` quando `fs === null` (rigidez, base).
    - `falha` = `!atende`.

- [ ] **Step 1: Escrever os testes que falham** (`2.0/tests_js/tipos.test.js`)

```js
const test = require('node:test');
const assert = require('node:assert/strict');
require('../app/formato.js');
const T = require('../app/tipos.js');

const verTsb = { atende: true, profundidade_m: 4.5, volume_concreto_m3: 3.93,
  verificacoes: { compressao: { fs: 1.8, hipotese: 'E4 2', atende: true }, tombamento: { fs: 1.35, hipotese: 'E4 2', atende: true },
                  arrancamento: { fs: 0.95, hipotese: 'E6 2R', atende: false }, n1: { fs: 1.1, hipotese: 'E4 2', atende: true },
                  n2: { fs: 2.4, hipotese: null, atende: true }, vsw: { fs: 1.3, hipotese: null, atende: true } },
  quantitativos: { n1: 'N1 — 12 Ø 16 mm', n2: 'N2 — Ø 6,3 mm c/15 cm — comp. 250 cm',
                   linhas: [{ peso_total_kgf: 150, escavacao_m3: 3.53 }, { peso_total_kgf: 182, escavacao_m3: 3.53 }] }, linha_resumo: null };

test('ordem dos tipos e dos esforços', () => {
  assert.deepEqual(T.LISTA.map(t => t.id), ['tsb', 'tcb', 'sap']);
  assert.deepEqual(T.ESFORCOS.map(e => e[0]), ['compressao', 'tombamento', 'arrancamento', 'deslizamento', 'puncao', 'rigidez', 'n1', 'n2', 'vsw', 'base']);
  assert.equal(T.FS_MINIMO, 1);
});

test('célula de esforço: FS em pt-BR, falha e traço', () => {
  assert.deepEqual(T.celulaEsforco(verTsb, 'tombamento', 'tsb'), { texto: '1,35', hipotese: 'E4 2', falha: false });
  assert.deepEqual(T.celulaEsforco(verTsb, 'arrancamento', 'tsb'), { texto: '0,95', hipotese: 'E6 2R', falha: true });
  assert.deepEqual(T.celulaEsforco(verTsb, 'deslizamento', 'tsb'), { texto: '—', hipotese: null, falha: false });
  const rig = { verificacoes: { rigidez: { fs: null, hipotese: null, atende: false } } };
  assert.deepEqual(T.celulaEsforco(rig, 'rigidez', 'sap'), { texto: 'não atende', hipotese: null, falha: true });
});

test('resumo do tubulão: valores-chave e armadura sem prefixo', () => {
  assert.deepEqual(T.resumo(verTsb, 'tsb'), { profundidade: 4.5, concreto: 3.93, aco: 182, escavacao: 3.53,
                                             n1: '12 Ø 16 mm', n2: 'Ø 6,3 mm c/15 cm — comp. 250 cm', base: null });
});

test('resumo da sapata usa a linha resumida', () => {
  const v = { profundidade_m: 3, volume_concreto_m3: 4.1, verificacoes: {},
              quantitativos: { linhas: [{ peso_total_kgf: 210 }] },
              linha_resumo: { N1_txt: '8 Ø 16', N2_txt: 'Ø 6,3 c/15', base_txt: '14 Ø 12,5 c/20.0', escavacao_m3: 12.6 } };
  assert.deepEqual(T.resumo(v, 'sap'), { profundidade: 3, concreto: 4.1, aco: 210, escavacao: 12.6, n1: '8 Ø 16', n2: 'Ø 6,3 c/15', base: '14 Ø 12,5 c/20.0' });
});

test('textoGeometria (movida da tela)', () => {
  assert.equal(T.textoGeometria({ diametro_m: 1, comprimento_enterrado_m: 4.5 }, 'tsb'), 'D 1,00 · L 4,50');
  assert.equal(T.textoGeometria(null, 'sap'), '—');
});
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `node --test 2.0/tests_js/tipos.test.js`
Expected: FAIL (`Cannot find module '../app/tipos.js'`).

- [ ] **Step 3: Criar `2.0/app/tipos.js`** no padrão IIFE dos outros módulos (`raiz.F2.tipos`). Em `tela.js`, `textoGeometria` passa a delegar para `F2().tipos.textoGeometria`. O teste de `tela.textoGeometria` continua exportado e passando. Acrescentar o script em `index.html` e na lista do teste da página.

- [ ] **Step 4: Rodar**

Run: `node --test 2.0/tests_js/tipos.test.js 2.0/tests_js/tela.test.js`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add 2.0/app/tipos.js 2.0/tests_js/tipos.test.js 2.0/app/tela.js 2.0/index.html 2.0/tests_js/tela.test.js
git commit -m "2.0: registro dos tipos de fundação e resumo da comparação"
```

---

### Task 3: `entrada.montar` lê o tipo dentro do solo

**Files:**
- Modify: `2.0/app/entrada.js`
- Test: `2.0/tests_js/entrada.test.js`

**Interfaces:**
- Consumes: o `ItemSolo` da Task 1.
- Produces: `montar(estado, torreId, tipId, { modo, tipo, solos?, apenasAdotados? })`. Mesma saída `{entrada, erros, avisos}`. Regras:
  - o item do tipo é `F[solo].tipos[tipo]`; G mín/G máx vêm de `F[solo].afl`; os parâmetros da sapata vêm de `F[solo].sap`;
  - `modo: 'dimensionar'` inclui os solos com `tipos[tipo].modo === 'dimensionar'`;
  - `modo: 'verificar'` usa a geometria digitada (modo verificar) ou a adotada do tipo;
  - `apenasAdotados: true` restringe aos solos com `F[solo].adotado === tipo` (memória/DXF/Excel);
  - um solo sem item no estado (`F[solo]` ausente) usa `itemSolo()` (padrões).

- [ ] **Step 1: Adaptar o helper `estadoDeCaso` do teste** para gravar `e.fund[t.id].tp1[s.nome] = Object.assign(estadoMod.itemSolo(afl), { sap, adotado: ft })` com `tipos[ft] = { modo: 'verificar', geometria, adotada: null, escolhaManual: false }`. Os outros asserts não mudam. Acrescentar os testes novos:

```js
test('os três tipos montam para o mesmo solo (sem escolha de fundação no solo)', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  for (const tipo of ['tsb', 'tcb', 'sap']) {
    const { entrada, erros } = montar(e, 't1', 'tp1', { modo: 'dimensionar', tipo });
    assert.deepEqual(erros, [], tipo);
    assert.deepEqual(entrada.solos_dimensionar, tipo === 'tsb' ? [] : ['I', 'II', 'III']);   // tsb está em verificar
  }
});

test('solo novo sem item no estado: sapata monta com os padrões da v1', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  delete e.fund.t1.tp1.III;
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'dimensionar', tipo: 'sap' });
  const s = entrada.solos.find(x => x.nome === 'III');
  assert.deepEqual([s.sigma_adm, s.solo_cimento, s.gamma_sc, s.barra_base_mm, s.barra_fuste_mm, s.barras_extra_base], [2, 'Não', 1800, 12.5, 16, 0]);
});

test('apenasAdotados restringe aos solos com aquele tipo adotado', () => {
  const e = estadoDeCaso(caso('tubulao_sem_base_1'));
  e.fund.t1.tp1.II.adotado = 'tcb';
  const { entrada } = montar(e, 't1', 'tp1', { modo: 'verificar', tipo: 'tsb', apenasAdotados: true });
  assert.deepEqual(entrada.solos.map(s => s.nome), ['I', 'III']);
});
```

Na sapata, o modo dimensionar pega os padrões G mín/G máx da sapata em `F[solo].sap.gmin/gmax`, como hoje. Ajustar o teste `modo dimensionar não envia D nem L…` para gravar `tipos.tsb.modo = 'dimensionar'`.

- [ ] **Step 2: Rodar e ver falhar**

Run: `node --test 2.0/tests_js/entrada.test.js`
Expected: FAIL nos testes novos e nos adaptados.

- [ ] **Step 3: Implementar em `2.0/app/entrada.js`.** O filtro `it.tipo !== tipo` sai. `geometriaDoSolo(itemTipo, modo)` lê do `ItemTipo`. Para solo ausente, usar `F2.estado.itemSolo()`; no Node, cair em `require('./estado.js')` como `estado.js` faz com `formato`.

- [ ] **Step 4: Rodar**

Run: `node --test 2.0/tests_js/entrada.test.js`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add 2.0/app/entrada.js 2.0/tests_js/entrada.test.js
git commit -m "2.0: entrada monta qualquer tipo para todos os solos"
```

---

### Task 4: E, inclinação e e1 calculados na aba Torre

**Files:**
- Create: `2.0/app/stub.js`
- Modify: `2.0/index.html` (script depois de `app/formato.js`), `2.0/app/tela.js` (`telaTorre`), `2.0/tests_js/tela.test.js` (lista de scripts)
- Test: `2.0/tests_js/stub.test.js`

**Interfaces:**
- Produces: `F2.stub.calcular(stub) -> { E_real_mm, E_trans_mm, E_long_mm, E_real_calc_mm, E_trans_calc_mm, E_long_calc_mm, inclinacao_pct, e1_mm, erro }`. É a porta JS de `calcular_stub`, em [2.0/motor/fundacoes/tubulao_comum.py:555](../../../2.0/motor/fundacoes/tubulao_comum.py):
  - `*_calc_mm = H·√(sec² − 1)`, com H = `altura_vertical_mm`;
  - `E_*_mm` = o digitado (`e_real_mm`/`e_trans_mm`/`e_long_mm`), se houver, senão o calculado;
  - `inclinacao_pct = trunc(E_real_mm / H · 100000) / 1000`;
  - `e1_mm = inclinacao_pct / 100 · (altura_enterrada_mm − nivel_concreto_mm) / 2` (é o `x_real_mm`, a excentricidade vertical que o motor usa);
  - secante < 1 ou H ≤ 0 → `erro: 'sec β real deve ser maior ou igual a 1.'` (mesma frase do motor, trocando o nome) e os números ficam `null`.
- Na tela: um quadro "Calculado pelo programa", abaixo dos campos do stub, com E real, E transversal, E longitudinal (mm, 2 casas), inclinação (%, 3 casas) e e1 (mm, 3 casas). Quando um E foi digitado, a linha mostra `digitado 120,00 · calculado 97,91`.

- [ ] **Step 1: Testes que falham** (os valores esperados saíram do Python com o stub de `tests/casos/tubulao_sem_base_1.json`)

```js
const test = require('node:test');
const assert = require('node:assert/strict');
const { calcular } = require('../app/stub.js');
const STUB = { altura_vertical_mm: 736.4, altura_enterrada_mm: 200, nivel_concreto_mm: 0,
               secante_beta_real: 1.0088, secante_alfa_transversal: 1.0038, secante_alfa_longitudinal: 1.005 };
const perto = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} ≠ ${b}`);

test('igual ao calcular_stub do motor', () => {
  const c = calcular(STUB);
  perto(c.E_real_mm, 97.90919182233282); perto(c.E_trans_mm, 64.25882266912757); perto(c.E_long_mm, 73.73199254055089);
  assert.equal(c.inclinacao_pct, 13.295); perto(c.e1_mm, 13.295000000000002); assert.equal(c.erro, null);
});

test('E digitado prevalece e o calculado continua disponível', () => {
  const c = calcular(Object.assign({}, STUB, { e_real_mm: 120 }));
  assert.equal(c.E_real_mm, 120); perto(c.E_real_calc_mm, 97.90919182233282);
  assert.equal(c.inclinacao_pct, 16.295);
});

test('secante menor que 1 vira erro legível', () => {
  const c = calcular(Object.assign({}, STUB, { secante_beta_real: 0.99 }));
  assert.match(c.erro, /sec β real/); assert.equal(c.E_real_mm, null);
});
```

(`120 / 736.4 · 100000 = 16295,49…` → trunc → `16295 / 1000 = 16,295`.)

- [ ] **Step 2: Rodar e ver falhar** — `node --test 2.0/tests_js/stub.test.js` → FAIL (módulo inexistente).
- [ ] **Step 3: Criar `2.0/app/stub.js` e o quadro em `telaTorre`.** O quadro é recalculado a cada render. Os campos `e_*_mm` e `secante_*` passam a contar como "estruturais" em `aoMudar`, para o quadro atualizar.
- [ ] **Step 4: Acrescentar ao `tela.test.js`:**

```js
test('aba Torre mostra o E calculado em pt-BR', async () => {
  const { app, d } = await abrirPagina();
  Object.assign(app.estado.torres[0].stub, { altura_vertical_mm: 736.4, secante_beta_real: 1.0088 });
  app.etapa = 'torre'; app.render();
  assert.match(d.querySelector('main').textContent, /E real[\s\S]*97,91/);
});
```

Rodar `node --test 2.0/tests_js/stub.test.js 2.0/tests_js/tela.test.js` → PASS.

- [ ] **Step 5: Commit** — `git add 2.0/app/stub.js 2.0/tests_js/stub.test.js 2.0/app/tela.js 2.0/index.html 2.0/tests_js/tela.test.js && git commit -m "2.0: aba Torre mostra E, inclinação e e1 calculados"`

---

### Task 5: Importação por arquivo (vento / sem vento), sem Descrição, somando hipóteses

**Files:**
- Modify: `2.0/app/importacao.js`, `2.0/app/tela.js` (`telaCargas`, `confirmarImportacao`, `aoMudar`, `novaHip`)
- Test: `2.0/tests_js/importacao.test.js`, `2.0/tests_js/tela.test.js`

**Interfaces:**
- Produces:
  - `interpretar(linhas, { unidade? })`: as hipóteses saem **sem** `tipo_carga`, `origem` e `descricao`. Somem `naoClassificadas` e o uso de `codigosFornecedor`. Colunas `Descrição` e `Carga` de arquivos antigos são ignoradas sem gerar problema. `classificar` sai da API.
  - `aplicar(estado, conferencia, tipoCarga: 'vento'|'construcao') -> estado`:
    - todas as hipóteses do arquivo recebem `tipo_carga = tipoCarga`;
    - a soma acontece por torre/sistema/lado: uma hipótese com o mesmo `hipotese` (comparação exata após `trim`) **no mesmo lado** é substituída na mesma posição, e as novas vão para o fim;
    - as hipóteses gravadas ficam `{hipotese, tipo_carga, vertical_kgf, transversal_kgf, longitudinal_kgf}`, sem `descricao`;
    - lança `Error('Escolha se o arquivo é de vento ou sem vento.')` quando `tipoCarga` não é `'vento'` nem `'construcao'`.
  - `modeloXlsx()`: cabeçalho `['Torre', 'Hipótese', 'Tipo', 'V', 'T', 'L']`.
- Tela:
  - a conferência ganha o seletor `select[data-acao-change="tipoArquivo"]`, com as opções `'' → 'escolher…'`, `'vento' → 'Vento (1,3)'`, `'construcao' → 'Sem vento / construção (1,0)'`, guardado em `app.tipoArquivo`;
  - Confirmar sem escolha mostra o erro acima;
  - na conferência saem as colunas Descrição, Tipo de carga e Origem;
  - a tabela de hipóteses da aba Cargas perde a coluna Descrição e mantém o seletor de tipo de carga por linha (ajuste fino).

- [ ] **Step 1: Reescrever os testes de `importacao.test.js`.**
  - Sai: `classificar por palavras`, `código já conhecido…`, `coluna Carga prevalece…`, `hipótese sem classificação…`.
  - Muda: em `csv com BOM…`, tirar os asserts de `tipo_carga`/`origem`/`naoClassificadas`; em `CSV do Excel em português…`, só `problemas` vazio e V = 100.
  - Novos:

```js
test('aplicar marca o tipo do arquivo em todas as hipóteses e não grava descrição', () => {
  const estado = { torres: [{ id: 't1', nome: 'M5SL', sistema: 'ort', cargas: { ort: { compressao: [], tracao: [] }, ret: { compressao: [], tracao: [] } } }] };
  const e = aplicar(estado, interpretar(lerArquivo('c.csv', CSV), {}), 'construcao');
  const hs = e.torres[0].cargas.ort.compressao.concat(e.torres[0].cargas.ort.tracao);
  assert.ok(hs.every(h => h.tipo_carga === 'construcao' && !('descricao' in h)));
});

test('segundo arquivo soma hipóteses e atualiza só nome + lado iguais', () => {
  let e = { torres: [{ id: 't1', nome: 'T1', sistema: 'ort', cargas: { ort: { compressao: [], tracao: [] }, ret: { compressao: [], tracao: [] } } }] };
  const ler = txt => interpretar(lerArquivo('c.csv', 'Unidade;kgf\nTorre;Hipótese;Tipo;V;T;L\n' + txt), {});
  e = aplicar(e, ler('T1;H1;Compressão;100;1;1\nT1;H2;Compressão;200;1;1\n'), 'vento');
  e = aplicar(e, ler('T1;H2;Compressão;250;1;1\nT1;H3;Compressão;300;1;1\nT1;H1;Tração;50;1;1\n'), 'construcao');
  const c = e.torres[0].cargas.ort;
  assert.deepEqual(c.compressao.map(h => [h.hipotese, h.vertical_kgf, h.tipo_carga]),
    [['H1', 100, 'vento'], ['H2', 250, 'construcao'], ['H3', 300, 'construcao']]);
  assert.deepEqual(c.tracao.map(h => [h.hipotese, h.vertical_kgf]), [['H1', 50]]);
});

test('aplicar sem tipo do arquivo é recusado', () => {
  assert.throws(() => aplicar({ torres: [] }, interpretar(lerArquivo('c.csv', CSV), {}), ''), /vento ou sem vento/);
});

test('modelo sem Descrição', () => {
  const X = globalThis.XLSX, wb = X.read(modeloXlsx(), { type: 'array' });
  const aoa = X.utils.sheet_to_json(wb.Sheets.Cargas, { header: 1 });
  assert.deepEqual(aoa.find(l => l[0] === 'Torre'), ['Torre', 'Hipótese', 'Tipo', 'V', 'T', 'L']);
});
```

Em `tela.test.js`, o teste `importar CSV, conferir, dimensionar…` muda assim. Depois de `interpretar`, clicar Confirmar sem escolher o tipo e conferir a mensagem `/vento ou sem vento/`. Em seguida, `muda(w, d.querySelector('select[data-acao-change="tipoArquivo"]'), 'vento')`, Confirmar, e conferir `tipo_carga === 'vento'` em todas. Saem os asserts de `codigosFornecedor` e de `Z9`. A parte de solos/dimensionamento desse teste é reescrita na Task 6.

- [ ] **Step 2: Rodar e ver falhar** — `node --test 2.0/tests_js/importacao.test.js` → FAIL nos novos.
- [ ] **Step 3: Implementar em `importacao.js` e `tela.js`.** `app.tipoArquivo` volta a `''` a cada arquivo lido e ao cancelar. Na tela, `aplicar` fica dentro de `try`, e a mensagem do `Error` vai para `app.erro`.
- [ ] **Step 4: Rodar** — `node --test 2.0/tests_js/importacao.test.js` → PASS. O teste de tela da importação é validado na Task 6, depois do refluxo da aba.
- [ ] **Step 5: Commit** — `git commit -am "2.0: importação marca vento/sem vento por arquivo e soma hipóteses"`

---

### Task 6: Aba Dimensionamento — os três tipos e a tabela comparativa

**Files:**
- Create: `2.0/app/dimensionamento.js`, com as funções puras de HTML da aba
- Modify:
  - `2.0/app/tela.js`: ETAPAS, `telaSolos`, `calcular`, `completarAlternativas`, ações `adotarTipo`/`adotar`, `etapasConcluidas`, `renderFundo`;
  - `2.0/index.html`: script depois de `app/saidas.js`;
  - `2.0/estilos.css`: `.comparacao`, `.falha`, `.adotado`.
- Test: `2.0/tests_js/dimensionamento.test.js`, `2.0/tests_js/tela.test.js`

**Interfaces:**
- Consumes: `F2.tipos` (Task 2), `montar` (Task 3), `ItemSolo` (Task 1).
- Produces:
  - `ETAPAS`: `['resultados', 'Resultados']` vira `['dimensionamento', 'Dimensionamento']`. `etapasConcluidas(...)` devolve a chave `dimensionamento` em vez de `resultados`. Ela é verdadeira quando todo solo tem `adotado` e `tipos[adotado]` tem `adotada` ou (modo verificar e geometria). Também `solos` = todo solo tem nome, γ e φ numéricos.
  - `app.resultados[tipo][solo]` = o `rs` de `api.dimensionar` (`{adotada, alternativas, motivo}`). `app.verificados[tipo][solo]` = a saída de `completar_alternativa`, ou `{erro}`. `app.progresso[tipo + '|' + solo]` = fração.
  - `calcular()` percorre `F2.tipos.LISTA` em ordem. Para cada tipo, faz `montar(..., {modo:'dimensionar', tipo})`, depois `dimensionar`, depois `completarAlternativas`, depois os solos em modo verificar (como hoje). Um erro "grave" de montagem (cargas) interrompe tudo. Um erro de um tipo num solo (`r.erros`) vai para `app.verificados[tipo][solo] = {erro}` e o cálculo segue.
  - `adotadaDe(op, tipo)`: `Adotada` (Task 1) a partir de uma opção da busca. Usa `linha_resumo: F2.tipos.linhaResumoDe(op.verificacao.linha, tipo)` e deixa de fora `linha`/`tabelas`.
  - `F2.dimensionamento.tabelaComparativa(solo, porTipo, adotado) -> html`. Formato de `porTipo`: `{ [tipoId]: { verificacao: Verificacao|null, geometria, erro: string|null, motivo: string|null, calculando: boolean } }`. A tabela:
    - colunas: `Esforço | Mín. | <nome de cada tipo>`;
    - linhas:
      1. Geometria;
      2. uma por esforço de `ESFORCOS`, com a célula `FS` e a hipótese em `<small>`, classe `falha` (vermelho `#b3261e`) quando falha e "—" quando não se aplica; a coluna Mín. mostra `1,00`, ou vazio em rigidez/base;
      3. Governa;
      4. Profundidade (m);
      5. Concreto (m³);
      6. Aço (kg);
      7. Escavação (m³);
      8. N1;
      9. N2;
      10. Base;
      11. Situação ("atende" / "não atende — <motivo>" / "erro — <msg>" / "calculando…");
      12. a linha de botões: `<button data-acao="adotarTipo" data-solo="S" data-tipo="tsb">Adotar</button>` e `<button data-acao="detalhe" data-solo="S" data-tipo="tsb">Ver cálculo</button>`.
    - A coluna do tipo adotado tem classe `adotado` e o texto "Adotado" no lugar do botão. Não se adota um tipo que não atende: o botão não aparece.
  - `tela.js`, `telaDimensionamento()`: o botão "Dimensionar e verificar" e, para cada solo, um cartão `Torre X · Solo S` com a `tabelaComparativa`. O painel de detalhe é a Task 7.
  - Ação `adotarTipo(b)`: `F[solo].adotado = tipo` e `mudou()`.
  - `telaSolos()`: tira Fundação, Modo e os campos de geometria. Fica com os parâmetros do solo, G mín/G máx (`afl`) e um bloco "Parâmetros da sapata", sempre visível (`sap.*`). O texto do cabeçalho vira "Parâmetros de cada solo. Os três tipos de fundação são calculados na aba Dimensionamento."

- [ ] **Step 1: Testes puros que falham** (`2.0/tests_js/dimensionamento.test.js`, carregando `formato.js`, `tipos.js` e `dimensionamento.js` com `require`)

```js
const ver = (fsArr, atende = true) => ({ atende, profundidade_m: 4.5, volume_concreto_m3: 3.93,
  governa: { verificacao: 'arrancamento', fs: fsArr }, quantitativos: { n1: 'N1 — 12 Ø 16 mm', n2: 'N2 — Ø 6,3 mm c/15 cm', linhas: [{ peso_total_kgf: 182, escavacao_m3: 3.53 }] },
  verificacoes: { compressao: { fs: 1.8, hipotese: 'E4 2', atende: true }, tombamento: { fs: 1.35, hipotese: 'E4 2', atende: true },
                  arrancamento: { fs: fsArr, hipotese: 'E6 2R', atende } }, linha_resumo: null });

test('tabela compara os três tipos com FS por esforço, mínimo e hipótese', () => {
  const html = D.tabelaComparativa('I', {
    tsb: { verificacao: ver(1.04), geometria: { diametro_m: 1, comprimento_enterrado_m: 4.5 } },
    tcb: { verificacao: ver(0.92, false), geometria: { diametro_m: 0.8, diametro_base_m: 2, comprimento_enterrado_m: 4 }, motivo: 'Até L = 4,00 m o arrancamento governa (FS 0,92 com D 0,80, Db 2,00 e L 4,00).' },
    sap: { verificacao: null, erro: 'Seção da base fora da tabela kc/ks.' } }, 'tsb');
  assert.match(html, /Tombamento[\s\S]*1,00[\s\S]*1,35[\s\S]*E4 2/);
  assert.match(html, /class="falha"[^>]*>0,92/);
  assert.match(html, /Deslizamento[\s\S]*—/);
  assert.match(html, /erro — Seção da base fora da tabela kc\/ks\./);       // o tipo com erro não derruba a tabela
  assert.match(html, /Adotado/);
  assert.doesNotMatch(html, /data-acao="adotarTipo"[^>]*data-tipo="tcb"/);    // não atende → sem Adotar
  assert.doesNotMatch(html, /data-acao="adotarTipo"[^>]*data-tipo="sap"/);    // erro → sem Adotar
  assert.match(html, /12 Ø 16 mm/); assert.match(html, /182/);
});
```

(A ordem dos atributos no botão é `data-acao`, `data-solo`, `data-tipo`.)

- [ ] **Step 2: Reescrever o teste de tela do fluxo completo** (`importar CSV, conferir, dimensionar…`). Depois da importação (Task 5):
  1. criar dois solos;
  2. ir em `[data-etapa="dimensionamento"]` e clicar em `calcular`;
  3. esperar `esperarFim`, adaptado para percorrer `app.resultados[tipo][solo]`.

  Asserts:
  - `app.erro === null`;
  - o texto tem `Tubulão sem base`, `Tubulão com base`, `Sapata`, `Tombamento`, `Arrancamento` e um FS no formato `/\d,\d{2}/`;
  - `app.estado.fund[tId].tp1.S1.adotado === null` (o programa não escolhe);
  - clicar em `[data-acao="adotarTipo"][data-solo="S1"][data-tipo="tsb"]` deixa `adotado === 'tsb'` e `tipos.tsb.adotada` gravada.

  Ajustar os outros testes de tela que usam `F[solo].tipo`, `data-etapa="resultados"` ou `app.resultados[solo]` para o novo formato:
  - `tipificação com tubulão e sapata…`;
  - `trocar de torre…`;
  - `resultado antigo some…`;
  - `motor que não carrega…`;
  - `todas as etapas abrem`;
  - `aba Linhas e torres` (a marca "resultados" vira "dimensionamento").

  Acrescentar:

```js
test('Solos não tem mais escolha de fundação nem modo', async () => {
  const { app, d } = await abrirPagina();
  app.estado.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  app.etapa = 'solos'; app.render();
  assert.equal(d.querySelector('select[data-path$=".tipo"]'), null);
  assert.equal(d.querySelector('select[data-path$=".modo"]'), null);
  assert.ok(d.querySelector('input[data-path$=".sap.sigma_adm"]'));
});
```

- [ ] **Step 3: Rodar e ver falhar** — `node --test 2.0/tests_js/dimensionamento.test.js 2.0/tests_js/tela.test.js` → FAIL.
- [ ] **Step 4: Implementar** `dimensionamento.js`, as mudanças em `tela.js`, o script no `index.html` (e na lista do teste da página) e o CSS. `renderFundo` redesenha quando `app.etapa === 'dimensionamento'`. O motivo de "não atende" usa `textoMotivo(rs.motivo, tipo)`, que já existe.
- [ ] **Step 5: Rodar** — `npm --prefix 2.0 test` → PASS em tudo (o fluxo com Python leva alguns minutos).
- [ ] **Step 6: Commit** — `git add 2.0/app 2.0/index.html 2.0/estilos.css 2.0/tests_js && git commit -m "2.0: aba Dimensionamento compara os três tipos por solo"`

---

### Task 7: Detalhe do tipo — Programado/Digitado, alternativas, desenhos e cálculo executado

**Files:**
- Create: `2.0/app/tabelas.js` (porta de `defsBase`, `defsSap`, `defsTabelas` e da tabela "grandeza × solo" de [2.0/v1_referencia/ui.js](../../../2.0/v1_referencia/ui.js), linhas 148–160 e 736–766, com os mesmos rótulos, unidades e casas, números via `fmt` pt-BR)
- Modify: `2.0/app/dimensionamento.js`, `2.0/app/tela.js`, `2.0/index.html` (script `app/tabelas.js` antes de `app/dimensionamento.js`), `2.0/estilos.css` (`.detalhe`, `.figuras svg{max-width:100%;height:auto}`)
- Test: `2.0/tests_js/tabelas.test.js`, `2.0/tests_js/tela.test.js`

**Interfaces:**
- Produces:
  - `F2.tabelas.html(res, ft, solo) -> string`. Monta as tabelas `verif` e `arm` da v1 para **um** solo (colunas Grandeza | Unid. | valor), com `res` no formato de `api.verificar` (`{resultados, solos}`). Os campos de texto (`ATENDE`/`REVER`) ganham a classe `falha` quando são `REVER`/`NÃO ATENDE`.
  - `app.detalhe = { solo, tipo } | null`, definido pela ação `detalhe(b)`.
  - `app.detalheRun[tipo + '|' + solo] = { run, figuras }`:
    - `run = await F2().saidas.runSolo(estado, torreId, tipId, tipo, solo, motor)`;
    - `figuras = F2().figuras.doRun(run)[solo]`.
  - `saidas.runSolo(estado, torreId, tipId, tipo, solo, motor)` faz `montar({modo:'verificar', tipo, solos:[solo]})` + `motor.chamar('verificar', [entrada])` e devolve o `run` no mesmo formato de `saidas.run`.
  - `F2.dimensionamento.painelDetalhe({ solo, tipo, item, resultado, verificado, detalheRun, caminho }) -> html`:
    - título `Solo S · <nome do tipo>`;
    - seletor `select[data-path="<caminho>.tipos.<tipo>.modo"]` com `dimensionar → 'Programado'` e `verificar → 'Digitado'`;
    - no Digitado, os `camposDigitados` do tipo em `<caminho>.tipos.<tipo>.geometria.<k>`, mais o botão "Verificar";
    - no Programado, a tabela de alternativas de hoje (`tabelaSolo`, movida para cá). O "Adotar" de uma alternativa grava `tipos[tipo].adotada`, sem trocar o `adotado` do solo;
    - figuras: `<div class="figuras">` com `figuras.corte` e `figuras.planta` (SVG inline);
    - "Cálculo executado": `F2.tabelas.html(run.res, tipo, solo)`;
    - enquanto `detalheRun` não chegou, aparece "carregando o cálculo…".
- Ao trocar o modo ou a geometria digitada, `app.detalheRun` daquele par é apagado. No próximo render com o painel aberto, chamar `carregarDetalhe()`, que é assíncrona e chama `render` ao terminar. A geometria usada no detalhe é a adotada do tipo (Programado) ou a digitada (Digitado). Sem nenhuma das duas, a mensagem é "Dimensione ou digite a geometria para ver o cálculo."

- [ ] **Step 1: Teste puro de `tabelas.js`** (usa `golden('tubulao_sem_base_1')` e `golden('sapata_1')` de `pyodide_util.js`, que já são saídas de `verificar`)

```js
test('tabelas do tubulão: compressão, tombamento, N1 e N2 em pt-BR', () => {
  const h = T.html(golden('tubulao_sem_base_1'), 'tsb', 'I');
  for (const t of ['Verificação à compressão', 'Verificação ao tombamento', 'Armadura longitudinal — N1', 'Cisalhamento e armadura transversal — N2']) assert.ok(h.includes(t), t);
  assert.match(h, /Tensão admissível[\s\S]*kgf\/cm²[\s\S]*\d,\d{2}/);
  assert.doesNotMatch(h, /\d\.\d{2}<\/td>/);
});
test('tabelas da sapata', () => {
  const h = T.html(golden('sapata_1'), 'sap', 'I');
  assert.match(h, /Compressão e deslizamento/); assert.match(h, /σ borda máx\./);
});
test('tubulão com base troca as linhas de geometria', () => {
  assert.match(T.html(golden('tubulao_com_base_1'), 'tcb', 'I'), /Diâmetro da base Db/);
});
```

- [ ] **Step 2: Rodar e ver falhar** — `node --test 2.0/tests_js/tabelas.test.js` → FAIL.
- [ ] **Step 3: Implementar `tabelas.js`.** Rodar → PASS.
- [ ] **Step 4: Teste de tela do detalhe** (com Python; reaproveita `prepararCargas` e um solo, e liga o painel):

```js
test('detalhe: digitado mostra desenho e cálculo executado', { timeout: 600000 }, async () => {
  const { w, app, d } = await abrirPagina();
  prepararCargas(app);
  app.estado.tipificacoes[0].solos = [{ nome: 'I', gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }];
  app.estado.fund[app.estado.torres[0].id] = { tp1: { I: w.F2.estado.itemSolo() } };
  app.etapa = 'dimensionamento'; app.render();
  d.querySelector('[data-acao="detalhe"][data-solo="I"][data-tipo="tsb"]').click();
  const tId = app.estado.torres[0].id;
  muda(w, d.querySelector(`select[data-path="fund.${tId}.tp1.I.tipos.tsb.modo"]`), 'verificar');
  muda(w, d.querySelector(`input[data-path="fund.${tId}.tp1.I.tipos.tsb.geometria.diametro_m"]`), '1');
  muda(w, d.querySelector(`input[data-path="fund.${tId}.tp1.I.tipos.tsb.geometria.comprimento_enterrado_m"]`), '5');
  for (let i = 0; i < 1200 && !d.querySelector('.figuras svg'); i++) await new Promise(r => setTimeout(r, 100));
  const txt = d.querySelector('main').textContent;
  assert.ok(d.querySelector('.figuras svg'), 'corte/planta na tela');
  assert.match(txt, /Verificação ao tombamento/);
  assert.match(txt, /D = 1,00 m/);
});
```
- [ ] **Step 5: Implementar o painel e as ações em `dimensionamento.js`/`tela.js`/`saidas.js`.** Rodar `node --test 2.0/tests_js/tela.test.js` → PASS.
- [ ] **Step 6: Commit** — `git add 2.0/app 2.0/index.html 2.0/estilos.css 2.0/tests_js && git commit -m "2.0: detalhe do tipo com desenhos e cálculo executado na tela"`

---

### Task 8: Memória, DXF e Excel pelo tipo adotado de cada solo

**Files:**
- Modify: `2.0/app/saidas.js`, `2.0/app/tela.js` (`telaDesenho`, `telaMemoria`)
- Test: `2.0/tests_js/saidas.test.js`, `2.0/tests_js/ponta_a_ponta.test.js`, `2.0/tests_js/tela.test.js`

**Interfaces:**
- Produces:
  - `saidas.run(estado, torreId, tipId, tipo, motor)` monta com `apenasAdotados: true`. Os solos com outro tipo adotado ficam fora daquele documento. `extras20.escolhas[].origem` lê `tipos[tipo].modo`/`escolhaManual`.
  - `saidas.tiposAdotados(estado, torreId, tipId) -> string[]`: ids, na ordem de `F2.tipos.LISTA`, com pelo menos um solo adotado.
  - Telas Desenho e Memória: um botão por tipo de `tiposAdotados`, com o texto `<Nome> — solos I, III`. Com a lista vazia, aparece o aviso `Adote um tipo de fundação na aba Dimensionamento.` e nenhum botão.

- [ ] **Step 1: Testes**
  - `saidas.test.js`, `run usa a geometria adotada…`: gravar o estado no formato v3 (`adotado`, `tipos[tipo].adotada`). Num solo com outro tipo adotado, esperar `run.res.solos` sem ele. Acrescentar:

```js
test('tiposAdotados lista só os tipos com solo adotado', () => {
  const e = estadoMod.padrao();
  e.tipificacoes[0].solos = [{ nome: 'I' }, { nome: 'II' }, { nome: 'III' }];
  e.fund.t1 = { tp1: { I: Object.assign(estadoMod.itemSolo(), { adotado: 'sap' }), II: estadoMod.itemSolo(),
                       III: Object.assign(estadoMod.itemSolo(), { adotado: 'tsb' }) } };
  assert.deepEqual(saidas.tiposAdotados(e, 't1', 'tp1'), ['tsb', 'sap']);
});
```

  - `tela.test.js`: `Memória sem nenhum solo adotado mostra o aviso`. Com o estado padrão, ir na etapa `memoria` e conferir `/Adote um tipo de fundação na aba Dimensionamento/` e `d.querySelector('[data-acao="previa"]') === null`. O mesmo vale para `desenho`.
  - `ponta_a_ponta.test.js`: depois de dimensionar, clicar em `adotarTipo` da sapata em cada solo e então gerar a memória da sapata, como hoje.

- [ ] **Step 2: Rodar e ver falhar** — `node --test 2.0/tests_js/saidas.test.js` → FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Rodar a suíte JS inteira** — `npm --prefix 2.0 test` → PASS em todos.
- [ ] **Step 5: Commit** — `git commit -am "2.0: memória, DXF e Excel pelo tipo adotado de cada solo"`

---

### Task 9: Registro das mudanças e verificação final

**Files:**
- Modify: `2.0/MUDANCAS.md` (seção "Revisão de 02/12": três tipos por solo, tipo de carga por arquivo, E calculado na tela)
- Test: as suítes completas

- [ ] **Step 1: Escrever a seção em `2.0/MUDANCAS.md`** (texto curto, uma linha por mudança, no estilo das seções que já existem).
- [ ] **Step 2: Conferir os embutidos** — `python -X utf8 2.0/ferramentas/embutir.py --conferir` → "em dia" (o motor não mudou).
- [ ] **Step 3: Suíte JS** — `npm --prefix 2.0 test` → todos PASS.
- [ ] **Step 4: Suíte Python** (sozinha, cerca de 6 min) — `python -X utf8 -m pytest 2.0/tests -q -p no:cacheprovider` → todos PASS. Inclui `test_desempenho`: os três tipos rodam em sequência, e a meta de cerca de 10 s por torre é por tipo no Node. Se passar disso, registrar o tempo medido no MUDANCAS sem mexer no motor.
- [ ] **Step 5: Commit** — `git commit -am "2.0: registro da revisão de 02/12"`
