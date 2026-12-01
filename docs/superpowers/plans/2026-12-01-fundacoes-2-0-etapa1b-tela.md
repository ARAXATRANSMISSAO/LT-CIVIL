# Fundações 2.0 · Etapa 1B: a tela — Plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Criar `2.0/index.html`, a tela nova no estilo C1, que:
- usa o pacote Python do plano 1A (`fundacoes.api`) num Web Worker com Pyodide;
- importa cargas de `.xlsx` e `.csv` com tipo de carga por hipótese;
- dimensiona automaticamente ou verifica uma geometria digitada;
- gera memória de cálculo (PDF e Word), DXF e `.xlsx`;
- abre os projetos da versão 1.

**Architecture:** Página estática sem etapa de build, com scripts clássicos (não ES modules). Assim ela funciona aberta direto do disco (`file://`) e no GitHub Pages.
- **Lógica pura e testável:** formatação, importação, montagem da entrada, projeto e figuras ficam em arquivos `2.0/app/*.js` que expõem `window.F2.<modulo>` e também `module.exports`, para os testes no Node.
- **Python:** o código do pacote e do worker vai embutido num `embutidos.js` gerado por script. É o mesmo mecanismo da v1, porque `file://` não deixa a página buscar arquivos `.py`.
- **Saídas:** a memória de cálculo e o DXF reaproveitam `modelo/relatorio.js`, `modelo/dxf.js` e `motor/desenho_dxf.py`. Eles recebem um `run` no formato da v1, montado com `api.verificar` sobre as geometrias adotadas.

**Tech Stack:** HTML, CSS e JavaScript clássico (ES2020) no navegador.
- Python: Pyodide **v0.26.4** (`https://cdn.jsdelivr.net/pyodide/v0.26.4/full/`, a mesma versão da v1), com numpy, pandas e micropip.
- Planilhas: SheetJS (`xlsx.full.min.js`, versionado em `2.0/vendor/`).
- Testes: Node LTS (`node --test`) e o pacote npm `pyodide@0.26.4`, para rodar o Python de verdade.

**Spec:** [docs/superpowers/specs/2026-11-30-fundacoes-2-0-design.md](../specs/2026-11-30-fundacoes-2-0-design.md). Este plano cobre as seções 6.1, 6.2, 6.7, 6.8 e 6.9, mais a apresentação de 6.3 e 6.4. O custo pelo SINAPI (6.6) é a etapa 2 e fica fora.

**Referência da v1:** os contratos de integração estão resumidos ao longo das tarefas. O código da tela v1 fica dentro do `index.html` (template do bundler, linha 382; manifesto, linha 370). A Task 1 cria `2.0/ferramentas/extrair_v1.py`, que grava uma cópia legível em `2.0/v1_referencia/` (`ui.js`, `logos.json`), para consulta.

## Global Constraints

- Nada na raiz (`index.html`, `motor/`, `modelo/`) é alterado. A v1 continua no ar.
- A página funciona aberta por `file://` e por `http(s)://`. Nenhum `fetch` de arquivo local é obrigatório.
- **Números (spec 6.7):**
  - exibição pt-BR: vírgula decimal e ponto de milhar (`0,80`, `40.000`, `R$ 6.420,15`), com casas fixas por grandeza;
  - digitação aceita `0,8` e `0.8`;
  - uma única função de formatação (`F2.formato.fmt`) e uma de leitura (`F2.formato.num`), usadas na tela, no `.xlsx` (números nativos) e nos textos.
- **Visual C1 (spec 6.8):**
  - menu lateral claro, **sem logo e sem nome no topo**, só as etapas com ✓;
  - item ativo com fundo `#eef8f6` e barra `#00B0B0`;
  - fundo `#f4f6f6` e cartões brancos com borda `#dde3e3`;
  - texto `#1b2022`, turquesa de texto `#00756F`, botão principal `#16191B`, vermelho só para "não atende" (`#B3261E`);
  - fonte "Segoe UI", Arial;
  - sem pílulas, degradês, emojis ou sombras fortes;
  - números tabulares alinhados à direita.
- **Etapas do menu:** Torre · Cargas · Solos · Resultados · Desenho · Memória de cálculo. "Local/UF" fica para a etapa 2.
- **Padrão ARAXA:** usa os valores de `fundacoes/padrao_araxa.json`. Os campos ficam travados, e o modo avançado os libera. Todo valor diferente do padrão fica marcado na tela e listado na memória.
- **Tipo de carga (spec 6.5, item 4):**
  - classificação pela coluna Descrição: `vento` → 1,3; `constru…`, `montag…`, `manut…` → 1,0;
  - a relação código → tipo é guardada por fornecedor no projeto;
  - hipótese não reconhecida bloqueia o cálculo. Nunca assumir vento na tela.
