# Motores por autor — Etapa 1: base comum + tubulão sem base — Plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Criar o contrato único de autor e migrar o tubulão sem base inteiro (geotecnia e estrutura) para motores por autor,
com o motor do tipo como maestro e a aba de comparação lendo a lista do motor — sem mudar nenhum número.

**Architecture:** Cada autor é um `calculo.py` que se registra num `REGISTRO` comum (`motor/autores/_base.py`) com metadados e
uma função `calc_<tipo>_<esforço>_<método>(pacote: dict) -> dict`. Os arquivos continuam sendo concatenados antes do motor
(navegador) ou carregados com `exec` (Python), então os nomes são únicos por convenção. O motor do tipo monta o pacote
(dados simples), roda os autores na ordem das dependências e copia os `campos` do autor padrão para as chaves que tela,
relatório, DXF e busca já leem.

**Tech Stack:** Python 3.13 (local) e Pyodide 0.26 (navegador), numpy; pytest para os testes locais; JavaScript da tela em
`fonte_v1/tela.html` (sem testes automáticos de JS — não há Node nesta máquina).

**Spec:** `docs/superpowers/specs/2026-12-11-motores-por-autor-design.md`

**Etapas seguintes (planos próprios, mesma receita):** Etapa 2 — tubulão com base (inclui armadura da base, se o relatório
tiver); Etapa 3 — sapata (deslizamento, base, punção). Até lá, `tombamento_cap15/comum/autores_tombamento` continua
existindo porque o tubulão com base ainda a usa.

## Global Constraints

- Nenhum número muda: a saída de `rodar()` para os exemplos existentes é igual antes e depois (tolerância relativa 1e-9),
  exceto as chaves novas (`autores`) e a chave removida no tubulão sem base (`autores_tombamento`).
- Todos os `validar.py` existentes passam **sem** `--gravar`; `esperado.json` existentes não são alterados.
- `index.html` aberto direto do disco continua calculando (cópia embutida via `motor/embutir.py`).
- Erro no autor padrão → o solo vai para `erros` (como hoje). Erro em outro autor → `{"erro": "<Tipo>: <msg>"}` só nele.
- N1: o padrão é a envoltória (ou o ábaco se a entrada trouxer `metodo_n1 = "abaco"`, como hoje); o ábaco é sempre
  calculado também, com situação `"informativo"` e `relatorio: False` (não pode ir para o relatório).
