# Motores por autor — Etapa 2: tubulão com base — Plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Levar o tubulão com base para a mesma arquitetura do tubulão sem base (Etapa 1): cada autor/método é um motor
próprio, o motor do tipo é maestro, a aba Autores lê os autores do motor — sem mudar nenhum número.

**Architecture:** O que é igual nos dois tubulões passa a existir uma vez só: a parte estrutural (helpers, N2, N1 pela
envoltória) vai para `motor/autores/tubulao/` com ids `tub.*` e `tipos` = os dois tubulões; as peças genéricas do maestro
(`_dados`, `ErroAutor`, `rodar_autores`, `padrao`, `_guardar_autores`) vão para `motor/autores/_maestro.py`. Cada motor
de tipo mantém só o que é dele (`montar_pacote` com os seus pesos e a sua geometria, os wrappers da busca, `rodar`).
O ábaco do tubulão com base fica num autor próprio, porque difere do sem base (ver Rulings).

**Tech Stack:** Python 3.13 / Pyodide 0.26, numpy, pytest; JS em `fonte_v1/tela.html` (sem Node — checagem de sintaxe
com esprima, no scratchpad).

**Spec:** `docs/superpowers/specs/2026-12-11-motores-por-autor-design.md`
**Etapa 1 (padrões a seguir):** `docs/superpowers/plans/2026-12-11-motores-por-autor-etapa1-tubulao-sem-base.md`

## Global Constraints

- Nenhum número muda nos dois tubulões: saída de `rodar()` igual antes e depois (tolerância relativa 1e-9), exceto as
  chaves `autores` (nova no com base) e `autores_tombamento` (some do com base).
- Todos os `validar.py` passam sem `--gravar`; nenhum `esperado.json` existente muda (novos podem ser criados).
- `index.html` aberto do disco continua calculando em todas as tarefas (listas de partes do motor, de `ST`/`CT` na tela e
  de `motor/embutir.py` sempre iguais e na mesma ordem; reconstruir e `--conferir` a cada tarefa que mexer nelas).
- Erro no autor padrão → solo em `erros` com o texto original do autor; erro em outro autor → só nele.
- N1: padrão = envoltória (ou ábaco com `metodo_n1 = "abaco"`); ábaco sempre calculado, `situacao` "informativo",
  `relatorio: False`, `informacao` "informativo — conferência com a planilha".
- `motor/busca/tubulao.py` (dimensão ótima) está em espera: comportamento inalterado; os wrappers que ela chama mantêm
  nome e assinatura nos dois motores.