- **Projeto:** a chave do `localStorage` é `fundacoes_app_v2`. O arquivo salvo tem o formato `{app:"fundacoes", versao:2, salvoEm, estado}`. A tela abre arquivos `versao:1` (e estados v1 sem envelope) com conversão.
- **Tração:** `vertical_kgf` positivo nos três motores, como na v1.

## Review Focus

1. **Números colados de Excel e PDF** ("1.234,5", "1 234,5", "1,234.5", "40 000", "-0,3"): o resultado é lido certo ou recusado com aviso, nunca lido errado em silêncio. → Task 2: `num lê formatos brasileiros e recusa ambíguos`.
2. **Arquivo de cargas com BOM, ponto e vírgula, linhas em branco, cabeçalho em outra ordem ou maiúsculas e minúsculas misturadas.** A importação funciona; linha incompleta vira aviso na conferência. → Task 5: `csv com BOM, colunas fora de ordem e linha vazia`.
3. **Unidade tf ou kN.** Os valores chegam ao motor em kgf (1 tf = 1000 kgf; 1 kN = 101,971621 kgf). → Task 5: `converte tf e kN para kgf`.
4. **Projeto v1 com geometria digitada fora da grade** (D 0,70, L 7,30). Abre no modo "verificar geometria" com os mesmos números, e o resultado é igual ao `api.verificar` da v1. → Task 4: `projeto v1 abre em modo verificar com a geometria digitada`.
5. **Cálculo travado ou lento.** Passados 90 s sem resposta, o worker é reiniciado e a tela mostra o erro, sem ficar presa em "calculando". → Task 3: `timeout reinicia o worker`.

---

## Estrutura de arquivos

```
2.0/
  index.html                    página única (layout C1); carrega os scripts abaixo em ordem
  estilos.css
  vendor/xlsx.full.min.js       SheetJS (licença Apache-2.0, cabeçalho preservado)
  app/
    formato.js                  F2.formato: fmt, num, casas por grandeza
    embutidos.js                GERADO: código Python do pacote, fonte do worker e logos
    motor.js                    F2.motor: inicia o worker (Blob) e chama a API Python
    estado.js                   F2.estado: estado padrão, salvar/abrir, localStorage, conversão v1→v2
    entrada.js                  F2.entrada: estado → `entrada` da API (por tipo, modo verificar/dimensionar)
    importacao.js               F2.importacao: csv/xlsx → hipóteses, unidades, tipo de carga, conferência
    figuras.js                  F2.figuras: SVG de corte e planta (portado da v1) para a memória
    saidas.js                   F2.saidas: run v1-compatível, memória PDF/Word, DXF, .xlsx
    relatorio20.js              cópia de modelo/relatorio.js com as marcas da 2.0
    tela.js                     telas, eventos e navegação (DOM)
  ferramentas/
    embutir.py                  gera app/embutidos.js
    extrair_v1.py               decodifica o template e o manifesto do index.html v1 (referência)
  v1_referencia/                ui.js e logos.json decodificados (consulta; gerados pela Task 1)
  tests_js/
    *.test.js                   node --test
    pyodide_util.js             carrega o embutidos.js no pyodide do Node
  package.json                  devDependencies: pyodide@0.26.4; script "test": "node --test tests_js"
```

---

### Task 1: Ferramentas, Node e referência da v1

**Files:**
- Create: `2.0/package.json`, `2.0/ferramentas/extrair_v1.py`, `2.0/ferramentas/embutir.py`, `2.0/app/embutidos.js` (gerado), `2.0/v1_referencia/ui.js`, `2.0/v1_referencia/logos.json`, `2.0/tests/test_embutidos.py`
- Modify: `.gitignore` (acrescentar `2.0/node_modules/`)

**Interfaces:**
- Produces:
  - `python 2.0/ferramentas/extrair_v1.py`: lê a linha do template (`<script type="__bundler/template">`, JSON) e a linha do manifesto (começa com `{"` e contém `"compressed"`; o decodificador está em `motor/embutir.py`). Grava `v1_referencia/ui.js` (o trecho `class Component extends DCLogic`) e `v1_referencia/logos.json` (a entrada do manifesto que define `window.LOGOS_RELATORIO`, com as chaves `eletrobras`, `ccee` e `araxa` em data-URL PNG).
  - `python 2.0/ferramentas/embutir.py`: grava `app/embutidos.js` com `window.F2_EMBUTIDOS = {py: {"fundacoes/<arq>": "<fonte>"}, desenho_dxf: "<fonte de motor/desenho_dxf.py>", logos: {...}}`. Entra todo `2.0/motor/fundacoes/*.py` e também `padrao_araxa.json`.
  - `python 2.0/ferramentas/embutir.py --conferir` sai com código 1 se o `embutidos.js` estiver desatualizado.

- [ ] **Step 1: Instalar o Node LTS**

