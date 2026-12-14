# Tipificação da LT (base) + perfil + radar — Plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Importar a aba "Tipif." da planilha de tipificação para o programa, mostrar as torres (tabela ligada aos
cálculos salvos), desenhar o perfil da linha e acrescentar o radar das soluções na aba Comparar.

**Architecture:** A leitura do Excel é Python (openpyxl) num motor auxiliar `motor/tipificacao_lt.py`, carregado no
Pyodide como o motor do DXF — assim a lógica de leitura é testável com pytest. A tela recebe um JSON de torres e guarda
em `state.tipifLT[linhaId]`; tabela, perfil e radar são JS em `fonte_v1/tela.html`.

**Tech Stack:** Python 3.13/Pyodide 0.26 + openpyxl; pytest; JS (React sem JSX) em `fonte_v1/tela.html`; esprima para
checar sintaxe (sem Node aqui).

**Spec:** `docs/superpowers/specs/2026-12-14-tipificacao-da-lt-design.md`

## Global Constraints

- Não importar a aba "Parâmetros": o código da fundação (`<ESTRUTURA>-<TIPO>-<SOLO>`, ex. `M5AM-TB-IV`) liga a torre à
  Série de estruturas e aos Solos típicos do programa. Tipos calculados: `T` → `tsb`, `TB` → `tcb`, `S` → `sap`; outros
  (BAR, BARM, TM, TBM, TARE, SPM, VL…) ficam sem cálculo ("tipo não calculado").
- Dados do cliente ficam locais: a planilha real (`2.0/referencia/`, ignorada pelo git) nunca é copiada nem commitada;
  testes usam uma planilha sintética gerada no próprio teste.
- Nenhum motor de fundação muda; nenhum número de cálculo muda (todos os testes atuais e `validar.py` seguem passando).
- `index.html` aberto do disco continua funcionando; projetos salvos antes abrem (tipifLT ausente = vazio).
- Visual pelo `docs/DESIGN-SYSTEM.md` (busca, filtros, selos, estado vazio explicativo; cores/raios do programa).
- JS: esprima no método inteiro de toda função alterada; `motor/tests/test_tela_estrutura.py` passando; nada de `//` no
  meio de linha que continua. Build: `fonte_v1/montar.py`, `motor/embutir.py`, `montar.py --conferir`.
- Commits com `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; nunca push.

## Review Focus

1. Planilha com colunas em outra ordem ou com uma coluna a menos (outra LT, outra revisão): a leitura acha as colunas
   pelo cabeçalho; coluna ausente → campo vazio e aviso, não erro — Task 1 testa uma planilha com colunas trocadas.
2. Torre sem sondagem / NSPT "-" / "IMPENETRÁVEL" / NA "SECO": vira `null`/texto, nunca quebra — Task 1.
3. Arquivo que não é a tipificação (sem aba "Tipif.") ou `.xls` antigo: mensagem clara na tela — Task 1 (erro do
   motor) + Task 3 (mensagem).
4. Linha (LT) diferente: cada LT guarda a sua tipificação; trocar a LT no seletor não mistura torres — Task 3.
5. Muitas torres (298+): tabela e perfil continuam rápidos (perfil com rolagem horizontal; tabela com paginação
   simples ou virtualização leve) — Task 3/4.

---

### Task 1: Motor de leitura da tipificação (Python, testado)

**Files:** Create `motor/tipificacao_lt.py`, `motor/tests/test_tipificacao_lt.py` (planilha sintética criada com
openpyxl dentro do teste).

**Interfaces (produz):**
- `ler_tipificacao(conteudo: bytes) -> dict` → `{"torres": [...], "avisos": [str], "aba": "Tipif."}`.
- Cada torre: `{"seq": int, "numero": str ("1/1"), "e": float, "n": float, "estrutura": str, "extensao": str|None,
  "boletim": str|None, "dist_sondagem_m": float|None, "solo": str|None, "solo_caracteristico": str|None,
  "na": float|str|None ("SECO" fica texto), "prof_m": float|None, "nspt": [{"prof_m": float, "golpes": int|str}],
  "fundacoes": {"mastro"|"estai"|"autoportante": {"principal": {"codigo","prof_m"}|None, "alt1": ..., "alt2": ...}},
  "progressiva_m": float, "z_terreno_m": float|None}`.
- `decompor_codigo(codigo: str) -> {"codigo","estrutura","tipo","solo","ft": "tsb"|"tcb"|"sap"|None}`;
  `"-"`/vazio → `None`.
- `rodar(entrada_json: str) -> str` com entrada `{"arquivo_b64": "..."}` (para a tela).
- Colunas achadas pelo cabeçalho (linhas 1–2 da aba "Tipif."): N°, N° Da estrutura, E, N, Estrutura, Extensão,
  N° Boletim, Distância, Solo, Solo Característico, NA, Prof. (m), as colunas de NSPT (cabeçalho numérico "1,5"…),
  e o bloco das fundações **com profundidade** (grupos "Mastro", "Estai", "Autoportante" cujas colunas alternam
  código / "Prof."). Progressiva = soma das distâncias entre coordenadas E/N consecutivas (primeira = 0).
  Z do terreno: aba "Ensaios", coluna "Zterreno (m)", casando por "N° Da estrutura" (se a aba existir).
- Abrir com `openpyxl.load_workbook(io.BytesIO(conteudo), read_only=True, data_only=True)`; aba ausente →
  `ValueError("A planilha não tem a aba 'Tipif.'")`.

- [ ] Testes: `test_le_torres_e_colunas` (3 torres sintéticas → campos acima), `test_colunas_em_outra_ordem`,
  `test_valores_vazios_e_texto` ("-", "SECO", "IMPENETRÁVEL"), `test_decompor_codigo` (`M5AM-TB-IV` → tcb/IV;
  `M5AM2-T-I` → tsb, estrutura `M5AM2`; `M5EL-BARM-VI` → ft None; `-` → None), `test_progressiva`,
  `test_sem_aba_tipif`, e `test_planilha_real` que só roda se `2.0/referencia/01-CCCC-TIPIFICAÇÃO.xlsm` existir
  (298 torres; primeira `0/1` M5AT; `1/1` com principal de mastro `M5EL-BARM-VI`).
- [ ] FAIL → implementar → PASS; suíte inteira PASS. Commit.

### Task 2: Motor auxiliar no navegador

**Files:** Modify `motor/embutir.py` (motor auxiliar com entrada própria no manifesto: cria a entrada se não existir,
uuid fixo `7a1d0c55-71f0-4c1e-9b1a-71b0a1f1e0aa`, global `MOTOR_TIPIFICACAO_LT`), `fonte_v1/tela.html` (`<script src>`
desse uuid no template, ao lado do de `desenho_dxf`; em `initPy` acrescentar o auxiliar `{ k: 'tipif', pkgs: ['micropip'],
init: <instala openpyxl: tenta pyodide.loadPackage('openpyxl') e, se falhar, micropip.install('openpyxl')>, code:
await this.lerMotor('tipificacao_lt.py', 'MOTOR_TIPIFICACAO_LT') }`, como o `dxf`, sem aparecer nas abas de fundação).
Test: `motor/tests/test_embutir_aux.py` (o `index.html` contém a entrada do uuid e o código decodificado começa com
`// Gerado a partir de tipificacao_lt.py`).