- Rótulo do ábaco na tela: **"informativo — conferência com a planilha"**.
- Fluxo de build: `python -X utf8 fonte_v1/montar.py` e `python -X utf8 motor/embutir.py`. Nunca push/publicar.
- Commits terminam com `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Solo sem coesão ou sem atrito** (c = 0 ou φ = 0): Winkler argiloso/arenoso devolve `nao_aplica` com o mesmo texto de
   hoje, e a aba mostra "não se aplica" — teste em Task 5.
2. **Cálculo salvo antes desta mudança** (tem `autores_tombamento`, não tem `autores`): a aba abre com os autores de antes
   — verificação manual em Task 9 (sem Node).
3. **Entrada com `metodo_n1 = "abaco"`**: os campos N1 da linha vêm do ábaco, como hoje; a envoltória aparece no cartão —
   teste em Task 7.
4. **Solo desmarcado no meio da tipificação** (ordem original preservada em `fatores_solo`): o pacote carrega a `ordem`
   original — teste em Task 3.
5. **Autor não padrão lançando exceção**: o solo continua em `resultados`, só aquele autor com `erro` — teste em Task 2.

---

## Estrutura de arquivos

- Create `motor/autores/_base.py` — REGISTRO, `registrar`, `obj`, `executar`, arredondamentos Excel, execução isolada.
- Create `motor/tests/conftest.py`, `motor/tests/test_base.py`, `motor/tests/test_regressao_tsb.py`,
  `motor/tests/test_autores_tsb.py`, `motor/tests/golden/tsb_*.json`.
- Modify `motor/tubulao_sem_base.py` — `montar_pacote`, `rodar_autores`, wrappers antigos, `rodar`.
- Modify os três `calculo.py` de `motor/autores/tubulao_sem_base/*` e os de `tombamento_cap15/broms_livro`, `/winkler`.
- Create `motor/autores/tubulao_sem_base/estrutura_comum/calculo.py` (helpers estruturais movidos do motor),
  `.../estribos_n2/`, `.../armadura_fuste_envoltoria/`, `.../armadura_fuste_abaco/` (cada um com `calculo.py`,
  `LEIAME.md`, `validar.py`, `esperado.json`, `pacote.json`).
- Modify `motor/embutir.py` (`PARTES`), `fonte_v1/tela.html` (`MOTORES.partes`, `autoresCat`), `motor/autores/LEIAME.md`.

---

### Task 1: Rede de segurança — golden da saída completa do tubulão sem base

**Files:**
- Create: `motor/tests/conftest.py`, `motor/tests/test_regressao_tsb.py`, `motor/tests/golden/` (gerado)

**Interfaces:**
- Produces: fixture/função `rodar_tsb(caminho_exemplo: Path) -> dict` (carrega `motor/tubulao_sem_base.py` com
  `importlib`, como `motor/autores/_validar.py::rodar`); `comparar(a, b, ignorar: set[str]) -> list[str]` (caminhos que
  diferem, tolerância rel 1e-9, ignorando chaves com esses nomes em qualquer nível).
- Exemplos cobertos: os 3 `exemplo.json` de `motor/autores/tubulao_sem_base/*/` e
  `motor/autores/tombamento_cap15/{broms_livro,winkler}/exemplo_tubulao_sem_base.json` (deduplicar arquivos idênticos).

- [ ] **Step 1:** Script `motor/tests/gerar_golden_tsb.py` grava `golden/tsb_<pasta>.json` com a saída de `rodar` para cada
  exemplo **no código atual** (antes de qualquer mudança), e também `golden/tsb_abaco.json` (1º exemplo com
  `metodo_n1 = "abaco"`). Rodar: `python -X utf8 motor/tests/gerar_golden_tsb.py`.
- [ ] **Step 2:** `test_saida_igual_ao_golden[exemplo]` — `comparar(rodar_tsb(ex), golden, ignorar={"autores", "autores_tombamento"}) == []`.
- [ ] **Step 3:** Rodar `python -m pytest motor/tests -q` → PASS (código ainda não mudou).
- [ ] **Step 4:** Commit `1.1 motores: golden da saída do tubulão sem base`.

### Task 2: Base comum dos autores

**Files:**
- Create: `motor/autores/_base.py`, `motor/tests/test_base.py`

**Interfaces:**
- Produces (todos no espaço global, pois o arquivo é concatenado/`exec`):
  - `REGISTRO: list[dict]` — criado só se ainda não existir (`if "REGISTRO" not in globals()`).
  - `registrar(meta: dict, fn) -> dict` — meta obrigatória: `id` (ex. `"tsb.tombamento.broms_planilha"`), `esforco`
    (`compressao|arrancamento|tombamento|deslizamento|armadura_fuste|estribos|armadura_base|puncao`), `tipos`
    (lista de `tubulao_sem_base|tubulao_com_base|sapata`), `nome`, `fonte`, `situacao`
    (`"validado (planilha)"|"método novo, validar"|"informativo"`), `padrao: bool`, `relatorio: bool`, `ordem: int`,
    `precisa: list[str]` (chaves de `pacote["estrutural"]`, ex. `["Mu_n1_kgfm"]`). Reregistrar o mesmo `id` substitui.
    Guarda `fn` em `meta["fn"]`; devolve `meta`.
  - `autores_de(tipo: str, esforco: str) -> list[dict]` ordenados por `ordem`.
  - `obj(d)` — `SimpleNamespace` recursivo (listas de dicts viram listas de namespaces).
  - `executar(meta: dict, pacote: dict) -> dict` — chama `meta["fn"](pacote)`; acrescenta `resultado["autor"]` = meta sem
    `fn`; exceção → `{"autor": ..., "erro": f"{type(ex).__name__}: {ex}"}` (não propaga).
  - `arred_excel`, `arred_cima_excel`, `arred_baixo_excel`, `_quantidade` — cópia **literal** de
    `motor/tubulao_sem_base.py:31-53`.
  - `rodar_isolado(caminho_calculo: str, caminho_pacote: str) -> dict` — `exec` de `_base.py` e do `calculo.py` num dict
    novo, executa o(s) autor(es) que esse arquivo registrou e devolve `{id: resultado}`.
- Formato do resultado de um autor (contrato): `fs: float|None`, `atende: "ATENDE"|"NÃO ATENDE"|"NA"`,
  `hipotese: str` (a que governa), `hipoteses: list[dict]`, `detalhe: dict`, `passos: list[str]`,
  `campos: dict` (chaves antigas que o motor copia para a linha quando o autor é o padrão), e opcionalmente
  `nao_aplica: str`, `erro: str`, `informacao: str`.

- [ ] **Step 1:** Testes: `test_registrar_e_listar_por_ordem`, `test_registrar_mesmo_id_substitui`,
  `test_obj_recursivo` (`obj({"a": {"b": 1}, "l": [{"c": 2}]}).a.b == 1` e `.l[0].c == 2`),
  `test_executar_captura_erro` (fn que lança `ValueError("x")` → `res["erro"] == "ValueError: x"` e `res["autor"]["id"]`),
  `test_arred_excel_meio_para_cima` (`arred_excel(2.675, 2) == 2.68`, `arred_excel(-1.5) == -2`).
- [ ] **Step 2:** Rodar → FAIL. **Step 3:** Implementar. **Step 4:** Rodar `python -m pytest motor/tests -q` → PASS.
- [ ] **Step 5:** Commit `1.1 motores: base comum dos autores (registro, contrato, execução)`.

### Task 3: Pacote e maestro no motor do tubulão sem base

**Files:**
- Modify: `motor/tubulao_sem_base.py` (topo: carregar `autores/_base.py` como primeira parte; `rodar`)
- Create: `motor/tests/test_autores_tsb.py`

**Interfaces:**
- Consumes: Task 2.
- Produces em `motor/tubulao_sem_base.py`:
  - `PARTES` começa com `'autores/_base.py'`.
  - `_dados(o) -> dict` — `dataclasses.asdict(o)` + todas as `@property` da classe (ex. `area_m2`, `altura_max_m`,
    `fyd_mpa`, `horizontal_kgf`).
  - `montar_pacote(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, armaduras, ordem, opcoes, estrutural=None) -> dict`
    com chaves `tipo_fundacao="tubulao_sem_base"`, `solo` (+`ordem`), `fatores`, `geometria`, `materiais`,
    `cargas_compressao`, `cargas_tracao`, `armaduras`, `pesos` (= `pesos_tubulao(...)`), `opcoes`
    (`excentricidade_vertical_mm`, `excentricidade_horizontal_mm`, `lancamento_mxmy`, `metodo_n1`), `estrutural` (dict).
  - `rodar_autores(esforco: str, pacote: dict) -> dict[str, dict]` — `{id: executar(meta, pacote)}` para
    `autores_de("tubulao_sem_base", esforco)`; se o resultado do **padrão** tiver `erro`, lança
    `RuntimeError(resultado["erro"])` (o `rodar` já manda o solo para `erros`).
  - `padrao(resultados_esforco: dict) -> dict` — o resultado do autor com `padrao=True` (para N1: o que bate com `opcoes.metodo_n1`).
  - Modo novo em `rodar`: `e["modo"] == "pacotes"` devolve `{solo: pacote}` (usado para gerar os `pacote.json`).

- [ ] **Step 1:** Testes: `test_pacote_tem_dados_derivados` (para o primeiro exemplo: `pacote["geometria"]["area_m2"]`
  igual a `Geometria(...).area_m2`; `pacote["pesos"]` igual a `pesos_tubulao`), `test_pacote_preserva_ordem_original`
  (exemplo com o 1º solo desmarcado: `pacote["solo"]["ordem"]` do 2º solo == 1), `test_pacote_e_json` (`json.dumps` sem erro).
- [ ] **Step 2:** FAIL → **Step 3:** implementar (ainda sem trocar o cálculo em `rodar`) → **Step 4:** PASS, e
  `test_regressao_tsb` continua PASS.
- [ ] **Step 5:** Commit `1.1 motores: pacote e maestro do tubulão sem base`.

### Task 4: Autores geotécnicos da planilha (compressão, tombamento, arrancamento)

**Files:**
- Modify: `motor/autores/tubulao_sem_base/{compressao_terzaghi,tombamento_broms_planilha,arrancamento_biarez}/calculo.py`,
  seus `validar.py` (só se o `extrair` precisar), `motor/tubulao_sem_base.py`.

**Interfaces:**
- Produces: `calc_tsb_compressao_terzaghi(pacote)`, `calc_tsb_tombamento_broms_planilha(pacote)`,
  `calc_tsb_arrancamento_biarez(pacote)` — cada uma registrada com `padrao=True`, `relatorio=True`,
  `situacao="validado (planilha)"`, `ordem=10`. Usam só `_base` (via `obj(pacote["solo"])` etc.) e `pacote["pesos"]`;
  nada do motor geral. `campos` = exatamente o dict que `verificar_compressao` / `verificar_tombamento` /
  `verificar_arrancamento_grenoble` devolvem hoje.
- No motor, os nomes antigos continuam existindo com a mesma assinatura (a busca em `motor/busca/tubulao.py:57-59` os usa):
  `verificar_compressao(solo, geometria, materiais, fatores, cargas_compressao)` monta o pacote e devolve
  `campos` do autor. Idem os outros dois.
- Em `rodar`: `linha["autores"] = {"compressao": ..., "tombamento": ..., "arrancamento": ...}` e `linha.update(campos do padrão)`
  na mesma ordem de hoje (compressão, tombamento, arrancamento).

- [ ] **Step 1:** Testes em `test_autores_tsb.py`: `test_autor_igual_ao_antigo[esforco]` — para cada exemplo e solo,
  `calc_tsb_*(pacote)["campos"] == golden["resultados"][solo]` restrito às chaves do `campos`; `fs` e `atende` coerentes
  (`atende == "ATENDE"` ⇔ campo antigo `"ATENDE"`).
- [ ] **Step 2:** FAIL → **Step 3:** implementar → **Step 4:** PASS + golden + `validar.py` dos três (sem `--gravar`).
- [ ] **Step 5:** Commit `1.1 motores: compressão, tombamento e arrancamento do tubulão sem base como autores`.

### Task 5: Autores do cap. 15 (Broms do livro, Winkler arenoso e argiloso)

**Files:**
- Modify: `motor/autores/tombamento_cap15/broms_livro/calculo.py`, `.../winkler/calculo.py`, `.../broms_livro/validar.py`,
  `.../winkler/validar.py`, `motor/tubulao_sem_base.py`.

**Interfaces:**
- Produces: `calc_tsb_tombamento_broms_livro(pacote)` (`precisa=["Mu_n1_kgfm"]`, `situacao="método novo, validar"`,
  `ordem=20`, `padrao=False`), `calc_tsb_tombamento_winkler_arenoso(pacote)` e `..._argiloso(pacote)` (`ordem=30/31`).
  As funções antigas `broms_livro(...)`, `winkler(...)` e `autores_tombamento(...)` **continuam** (o tubulão com base usa);
  as novas chamam as antigas convertendo o pacote com `obj`. O resultado novo leva em `detalhe` o dict antigo inteiro.
- `nao_aplica` com os textos atuais: `"solo sem coesão (c = 0)"` / `"solo sem atrito (φ = 0)"`.
- Em `rodar` do tubulão sem base: esses autores rodam **depois** da N1 (Task 7 põe `estrutural.Mu_n1_kgfm`); até a Task 7,
  usar `linha.get("MRd_n1_kgfm")` como hoje. `autores_tombamento` deixa de ser chamado aqui; a chave
  `autores_tombamento` some da saída do tubulão sem base.
- `extrair` dos `validar.py`: para `tubulao_sem_base` lê `r["resultados"][s]["autores"]["tombamento"][<id>]["detalhe"]`;
  para `tubulao_com_base` segue lendo `autores_tombamento`.

- [ ] **Step 1:** Testes: `test_broms_livro_igual_ao_antigo`, `test_winkler_igual_ao_antigo[natureza]` (comparando
  `detalhe` com `golden[...]["autores_tombamento"][...]`), `test_winkler_nao_aplica_sem_coesao` (pacote com
  `solo.coesao_kgf_m2 = 0` → `nao_aplica == "solo sem coesão (c = 0)"`, `atende == "NA"`).
- [ ] **Step 2:** FAIL → **Step 3:** implementar → **Step 4:** PASS + golden + os dois `validar.py`.
- [ ] **Step 5:** Commit `1.1 motores: Broms do livro e Winkler como autores do tubulão sem base`.

### Task 6: Estrutura — helpers comuns e estribos (N2)

**Files:**
- Create: `motor/autores/tubulao_sem_base/estrutura_comum/calculo.py`, `motor/autores/tubulao_sem_base/estribos_n2/`
  (`calculo.py`, `LEIAME.md`, `validar.py`, `esperado.json`, `pacote.json`)
- Modify: `motor/tubulao_sem_base.py`

**Interfaces:**
- `estrutura_comum/calculo.py`: recebe, **recortado sem alteração**, de `motor/tubulao_sem_base.py` tudo entre
  `interpolar_abaco` (l.180) e `comprimento_estribo_cm`/`calcular_quantidade_estribos` (l.~916), exceto as funções que
  viram autor (`dimensionar_n1_abaco`, `dimensionar_n1_envoltoria`, `dimensionar_n2`) e `dimensionar_n1`. Única mudança
  permitida: `_mxmy_tubulao` recebe `lancamento: str = "eixo"` em vez de ler o global `LANCAMENTO_MXMY`, e quem a chama
  repassa. Não registra autor. Entra em `PARTES` logo depois de `_base.py`. Usa as classes do pacote via `obj` —
  se algum helper usar métodos das dataclasses que `obj` não tem (ex. property não serializada), acrescentar a
  property em `_dados` (Task 3), não reimplementar.
- Produces: `calc_tsb_estribos_n2(pacote) -> dict` (`esforco="estribos"`, `padrao=True`, `relatorio=True`,
  `situacao="validado (planilha)"`); `campos` = dict de `dimensionar_n2` hoje; `fs=None`, `atende` a partir do status que
  `dimensionar_n2` já devolve (se não houver status, `"ATENDE"`). Wrapper antigo `dimensionar_n2(geometria, materiais, todas_cargas, armaduras)` permanece no motor.

- [ ] **Step 1:** `test_estribos_igual_ao_antigo` (campos == golden restrito às chaves).
- [ ] **Step 2:** FAIL → **Step 3:** implementar → **Step 4:** PASS + golden + todos os `validar.py` de `tubulao_sem_base`.
- [ ] **Step 5:** Commit `1.1 motores: estribos (N2) do tubulão sem base como motor próprio`.

### Task 7: Estrutura — armadura do fuste (N1): envoltória (padrão) e ábaco (informativo)

**Files:**
- Create: `motor/autores/tubulao_sem_base/armadura_fuste_envoltoria/`, `.../armadura_fuste_abaco/` (mesmos 5 arquivos)
- Modify: `motor/tubulao_sem_base.py`

**Interfaces:**
- Consumes: `pacote["estrutural"]["bitola_estribo_mm"]` (da N2), opções do pacote.
- Produces: `calc_tsb_armadura_fuste_envoltoria(pacote)` (`padrao=True`, `relatorio=True`, `situacao="validado (planilha)"`,
  `ordem=10`) e `calc_tsb_armadura_fuste_abaco(pacote)` (`padrao=False`, `relatorio=False`, `situacao="informativo"`,
  `nome="Ábaco"`, `ordem=20`, e `informacao="informativo — conferência com a planilha"`). `campos` = dict de
  `dimensionar_n1_envoltoria` / `dimensionar_n1_abaco` hoje. `padrao()` escolhe o ábaco quando
  `opcoes.metodo_n1 == "abaco"`.
- Ordem em `rodar`: N2 → `estrutural.bitola_estribo_mm` → N1 (ambos) → `linha.update(campos N1 padrão)` →
  `linha.update(campos N2)` (mesma ordem de hoje: r1 depois r2) → `estrutural.Mu_n1_kgfm = linha.get("MRd_n1_kgfm")` →
  autores do cap. 15. Wrappers `dimensionar_n1`, `dimensionar_n1_envoltoria`, `dimensionar_n1_abaco` permanecem.

- [ ] **Step 1:** Testes: `test_n1_envoltoria_igual_ao_antigo`, `test_n1_abaco_calculado_sempre` (saída tem
  `autores.armadura_fuste["tsb.armadura_fuste.abaco"]` sem `erro`), `test_metodo_abaco_usa_campos_do_abaco`
  (entrada com `metodo_n1="abaco"` → campos N1 da linha == `dimensionar_n1_abaco` do código antigo — gerar esse golden
  extra no Step 1 da Task 1 se ainda não existir: `golden/tsb_abaco.json`).
- [ ] **Step 2:** FAIL → **Step 3:** implementar → **Step 4:** PASS + golden + todos os `validar.py`.
- [ ] **Step 5:** Commit `1.1 motores: armadura do fuste (envoltória e ábaco informativo) como motores próprios`.

### Task 8: Autor roda sozinho + documentação das pastas

**Files:**
- Create: `pacote.json` em cada pasta de autor do tubulão sem base (gerado com `rodar({"modo": "pacotes", ...})` do
  1º exemplo, 1º solo); `LEIAME.md` das pastas novas.
- Modify: `motor/autores/_base.py` (`if __name__ == "__main__"`), `motor/autores/LEIAME.md` (tabela: pastas novas, coluna
  "esforço", situação "informativo" do ábaco; seção "Contrato" com o formato do pacote e do resultado).

**Interfaces:**
- CLI: `python -X utf8 motor/autores/_base.py motor/autores/<tipo>/<pasta>/calculo.py motor/autores/<tipo>/<pasta>/pacote.json`
  imprime o JSON `{id: resultado}`. Para autores que dependem de helpers (estrutura), `rodar_isolado` também carrega
  `estrutura_comum/calculo.py` quando a pasta irmã existir.

- [ ] **Step 1:** `test_rodar_isolado[pasta]` — para cada pasta do tubulão sem base, `rodar_isolado(calculo, pacote)`
  devolve resultado sem `erro` e com `campos` iguais aos da saída completa do motor para o mesmo solo.
- [ ] **Step 2:** FAIL → **Step 3:** implementar → **Step 4:** PASS.
- [ ] **Step 5:** Commit `1.1 motores: autores do tubulão sem base rodam sozinhos (pacote.json) e documentação`.

### Task 9: Página — partes embutidas e aba de comparação lendo o motor

**Files:**
- Modify: `motor/embutir.py` (`PARTES["tubulao_sem_base.py"]` = mesma lista de `PARTES` do motor, na mesma ordem),
  `fonte_v1/tela.html` (`ST` em `MOTORES` ~l.1583; `autoresCat` ~l.2180–2249), depois `index.html` via build.

**Interfaces:**
- `autoresCat(ft)` para `ft === 'tsb'` com `run.res.resultados[solo].autores` presente: constrói os esforços na ordem
  `compressao, arrancamento, tombamento, armadura_fuste, estribos` (nomes: Compressão, Arrancamento, Tombamento,
  Armadura do fuste (N1), Estribos (N2)) a partir de `autor.{id,nome,situacao}` e do resultado (`fs`, `atende`,
  `hipotese`, `nao_aplica`, `erro`, `informacao`). Mapeamento de etiqueta: `"método novo, validar"` → `pend: 'validar'`,
  `"informativo"` → `pend: 'informativo'`, validado → `''`. Detalhamento: se existir renderizador especial para o id
  (os atuais de Terzaghi, Biarez, Broms planilha, Broms livro, Winkler — reaproveitados, lendo `detalhe`/`campos`), usa-o;
  senão o padrão: `params` = pares chave/valor de `detalhe`, `formulas` = `passos`. Autores com `relatorio: false` não
  podem ser marcados "Usar no relatório". Chips "aguardando" (Décourt-Quaresma, Aoki-Velloso, Alonso, Broms modificado,
  Curva P-y) vêm de uma lista fixa `AGUARDANDO` por esforço e tipo, com os mesmos `pend` de hoje.
- Sem `autores` na linha (cálculo antigo, ou `tcb`/`sap`): o código atual de `autoresCat`, renomeado `autoresCatAntigo`,
  é usado sem mudança.

- [ ] **Step 1:** Implementar; `python -X utf8 fonte_v1/montar.py` e `python -X utf8 motor/embutir.py`;
  `python -X utf8 fonte_v1/montar.py --conferir` → "index.html confere com a fonte".
- [ ] **Step 2:** Verificação manual (registrar o resultado no commit): abrir `index.html` pelo disco e por servidor local
  (`python -m http.server`), calcular o exemplo do tubulão sem base: cartões Compressão 1,25 / Arrancamento 1,54 /
  Tombamento 3,76 iguais à captura da usuária para o TESTE 1 · M5AM solo III; cartões novos N1 (com "Ábaco ·
  informativo — conferência com a planilha", sem botão de relatório) e N2; abrir um cálculo salvo antes da mudança e ver os
  autores de antes. Sem Node, esta verificação é feita pela usuária no navegador quando o executor não tiver um.
- [ ] **Step 3:** Commit `1.1 motores: aba de comparação do tubulão sem base lê os autores do motor (+ N1 e N2)`.

### Task 10: Verificação final

- [ ] `python -m pytest motor/tests -q` → tudo PASS.
- [ ] Todos os `validar.py` de `motor/autores/**` (inclusive sapata e tubulão com base, que não mudaram) → "confere", sem `--gravar`.
- [ ] `git diff --stat` não mostra nenhum `esperado.json` antigo alterado.
- [ ] Commit só se houver ajuste; sem push.