Run: `winget install -e --id OpenJS.NodeJS.LTS --scope user --accept-source-agreements --accept-package-agreements`
Em seguida abra um novo shell. Expected: `node --version` ≥ 20.

- [ ] **Step 2: Criar `2.0/package.json` e instalar o pyodide**

`{"private":true,"scripts":{"test":"node --test tests_js"},"devDependencies":{"pyodide":"0.26.4"}}`
Run: `cd 2.0 && npm install`
Expected: `node_modules/pyodide` criado, e `.gitignore` já ignorando a pasta.

- [ ] **Step 3: Escrever o teste do embutidos**

```python
def test_embutidos_atualizado():
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "2.0/ferramentas/embutir.py", "--conferir"], cwd=RAIZ)
    assert r.returncode == 0

def test_embutidos_tem_pacote_e_logos():
    txt = (RAIZ / "2.0/app/embutidos.js").read_text(encoding="utf-8")
    for arq in ("fundacoes/api.py", "fundacoes/busca.py", "fundacoes/padrao_araxa.json"):
        assert f'"{arq}"' in txt
    assert '"araxa"' in txt and "def rodar" in txt   # logos + desenho_dxf
```

- [ ] **Step 4: Rodar e ver falhar** — `python -X utf8 -m pytest 2.0/tests/test_embutidos.py -q` → FAIL

- [ ] **Step 5: Implementar `extrair_v1.py` e `embutir.py` e rodar os dois**

O `embutidos.js` é texto JS: use `json.dumps(..., ensure_ascii=False)` para cada fonte.

- [ ] **Step 6: Rodar** — `python -X utf8 -m pytest 2.0/tests -q` → PASS (suíte do 1A incluída)

- [ ] **Step 7: Commit** — `git commit -m "2.0: Node, embutidos do pacote Python e referência decodificada da v1"`

---

### Task 2: Formatação brasileira

**Files:** Create `2.0/app/formato.js`, `2.0/tests_js/formato.test.js`

**Interfaces:**
- Produces: `F2.formato`
  - `fmt(v: number|null, casas?: number) -> string`: `null`, `undefined`, `''` ou `NaN` → `'—'`; senão `toLocaleString('pt-BR', {min e max = casas})`.
  - `num(texto: string|number) -> number`: devolve `NaN` quando a leitura é ambígua.
  - `CASAS: {m: 2, m3: 2, kgf: 0, kg: 0, fs: 2, tensao: 2, graus: 1, mm: 1, cm: 0, rs: 2}`.
  - `fmtG(v, grandeza) = fmt(v, CASAS[grandeza])`.

**Regra de leitura (o algoritmo):**
1. Tirar espaços, inclusive o fino e o NBSP.
2. Se houver vírgula e ponto juntos, o separador decimal é o último que aparece. O outro é de milhar, e só vale em grupos de 3; fora disso, `NaN`.
3. Só vírgula: é decimal.
4. Só pontos: se todos os grupos depois do primeiro têm 3 dígitos e existe mais de um ponto, ou o primeiro grupo não é "0", é milhar (`40.000`, `1.234.567`). Se não, é decimal (`0.8`, `1.25`).
5. Nos demais casos, `Number()`.

- [ ] **Step 1: Testes**

```js
test('fmt pt-BR', () => {
  assert.equal(fmt(0.8, 2), '0,80'); assert.equal(fmt(40000, 0), '40.000'); assert.equal(fmt(6420.15, 2), '6.420,15');
  assert.equal(fmt(null), '—'); assert.equal(fmtG(1.04, 'fs'), '1,04');
});
test('num lê formatos brasileiros e recusa ambíguos', () => {
  for (const [t, v] of [['0,8', .8], ['0.8', .8], ['1.234,5', 1234.5], ['1 234,5', 1234.5], ['40.000', 40000],
                        ['40 000', 40000], ['-0,3', -.3], ['1,234.5', 1234.5], ['12.5', 12.5], [7, 7]]) assert.equal(num(t), v, t);
  for (const t of ['1.23.4', 'abc', '', '1,2,3']) assert.ok(Number.isNaN(num(t)), t);
});
```

- [ ] **Step 2: Rodar e ver falhar** — `cd 2.0 && npm test` → FAIL
- [ ] **Step 3: Implementar**
- [ ] **Step 4: Rodar** — `npm test` → PASS
- [ ] **Step 5: Commit** — `git commit -m "2.0: formatação e leitura de números no padrão brasileiro"`

---

### Task 3: Motor no worker (Pyodide)

**Files:** Create `2.0/app/motor.js`, `2.0/tests_js/pyodide_util.js`, `2.0/tests_js/motor.test.js`