- [ ] `embutir.py` e `montar.py`; `--conferir` OK; esprima em `initPy`; teste PASS. Commit.

### Task 3: Tela "Tipificação da LT" (base)

**Files:** Modify `fonte_v1/tela.html`.

- Menu: novo item `['tipifLT', 'Tipificação da LT', n]` logo depois de "Dimensionamento" (decisão da usuária, 14/12); título/subtítulo próprios.
- Estado: `tipifLT: { [linhaId]: { arquivo, importadoEm, torres, avisos } }` incluído no projeto salvo; ausente = `{}`.
- Botão "Importar planilha de tipificação (.xlsx/.xlsm)" → lê o arquivo (FileReader → base64) → `rodarMotor('tipif',
  JSON)`; erro do motor vira aviso na tela (texto do erro). Estado vazio explica o que importar.
- Tabela (paginada de 50 em 50): N° · estrutura · progressiva (km) · solo característico · NA · NSPT máx ·
  fundação principal (autoportante, ou mastro/estai nas estaiadas) · alternativas I e II · selo do cálculo.
- Selo do cálculo para cada código com `ft`: procura em `state.runs` o cálculo mais recente com `torreNome ===
  estrutura`, `ft` igual e o solo presente em `res.resultados[solo]`; mostra "atende"/"não atende" (situação do solo)
  e o FS mínimo; sem cálculo → "sem cálculo"; `ft` null → "tipo não calculado".
- Busca por número/estrutura; filtros por estrutura, solo característico e tipo de fundação principal; total exibido.
- [ ] esprima nos métodos novos/alterados; `test_tela_estrutura` (acrescentar a aba nova à lista de abas se for
  um bloco `sc-if`); build e `--conferir`. Checklist para a usuária no navegador. Commit.

### Task 4: Perfil da linha

**Files:** Modify `fonte_v1/tela.html`.

- Aba "Perfil" dentro da Tipificação da LT (ao lado de "Torres").
- SVG com rolagem horizontal: eixo x = progressiva; terreno pela `z_terreno_m` onde houver (interpolado), senão
  linha reta; cada torre = símbolo + quadrado na cor do tipo da fundação principal (tsb, tcb, sap, outros = cinza);
  faixa de NSPT embaixo (barra por torre com cor pela média dos golpes até 6 m); etiqueta própria ao passar o mouse
  (mesma técnica do `GrafZoom`): número, estrutura, solo, principal e alternativas I/II, selo do cálculo.
- Filtros iguais aos da tabela; marcar no perfil as torres filtradas.
- [ ] esprima; build; `--conferir`. Checklist. Commit.

### Task 5: Radar na aba Comparar

**Files:** Modify `fonte_v1/tela.html`.

- Na comparação dos cálculos marcados: seletor de solo e radar com eixos Compressão, Arrancamento, Tombamento
  (FS do autor no relatório), Cisalhamento (N2: `fs_cisalhamento` ou (Vc+Vsw)/Vd na sapata), Folga do stub
  (`stubRecob(...).min` normalizado por 100 mm) e Economia (menor concreto do solo ÷ concreto do cálculo); escala até 2,
  círculo tracejado em 1,0; uma cor por cálculo; tabela ao lado com FS mínimo, concreto e situação.
- [ ] esprima; build; `--conferir`. Checklist. Commit.