- A aba Autores mostra só compressão, arrancamento e tombamento (N1/N2 ficam na aba Armaduras e esquema).
- Comentários `//` nunca no meio de uma linha que continua; todo JS alterado passa pelo esprima (método inteiro).
- Commits terminam com `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; nunca push.

## Rulings (decididos antes da execução)

- **Ábaco do com base ≠ ábaco do sem base:** o com base não arredonda `e = Md/Nd` antes de interpolar (planilha TB,
  célula B212) e o sem base arredonda a 3 casas. É uma diferença entre as planilhas que já existia; cada tubulão mantém a
  sua (autor `tcb.armadura_fuste.abaco` próprio). Não é divergência nova a perguntar.
- **Estrutura compartilhada:** `dimensionar_n1_envoltoria`, `dimensionar_n2` e os helpers são idênticos nos dois
  motores (conferido por AST); por isso uma cópia só, em `motor/autores/tubulao/`. Ids passam de `tsb.estribos.n2` /
  `tsb.armadura_fuste.envoltoria` para `tub.estribos.n2` / `tub.armadura_fuste.envoltoria`; o ábaco do sem base vira
  `tsb.armadura_fuste.abaco` (fica em `tubulao_sem_base/`). A tela não usa esses ids desde que N1/N2 saíram da aba Autores.
- **`autores_tombamento()`:** depois desta etapa nenhum motor a chama; é removida da `tombamento_cap15/comum` (as funções
  `broms_livro`/`winkler` ficam, usadas pelos autores).

## Review Focus

1. **Tubulão com base com `profundidade_tensao_admissivel` = "base"** (alternativa à "fuste"): a compressão precisa usar a
   mesma profundidade de antes — o pacote leva esse dado (Task 3 testa as duas opções contra o golden gerado na Task 1).
2. **`acrescimo_nivelamento_n1_m` ≠ 0**: só afeta quantitativos (fica no motor); o golden da Task 1 inclui um caso com 0,30.
3. **Cálculo salvo antes desta etapa (tubulão com base)**: a aba Autores abre pelo catálogo antigo (sem `autores`) —
   verificação manual na Task 7.
4. **Sem base depois da mudança de pasta da estrutura (Task 2)**: tudo igual — golden da Etapa 1 + `validar.py`.
5. **Biarez do com base**: etiqueta "(P4)" e as regras de chips do catálogo antigo para o com base (compressão só
   Terzaghi e Alonso; arrancamento só Biarez) — Task 7.

---

### Task 1: Rede de segurança do tubulão com base

**Files:** Create `motor/tests/gerar_golden_tcb.py`, `motor/tests/test_regressao_tcb.py`, `motor/tests/golden/tcb_*.json`;
Modify `motor/tests/conftest.py` (generalizar `rodar_tsb` → `rodar_motor(tipo, caminho, alteracoes=None)`, mantendo
`rodar_tsb` como atalho).

- [ ] Gerar, **no código atual**, goldens do com base para: o `exemplo.json` de cada pasta `motor/autores/tubulao_com_base/*`
  e `motor/autores/tombamento_cap15/*/exemplo_tubulao_com_base.json` (deduplicar arquivos idênticos); mais
  `tcb_abaco.json` (`metodo_n1="abaco"`), `tcb_base.json` (todas as geometrias com `profundidade_tensao_admissivel="base"`)
  e `tcb_nivelamento.json` (`acrescimo_nivelamento_n1_m=0.30`).
- [ ] `test_saida_igual_ao_golden_tcb[caso]` com `comparar(..., ignorar={"autores", "autores_tombamento"})`. PASS no código atual.
- [ ] Commit `1.1 motores: golden da saída do tubulão com base`.

### Task 2: Estrutura compartilhada dos tubulões e maestro genérico (só o sem base usa, ainda)

**Files:** Move `motor/autores/tubulao_sem_base/{estrutura_comum,estribos_n2,armadura_fuste_envoltoria}` →
`motor/autores/tubulao/{estrutura_comum,estribos_n2,armadura_fuste_envoltoria}` (`git mv`); Create `motor/autores/_maestro.py`;
Modify `motor/tubulao_sem_base.py`, os `validar.py` movidos, `motor/autores/_base.py` (`rodar_isolado` procura
`estrutura_comum` também em `../tubulao/`), testes, `ST` na tela, `PARTES` no `embutir.py`, `motor/autores/LEIAME.md`.

**Interfaces:**
- `_maestro.py` (carregado logo depois de `_base.py`): `_dados(o)`, `class ErroAutor(RuntimeError)`,
  `rodar_autores(tipo: str, esforco: str, pacote: dict, pos_n1: bool | None = None) -> dict`,
  `padrao(resultados_esforco: dict, opcoes: dict | None = None) -> dict | None`, `_guardar_autores(autores) -> dict` —
  movidos sem mudança de comportamento do `motor/tubulao_sem_base.py` (só `rodar_autores` ganha o 1º parâmetro `tipo`).
- Ids/registro: `tub.estribos.n2`, `tub.armadura_fuste.envoltoria`, `tipos=["tubulao_sem_base","tubulao_com_base"]`;
  o ábaco do sem base: `tsb.armadura_fuste.abaco` (pasta continua em `tubulao_sem_base/`). `padrao()` continua escolhendo
  o N1 pelo sufixo `.armadura_fuste.<metodo_n1>`.
- Ordem das partes do sem base: `_base.py`, `_maestro.py`, `tubulao/estrutura_comum`, autores geotécnicos tsb,
  `tubulao/estribos_n2`, `tubulao/armadura_fuste_envoltoria`, `tubulao_sem_base/armadura_fuste_abaco`, cap15, busca.

- [ ] Testes da Etapa 1 ajustados aos ids/caminhos novos; golden tsb + golden abaco + todos os `validar.py` → PASS/CONFERE.
- [ ] `test_tela_estrutura` PASS; `montar.py --conferir` OK. Commit `1.1 motores: estrutura comum dos tubulões e maestro genérico`.

### Task 3: Tubulão com base — pacote, maestro e autores geotécnicos

**Files:** Modify `motor/tubulao_com_base.py`, `motor/autores/tubulao_com_base/{compressao_terzaghi,tombamento_broms_planilha,arrancamento_biarez}/calculo.py`
(e `validar.py` só se o `extrair` precisar); `CT` na tela, `PARTES["tubulao_com_base.py"]` no `embutir.py`; Create `motor/tests/test_autores_tcb.py`.

**Interfaces:**
- `montar_pacote(...)` do com base no padrão do sem base, com `geometria` = `_dados(Geometria)` (inclui Db, La, Lb, Lf…),
  `pesos` = `pesos_tubulao` do com base e `opcoes` com `profundidade_tensao_admissivel` do solo (de
  `PROFUNDIDADE_TENSAO_ADMISSIVEL[solo]`) e `acrescimo_nivelamento_n1_m`.
- Autores `tcb.compressao.terzaghi`, `tcb.tombamento.broms_planilha`, `tcb.arrancamento.biarez` (`padrao`, `relatorio`,
  "validado (planilha)", ordem 10, `campos` = dict antigo exato). Wrappers `verificar_compressao`, `verificar_tombamento`,
  `verificar_arrancamento_grenoble` com a assinatura de hoje (a busca usa).
- Em `rodar`: `linha["autores"]` para os 3 esforços; `linha.update(campos)` na mesma ordem de hoje.

- [ ] Testes `test_autor_igual_ao_antigo_tcb[esforco]` (campos == golden), incluindo o caso `tcb_base`.
- [ ] Golden tcb (todos os casos) + `validar.py` do com base → PASS/CONFERE. Commit.

### Task 4: Tubulão com base — cap. 15 (Broms do livro, Winkler) e fim de `autores_tombamento`

**Files:** Modify `motor/autores/tombamento_cap15/{broms_livro,winkler,comum}/calculo.py` e os dois `validar.py`, `motor/tubulao_com_base.py`.

- Autores `tcb.tombamento.broms_livro` (`precisa=["Mu_n1_kgfm"]`), `tcb.tombamento.winkler_arenoso`/`_argiloso`, mesmos
  nomes/situação/ordem do sem base; resultado no mesmo formato (detalhe = dict antigo; `nao_aplica` com os mesmos textos).
- `rodar` do com base para de chamar `autores_tombamento` e de gravar `autores_tombamento`; a função sai de `comum`.
- `extrair` dos dois `validar.py`: os dois tipos leem `autores.tombamento[<id>]` reproduzindo o formato do `esperado.json`.
- [ ] Teste: formato antigo reconstruído a partir de `autores` == golden `autores_tombamento` (cada solo, cada caso). Commit.

### Task 5: Tubulão com base — estrutura (N2, N1 envoltória e ábaco próprio)

**Files:** Create `motor/autores/tubulao_com_base/armadura_fuste_abaco/` (calculo, LEIAME, validar, esperado); Modify `motor/tubulao_com_base.py`, listas de partes.

- O com base passa a carregar `tubulao/estrutura_comum`, `tubulao/estribos_n2`, `tubulao/armadura_fuste_envoltoria` e o
  seu ábaco `tcb.armadura_fuste.abaco` (corpo de `dimensionar_n1_abaco` do com base, movido sem mudança).
- Helpers estruturais duplicados saem do `motor/tubulao_com_base.py` (ficam só os de quantitativos/transpasse/stub);
  wrappers `dimensionar_n1`, `dimensionar_n1_envoltoria`, `dimensionar_n1_abaco`, `dimensionar_n2` mantêm assinatura.
- Ordem em `rodar`: N2 → bitola → N1 (os dois) → `update(N1 padrão)` → `update(N2)` → `pesos` → Mu → cap. 15 (`pos_n1=True`),
  e `_guardar_autores` antes de gravar a linha.
- [ ] Testes N1/N2 == golden (incl. `tcb_abaco`) ; `metodo_n1="abaco"` usa os campos do ábaco do com base. Commit.

### Task 6: Tubulão com base — autores rodam sozinhos e documentação

- `pacote.json` (ou `pacote_tubulao_com_base.json` nas pastas compartilhadas `tubulao/*` e `tombamento_cap15/*`) gerado
  do 1º exemplo/1º solo com `estrutural` do rodar completo; `test_rodar_isolado_tcb[pasta]`; `motor/autores/LEIAME.md`
  com as pastas novas/movidas e a coluna de tipos. Commit.

### Task 7: Página — aba Autores do tubulão com base pelo motor

**Files:** Modify `fonte_v1/tela.html` (`autoresCatMontar`/`linhaAutores`/`autorCurto` e a lista `AGUARDANDO`), depois build.

- O catálogo novo vale para `ft === 'tsb' || ft === 'tcb'` (prefixo `tcb.`); `autorCurto` igual (último segmento,
  `broms_planilha` → `broms`). Chips "aguardando" do com base iguais aos do catálogo antigo (compressão: Alonso 'P2';
  arrancamento: nenhum além de Biarez; tombamento: Broms modificado, Curva P-y 'P2'). P-tags antigas preservadas (P4 no Biarez).
- Cálculos salvos sem `autores` → `autoresCatAntigo`, sem mudança.
- [ ] esprima no método inteiro de cada função alterada; `test_tela_estrutura`; `--conferir`. Checklist para a usuária
  no navegador: tubulão com base — Autores (FS iguais aos de antes), Armaduras e esquema (cartão N1/N2), gráficos,
  um cálculo salvo antes da etapa. Commit.

### Task 8: Verificação final

- [ ] `python -X utf8 -m pytest motor/tests -q` → tudo PASS; os `validar.py` de `motor/autores/**` → CONFERE sem `--gravar`;
  `git diff <base> -- '*esperado.json'` sem alteração em arquivos existentes; `montar.py --conferir` OK.