**Interfaces:**
- Consumes: `window.F2_EMBUTIDOS` (Task 1); API do 1A: `padrao_araxa()`, `verificar(entrada)`, `dimensionar(entrada, progresso)`, `completar_alternativa(entrada, solo, geometria)`.
- Produces:
  - `F2.motor.fonteWorker() -> string`: o código do worker.
  - `F2.motor.iniciar({onStatus}) -> Promise<void>`: cria o worker por Blob URL, carrega o Pyodide e os pacotes `numpy` e `pandas`, grava `F2_EMBUTIDOS.py` em `/home/pyodide/fundacoes/` e roda `import fundacoes.api`.
  - `F2.motor.chamar(funcao: 'padrao_araxa'|'verificar'|'dimensionar'|'completar_alternativa', args: any[], {onProgresso}) -> Promise<any>`: os argumentos vão em JSON e voltam do Python com `json.dumps`.
  - `F2.motor.dxf(json: string) -> Promise<string>`: chama `rodar` de `desenho_dxf` (carregado sob demanda com micropip e ezdxf, como na v1: primeiro `../modelo/ezdxf-1.4.5-py3-none-any.whl` quando em http(s), depois `ezdxf` do PyPI).
- **Mensagens do worker:**
  - entrada: `{tipo:'iniciar', embutidos}`, `{tipo:'chamar', id, funcao, args}`, `{tipo:'dxf', id, json}`;
  - saída: `{tipo:'status', msg}`, `{tipo:'pronto'}`, `{tipo:'progresso', id, solo, fracao}`, `{tipo:'ok', id, resultado}`, `{tipo:'erro', id, erro}`.
- **Timeout:** 90 s por chamada. Ao estourar, a promessa rejeita com `"Cálculo excedeu 90 s"` e `iniciar()` cria um worker novo.

- [ ] **Step 1: Testes** (`pyodide_util.js` carrega o pyodide do npm, aplica a mesma rotina de gravação e importação do worker e expõe `chamar`)

```js
test('verificar no pyodide = golden do 1A', async () => {
  const r = await chamarPy('verificar', [caso('tubulao_sem_base_1')]);
  assertQuaseIgual(r, golden('tubulao_sem_base_1'));
});
test('dimensionar devolve adotada e progresso', async () => {
  const fr = []; const r = await chamarPy('dimensionar', [caso('sapata_1')], p => fr.push(p.fracao));
  assert.ok(r.solos.I.adotada); assert.equal(Math.max(...fr), 1);
});
test('timeout reinicia o worker', async () => {          // worker falso que nunca responde
  const m = criarMotorComWorkerFalso({timeoutMs: 50});
  await assert.rejects(m.chamar('verificar', [{}]), /excedeu/); assert.equal(m.reinicios, 1);
});
```

`criarMotorComWorkerFalso` é uma fábrica exportada por `motor.js` (`F2.motor._criar({Worker, timeoutMs})`) para injetar a classe do worker. O worker real e o falso usam o mesmo protocolo.

- [ ] **Step 2: Rodar e ver falhar** — `npm test` → FAIL
- [ ] **Step 3: Implementar**
- [ ] **Step 4: Rodar** — `npm test` → PASS
- [ ] **Step 5: Commit** — `git commit -m "2.0: motor Python no Web Worker com Pyodide"`

---

### Task 4: Estado do projeto e abertura de projetos da v1

**Files:** Create `2.0/app/estado.js`, `2.0/tests_js/estado.test.js`, `2.0/tests_js/fixtures/projeto_v1.json` (sintético, montado com os padrões da v1 e duas torres)

**Interfaces:**
- Produces `F2.estado`:
  - `padrao() -> Estado`
  - `serializar(e) -> string` (envelope v2)
  - `abrir(texto) -> {estado, avisos[]}`
  - `deV1(estadoV1) -> Estado`
  - `salvarLocal(e)` / `carregarLocal()`, com a chave `fundacoes_app_v2`.
- **Estado v2:**
  ```
  {versao: 2,
   linhas: [{id, nome}],
   torres: [{id, nome, linhaId, tips: [tipId], stub: {...v1}, geom: {...v1},
             cargas: {ort: {compressao: [Hip], tracao: [Hip]}, ret: {...}}, sistema: 'ort'|'ret', fornecedor: ''}],
   tipificacoes: [{id, nome, solos: [{nome, gamma_kgf_m3, phi_graus, coesao_kgf_m2, aderencia_kgf_cm2, submerso}]}],
   fund: {[torreId]: {[tipId]: {[solo]: {tipo: 'tsb'|'tcb'|'sap', modo: 'dimensionar'|'verificar',
                                         geometria: {...v1 por tipo} | null, adotada: {...} | null, escolhaManual: bool,
                                         sap: {sigma_adm, solo_cimento, gamma_sc, gmin, gmax, barra_base_mm, barra_fuste_mm, barras_extra_base},
                                         afl: {min, max}}}}},
   padrao: <padrao_araxa.json>,
   alteracoes: {[caminho]: {padrao, valor}},
   avancado: bool,
   doc: {...v1 doc},
   codigosFornecedor: {[fornecedor]: {[codigo]: 'vento'|'construcao'}}}
  ```
  `Hip = {hipotese, descricao, tipo_carga: 'vento'|'construcao'|null, vertical_kgf, transversal_kgf, longitudinal_kgf}`.
- **Conversão v1 → v2.** Toda geometria digitada da v1 entra com `modo: 'verificar'`.
  - `fund[torreId]` da v1: `geoT` vira tsb, `tb.geoT` vira tcb e `sap.solos` vira sap. O `tipo` vem de `fundTipo` global.
  - `mat` e `fund[].arm` vão para `padrao`, registrando em `alteracoes` o que diferir do Padrão ARAXA.
  - As hipóteses v1 entram com `tipo_carga: null` e `descricao: ''`.
  - Aplicar também as migrações da própria v1 (`restaurar`/`normT`): `solos` top-level → `tipificacoes[tp1]`; `compressao`/`tracao` top-level → `cargas.ort`; `linhaId` e `tips` padrão.

- [ ] **Step 1: Testes**

```js
test('projeto v1 abre em modo verificar com a geometria digitada', () => {
  const {estado} = abrir(lerFixture('projeto_v1.json'));
  const s = estado.fund.t1.tp1.I;
  assert.equal(s.modo, 'verificar'); assert.equal(s.geometria.diametro_m, 0.7); assert.equal(s.geometria.comprimento_enterrado_m, 7.3);
});
test('hipóteses da v1 chegam sem tipo de carga', () => {
  const {estado} = abrir(lerFixture('projeto_v1.json'));
  assert.ok(estado.torres[0].cargas.ort.compressao.every(h => h.tipo_carga === null));
});
test('material diferente do padrão vira alteração', () => {
  const {estado} = abrir(lerFixture('projeto_v1.json'));          // fixture com fck 30
  assert.deepEqual(estado.alteracoes['materiais.fck_mpa'], {padrao: 25, valor: 30});
});
test('ida e volta v2', () => { const e = padrao(); assert.deepEqual(abrir(serializar(e)).estado, e); });
```

- [ ] **Step 2–4:** ver falhar → implementar → `npm test` PASS
- [ ] **Step 5: Commit** — `git commit -m "2.0: estado do projeto, salvar/abrir e conversão de projetos v1"`

---

### Task 5: Importação de cargas (.xlsx e .csv) com tipo de carga

**Files:** Create `2.0/app/importacao.js`, `2.0/vendor/xlsx.full.min.js`, `2.0/tests_js/importacao.test.js`

**Interfaces:**
- Consumes: `F2.formato.num`; SheetJS (`XLSX`) no navegador; no Node, `require('../vendor/xlsx.full.min.js')`.
- Produces `F2.importacao`:
  - `lerArquivo(nome: string, conteudo: ArrayBuffer|string) -> Linha[]`: `.csv` é lido como texto (separador `;` e decimal vírgula, com ou sem BOM); `.xlsx`, pela primeira aba.
  - `interpretar(linhas, {codigosFornecedor, fornecedor}) -> Conferencia`
  - `aplicar(estado, conferencia) -> estado`: grava as hipóteses em `torres[].cargas[sistema]` e o mapa código → tipo em `codigosFornecedor[fornecedor]`.
  - `modeloXlsx() -> ArrayBuffer`: o modelo para baixar.
- **Modelo:**
  - topo: `Unidade` (kgf|tf|kN), `Sistema` (Ortogonais|Retangulares) e `Fornecedor`;
  - cabeçalho: `Torre | Hipótese | Descrição | Tipo (Compressão|Tração) | Carga (Vento|Construção) | V | T | L`.
  - A coluna "Carga" é opcional: quando preenchida, prevalece sobre a descrição.
  - Cabeçalhos são reconhecidos sem acento, sem diferenciar maiúsculas e em qualquer ordem.
- **`Conferencia`:** `{unidade, sistema, fornecedor, torres: {[nome]: {compressao: [Hip], tracao: [Hip]}}, problemas: [{linha, msg}], naoClassificadas: [{torre, hipotese}]}`. Todos os valores já em kgf.
- **Classificação** (nesta ordem):
  1. coluna Carga;
  2. palavras na descrição (`vento` → vento; `constru`, `montag`, `manut` → construcao);
  3. `codigosFornecedor[fornecedor][hipotese]`;
  4. se nada servir, `null`, e a hipótese entra em `naoClassificadas`.
- **Conversão de unidade:** 1 tf = 1000 kgf; 1 kN = 101,971621 kgf.

- [ ] **Step 1: Testes**

```js
test('csv com BOM, colunas fora de ordem e linha vazia', () => {
  const csv = '﻿Unidade;tf\nFornecedor;ACME\nHipótese;Torre;V;T;L;Tipo;Descrição\nE4 2;M5SL;44,172;2,675;0,71;Compressão;Vento máximo\n\nA4 12.2;M5SL;18,594;1,681;2,704;Compressão;Montagem\n';
  const c = interpretar(lerArquivo('c.csv', csv), {codigosFornecedor: {}});
  const h = c.torres.M5SL.compressao;
  assert.equal(h[0].vertical_kgf, 44172); assert.equal(h[0].tipo_carga, 'vento'); assert.equal(h[1].tipo_carga, 'construcao');
  assert.deepEqual(c.problemas, []);
});
test('converte tf e kN para kgf', () => { /* 1 tf → 1000; 10 kN → 1019,71621 */ });
test('código já conhecido do fornecedor classifica sem descrição', () => {
  const c = interpretar(linhasSemDescricao, {codigosFornecedor: {ACME: {'A4 12.2': 'construcao'}}, fornecedor: 'ACME'});
  assert.equal(c.torres.M5SL.compressao[0].tipo_carga, 'construcao');
});
test('hipótese sem classificação vai para naoClassificadas e não assume vento', () => { /* tipo_carga === null */ });
test('linha incompleta vira problema e não entra', () => { /* V vazio */ });
test('xlsx do próprio modelo é lido de volta', () => { /* modeloXlsx → lerArquivo → 0 linhas, 0 problemas */ });
```

- [ ] **Step 2: Baixar o SheetJS** (versão estável mais recente de `https://cdn.sheetjs.com/`) para `2.0/vendor/xlsx.full.min.js`, preservando o cabeçalho de licença.
- [ ] **Step 3–5:** ver falhar → implementar → `npm test` PASS
- [ ] **Step 6: Commit** — `git commit -m "2.0: importação de cargas csv/xlsx com tipo de carga por hipótese"`

---

### Task 6: Estado → entrada da API

**Files:** Create `2.0/app/entrada.js`, `2.0/tests_js/entrada.test.js`

**Interfaces:**
- Consumes: `Estado` (Task 4); `F2.formato.num`.
- Produces `F2.entrada.montar(estado, torreId, tipId, {modo: 'verificar'|'dimensionar', solos?: string[]}) -> {entrada, erros: string[]}`.
- **Regras** (replicam `montarEntrada` da v1; ver `v1_referencia/ui.js`, método `montarEntrada`):
  - `tipo`: `tsb` → `tubulao_sem_base`, `tcb` → `tubulao_com_base`, `sap` → `sapata`.
  - Os materiais e as armaduras vêm de `estado.padrao`, já com as alterações:
    - tubulões: `materiais = {fck_mpa, fyk_mpa, gamma_aco, gamma_concreto: gamma_concreto_tubulao, peso_especifico_concreto_kgf_m3, peso_especifico_aco_kgf_m3, cobrimento_cm, coef_geotecnico, coef_estrutural}`;
    - sapata: `materiais = {fck_mpa, fck_kgf_cm2: fck×10, fyk_kgf_cm2: fyk×10, gamma_c: gamma_concreto_demais, gamma_s: gamma_aco, gamma_concreto: peso_esp_concreto, gamma_aco: peso_esp_aco, cob_cm}`, mais `coef_geo`, `coef_estr` e `stub_sapata` (mapeamento do stub como na v1).
  - Hipóteses: incluem `tipo_carga`. Se alguma estiver `null`, entra no `erros` "classifique o tipo de carga de: …" e o cálculo não roda.
  - `modo: 'verificar'` usa a geometria digitada de cada solo. `modo: 'dimensionar'` envia só os afloramentos (`geometrias[solo] = {afloramento_min_m, afloramento_max_m}` e, no tcb, `profundidade_tensao_admissivel`), `grade = estado.padrao.grade` e `solos_dimensionar`.
  - Para cada solo: `afloramentos_cm` de G mín a G máx a cada 10 cm.
  - A tração exige pelo menos uma hipótese? **Não**: o 1A aceita torre sem tração. A compressão exige pelo menos uma.

- [ ] **Step 1: Testes.** Para um estado montado com os dados de `2.0/tests/casos/tubulao_sem_base_1.json`, `sapata_1.json` e `tubulao_com_base_1.json`, `montar(..., {modo: 'verificar'})` gera a mesma `entrada` do caso (comparação profunda, ignorando `nome_torre`), e `montar(..., {modo: 'dimensionar'})` não envia D nem L. Mais dois casos: `tipo_carga null bloqueia` e `sem tração monta sem erro`.
- [ ] **Step 2–4:** ver falhar → implementar → `npm test` PASS
- [ ] **Step 5: Commit** — `git commit -m "2.0: montagem da entrada da API a partir do projeto"`

---

### Task 7: Figuras de corte e planta

**Files:** Create `2.0/app/figuras.js`, `2.0/tests_js/figuras.test.js`

**Interfaces:**
- Produces `F2.figuras.doRun(run) -> {[solo]: {corte: svgString, planta: svgString}}`: é a `figurasRelatorio` da v1. Os métodos `corteKit`, `esquema`, `esquemaSap`, `planta`, `plantaSap` e `figurasRelatorio` estão em `v1_referencia/ui.js`. Porte trocando `this.` por funções do módulo e montando o SVG como string, em vez de elementos React.
- Números nos rótulos com `F2.formato.fmt`.

- [ ] **Step 1: Testes.** Para cada tipo, `doRun(runDoGolden)` devolve SVG válido (começa com `<svg`, contém `viewBox`) com o diâmetro, o L ou o A formatados em pt-BR (`"0,80"`, `"5,00"`).
- [ ] **Step 2–4:** ver falhar → portar → `npm test` PASS
- [ ] **Step 5: Commit** — `git commit -m "2.0: figuras de corte e planta para a memória"`

---

### Task 8: Saídas — memória (PDF/Word), DXF e .xlsx

**Files:** Create `2.0/app/saidas.js`, `2.0/app/relatorio20.js` (cópia de `modelo/relatorio.js`), `2.0/tests_js/saidas.test.js`

**Interfaces:**
- Consumes: `F2.motor.chamar('verificar', …)` e `F2.motor.dxf`; `F2.entrada`; `F2.figuras`; `window.DxfFundacao(run, doc, geom, rodar)` de `../modelo/dxf.js`; `XLSX`.
- Produces `F2.saidas`:
  - `run(estado, torreId, tipId) -> Promise<Run>`: monta a entrada **com as geometrias adotadas ou digitadas** e chama `verificar`. O resultado é `{ft: 'tsb'|'tcb'|'sap', tipo, torreNome, entrada, res, tipNome, sistema, linhaNome, extras20: {alteracoes, escolhas, tiposCarga}}`, o mesmo formato do `run` da v1.
  - `memoriaHtml(run, doc) -> string` (`RelatorioTubulao` de `relatorio20.js`)
  - `memoriaDocx(run, doc) -> Promise<Blob>`
  - `dxf(run, doc, geom) -> Promise<string>`
  - `xlsx(run) -> ArrayBuffer`
- **`relatorio20.js`:** igual ao da v1, mais uma seção "Critérios da 2.0" com três listas:
  1. valores diferentes do Padrão ARAXA (`extras20.alteracoes`: padrão → usado);
  2. soluções adotadas manualmente (`extras20.escolhas`);
  3. tipo de carga e fator da borda por hipótese da sapata (`tiposCarga`: vento 1,3 / construção 1,0).

  Números com `F2.formato.fmt`. O `docx` já vem carregado por `<script src="../modelo/docx.iife.js">`, e o `relatorio.js` aceita `window.docx` existente.
- **`.xlsx`:** uma aba "Resumo" (por solo: tipo, D/L ou A/a/La/Lb/Lf, FS por verificação, N1, N2, concreto, aço) e uma aba "Quantitativos". As células numéricas ficam com tipo número e formato `#,##0.00`.

- [ ] **Step 1: Testes** (no Node, com `relatorio20.js` carregado num `vm` com `window` falso; `verificar` pelo pyodide da Task 3)

```js
test('memória traz números pt-BR e a seção da 2.0', async () => {
  const html = memoriaHtml(await runDe(caso('sapata_1')), {});
  assert.match(html, /Critérios da 2\.0/); assert.match(html, /\d,\d{2}/); assert.doesNotMatch(html, /\d\.\d{2} m/);
});
test('xlsx com células numéricas', async () => { /* lê de volta com XLSX: typeof cell.v === 'number' em FS */ });
```

- [ ] **Step 2–4:** ver falhar → implementar → `npm test` PASS
- [ ] **Step 5: Commit** — `git commit -m "2.0: memória de cálculo, DXF e xlsx a partir do run"`

---

### Task 9: A tela (layout C1, etapas, Padrão ARAXA, resultados)

**Files:** Create `2.0/index.html`, `2.0/estilos.css`, `2.0/app/tela.js`, `2.0/tests_js/tela.test.js`

**Interfaces:**
- Consumes: todos os módulos acima.
- Produces: a página. Funções puras exportadas para teste:
  - `F2.tela.textoMotivo(motivo, tipo) -> string`
  - `F2.tela.linhasResultado(resultadoSolo) -> [{rotulo, D, L, concreto, aco, fsMin, governa, situacao}]`
  - `F2.tela.etapasConcluidas(estado) -> {torre, cargas, solos, resultados}`
- **Ordem dos scripts no `index.html`:** `../modelo/docx.iife.js`, `../modelo/dxf.js`, `vendor/xlsx.full.min.js`, `app/embutidos.js`, `app/formato.js`, `app/motor.js`, `app/estado.js`, `app/importacao.js`, `app/entrada.js`, `app/figuras.js`, `app/relatorio20.js`, `app/saidas.js`, `app/tela.js`.
- **Etapas e telas** (layout do mockup C1 aprovado: menu claro à esquerda, cartões brancos):
  - **Torre:** linha, torre, stub e `geom`; afloramentos G mín e G máx por solo.
  - **Cargas:**
    - botões "Baixar modelo" e "Importar .xlsx/.csv";
    - tela de conferência: tabela por torre com Hipótese, Descrição, **Tipo de carga** (seletor), Origem (coluna, descrição, código do fornecedor), V, T e L em kgf. As não classificadas ficam destacadas, e os problemas são listados;
    - botões "Confirmar" e "Cancelar";
    - edição manual das hipóteses, como na v1.
  - **Solos:**
    - parâmetros por tipificação;
    - para cada solo: tipo de fundação (`tsb`/`tcb`/`sap`) e modo (Dimensionar | Verificar geometria). Com Verificar, aparecem os campos da geometria;
    - na sapata, os campos de `sap`.
  - **Resultados:**
    - botão "Dimensionar", com barra de progresso por solo;
    - por solo, o cabeçalho "Torre · Solo · Tipo", a tabela de opções (adotada destacada; alternativas que completam em segundo plano via `completar_alternativa`, mostrando "calculando…" e não adotáveis até terminar);
    - "Adotar opção selecionada" grava `escolhaManual: true`;
    - linha "Hipóteses que governam";
    - aviso vermelho de "não atende" com `textoMotivo`;
    - botão "Redimensionar" nos solos em modo verificar.
  - **Desenho e Memória:** pré-visualizar, imprimir/PDF, Word, DXF e `.xlsx`.
- **Padrão ARAXA:** cartão "Critérios (Padrão ARAXA)" com os campos travados e a chave "Modo avançado". Valor alterado ganha borda turquesa e a dica "padrão: X".
- **Texto do motivo**, exemplo exato para `{codigo: 'nao_atende', verificacao: 'arrancamento', fs: 0.92, geometria: {diametro_m: 1.2, comprimento_enterrado_m: 12}, sugestao: 'tubulao_com_base'}` em `tsb`: `"Até L = 12,00 m o arrancamento governa (FS 0,92 com D 1,20 e L 12,00). Considere tubulão com base."` Para os códigos de `NaoAtende`, use frases curtas por código (por exemplo `esbeltez_90` → "Fuste esbelto demais (λ > 90) para o método disponível.").
- **Salvamento:** automático no `localStorage` a cada alteração (com atraso de 400 ms); botões Salvar e Abrir projeto, com Ctrl+S e Ctrl+O.

- [ ] **Step 1: Testes** das funções puras (`textoMotivo` com o exemplo exato acima; `linhasResultado` formata `fsMin` como `"1,04"`; `etapasConcluidas` só marca cargas quando não há hipótese sem tipo).
- [ ] **Step 2–4:** ver falhar → implementar → `npm test` PASS
- [ ] **Step 5: Verificação manual no navegador** (registrar no ledger o que foi visto):
  1. abrir `2.0/index.html` por `file://`, importar um CSV de exemplo com hipóteses A… e E…, confirmar os tipos e dimensionar um tubulão e uma sapata;
  2. abrir o projeto v1 de exemplo, verificar e redimensionar;
  3. gerar PDF, Word, DXF e xlsx e abrir cada arquivo.
- [ ] **Step 6: Commit** — `git commit -m "2.0: tela C1 com etapas, Padrão ARAXA, importação e resultados"`

---

### Task 10: Ponta a ponta e publicação lado a lado

**Files:** Create `2.0/tests_js/ponta_a_ponta.test.js`; Modify `2.0/tests/test_embutidos.py` (nenhuma mudança de regra; só rodar `embutir.py`)

**Interfaces:** Consumes todos os módulos.

- [ ] **Step 1: Teste**: CSV de exemplo → `importacao.interpretar` → `aplicar` → `entrada.montar` (dimensionar) → `chamarPy('dimensionar')` → adotar → `saidas.run` → `memoriaHtml`. A memória contém o D e o L adotados formatados em pt-BR, e o fator 1,0 aparece na hipótese "Montagem" da sapata.
- [ ] **Step 2: Rodar tudo**: `python -X utf8 -m pytest 2.0/tests -q` e `cd 2.0 && npm test` → os dois PASS.
- [ ] **Step 3: Commit** — `git commit -m "2.0: teste de ponta a ponta da tela"`

## Depois deste plano

A versão 2.0 fica acessível em `.../2.0/index.html`, ao lado da v1. A troca do `index.html` da raiz e a publicação ficam para depois da validação da engenheira. O custo SINAPI é a etapa 2.
