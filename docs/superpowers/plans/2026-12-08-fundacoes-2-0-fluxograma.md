# Fundações 2.0 reorganizada pelo fluxograma: plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reorganizar as abas da 2.0 pelo fluxograma: Série de estruturas · Solos típicos · Materiais · Dimensionamento · Tipificação · Quantitativos e esquemas. Ao mesmo tempo, preparar o motor e a tela para vários autores por esforço geotécnico, com os métodos de hoje como primeiro autor.

**Architecture:**
- Os nomes internos do estado continuam os mesmos: `torres` = estruturas, `tipificacoes` = conjuntos de solos, `linhas` = empreendimentos. Mudam só os rótulos da tela. O estado passa para a versão 4, com campos novos que recebem valores padrão.
- Os autores ficam num registro único `motor/fundacoes/autores.json`, lido pelo Python e, pelo `embutidos.js`, pelo JS. A função `autores.aplicar` recebe as verificações que o motor já calcula, guarda o resultado de cada autor e escolhe o que vale: o mais conservador ou a escolha do engenheiro.
- A tela nova reaproveita as funções de `tela.js`. A Tipificação vira um módulo puro, `app/tipificacao.js`.

**Tech Stack:**
- JS clássico (`window.F2.*` + `module.exports`), testado com `node --test` e jsdom.
- Python 3.13 no Pyodide, testado com pytest.

**Spec:** `docs/superpowers/specs/2026-12-07-fundacoes-2-0-fluxograma-design.md` (complementa `docs/superpowers/specs/2026-11-30-fundacoes-2-0-design.md`).

## Global Constraints

- Nenhum resultado validado muda. `tests/test_golden.py`, `tests/test_referencias.py` e `tests/test_busca.py` continuam passando sem alterar os fixtures.
- Não modificar os arquivos da primeira versão: o `index.html` da raiz, `motor/` e `modelo/`.
- A página continua estática e abre por `file://`. Todo arquivo novo do motor precisa entrar no `app/embutidos.js` com `python -X utf8 2.0/ferramentas/embutir.py`, rodado na raiz do repositório.
- Números no padrão brasileiro em toda saída, usando `F2.formato.fmt`.
- O FS mínimo é 1,00 em todos os esforços (`F2.tipos.FS_MINIMO`).
- Rótulos da tela:
  - "Série de estruturas", "Estrutura", "Empreendimento", "Conjunto de solos", "Solos típicos", "Materiais", "Dimensionamento", "Tipificação", "Quantitativos e esquemas";
  - autores: "Terzaghi", "Biarez (Grenoble)", "Broms", "Sapata (método da planilha)";
  - estaiada: "Estrutura estaiada: dimensionamento a implementar."
- As cargas entram como hoje: CSV/XLSX, com o engenheiro escolhendo vento ou sem vento por arquivo, e um segundo arquivo soma hipóteses.
- Comandos de teste:
  - JS: `export PATH="/c/Users/ana.urnauer/AppData/Local/Programs/node/node-v26.14.0-win-x64:$PATH"; npm --prefix 2.0 test` (cerca de 50 s);
  - Python: `python -X utf8 -m pytest 2.0/tests -q -p no:cacheprovider` (cerca de 9 min). Por arquivo: `python -X utf8 -m pytest 2.0/tests/<arquivo> -q -p no:cacheprovider`.
- Commits terminam com `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Nada é enviado ao GitHub.

## Review Focus

1. **Projeto v3 salvo ontem** (com tipos adotados, geometrias digitadas e alternativas): abre como v4 sem perder nada. O teste fica na Task 2.
2. **Colar na Tipificação** linhas com estrutura ou solo desconhecido, vírgula decimal ("1,20") ou coluna faltando: a linha é marcada com o problema e o número é lido corretamente. O teste fica na Task 5.
3. **Estrutura estaiada no Dimensionamento:** mensagem clara, nenhuma chamada ao motor e nenhuma exceção. Os testes ficam nas Tasks 3 e 7.
4. **Trocar de autor sem motivo:** a troca não é aplicada e o campo de motivo fica destacado. O teste fica na Task 7.
5. **Pé da Tipificação apontando para um solo renomeado ou excluído:** gera aviso, entra como "pendente" no total da linha e não quebra a tela. O teste fica na Task 5.

---

### Task 1: Registro de autores no motor

**Files:**
- Create: `2.0/motor/fundacoes/autores.json`, `2.0/motor/fundacoes/autores.py`
- Modify:
  - `2.0/motor/fundacoes/tubulao_comum.py` (`ContextoTubulao`, `preparar_tubulao`, `resultado_tubulao`);
  - `2.0/motor/fundacoes/tubulao_sem_base.py:345`;
  - `2.0/motor/fundacoes/tubulao_com_base.py:376`;
  - `2.0/motor/fundacoes/sapata.py` (`ContextoSapata`, `preparar`, `verificar_solo`);
  - `2.0/app/embutidos.js` (gerado).
- Test: `2.0/tests/test_autores.py`

**Interfaces:**
- Produces:
  - `autores.json`, no formato `{tipo_motor: {esforco: [{id, nome, situacao}]}}`, com:
    - tipos `tubulao_sem_base`, `tubulao_com_base` e `sapata`;
    - esforços dos tubulões: `compressao` → `terzaghi` "Terzaghi"; `arrancamento` → `biarez` "Biarez (Grenoble)"; `tombamento` → `broms` "Broms";
    - esforços da sapata: `compressao` → `terzaghi`; `arrancamento` → `biarez`; `tombamento` e `deslizamento` → `sapata` "Sapata (método da planilha)";
    - `situacao` igual a `"validado"` em todos.
  - `autores.REGISTRO: dict`, carregado do JSON como `busca.PADRAO`.
  - `autores.aplicar(tipo: str, verificacoes: dict, escolhas: dict | None, extras: dict | None = None, registro: dict | None = None) -> dict`:
    - para cada esforço do registro presente em `verificacoes`, monta `resultados = {id_do_primeiro_autor: verificacoes[esf]}` mais `extras.get(esf, {})`;
    - escolhe o que vale e substitui `verificacoes[esf]` por `{**escolhido, "autor": id, "criterio": "escolha" | "conservador", "autores": resultados}`;
    - devolve `verificacoes`.
  - `autores.conservador(resultados: dict) -> str`:
    - devolve o id de um autor que não atende, se houver; senão, o de menor `fs`;
    - `fs` nulo conta como +∞;
    - se todos forem nulos, o primeiro.
  - A entrada do motor ganha o campo opcional `"autores": {solo: {esforco: autor_id}}`. Ele fica em `ctx.autores` (padrão `{}`) nos dois contextos.

- [ ] **Step 1: Write the failing tests** in `2.0/tests/test_autores.py`:

```python
from conftest import caso

def aut():
    from fundacoes import autores
    return autores

def test_registro_tem_os_metodos_de_hoje():
    r = aut().REGISTRO
    assert [a["id"] for a in r["tubulao_sem_base"]["compressao"]] == ["terzaghi"]
    assert r["sapata"]["deslizamento"][0]["nome"] == "Sapata (método da planilha)"
    assert all(a["situacao"] == "validado" for t in r.values() for l in t.values() for a in l)

def test_um_autor_mantem_valores_e_marca_conservador():
    v = {"compressao": {"fs": 1.4, "hipotese": "H1", "atende": True}, "n1": {"fs": 2.0, "hipotese": None, "atende": True}}
    out = aut().aplicar("tubulao_sem_base", v, None)
    assert out["compressao"]["fs"] == 1.4 and out["compressao"]["autor"] == "terzaghi"
    assert out["compressao"]["criterio"] == "conservador" and set(out["compressao"]["autores"]) == {"terzaghi"}
    assert "autor" not in out["n1"]          # estrutural não tem autores nesta etapa

def test_dois_autores_vale_o_menor_fs_e_a_escolha_do_engenheiro():
    extra = {"compressao": {"aoki": {"fs": 1.1, "hipotese": "H2", "atende": True}}}
    v = lambda: {"compressao": {"fs": 1.4, "hipotese": "H1", "atende": True}}
    a = aut().aplicar("tubulao_sem_base", v(), None, extras=extra)
    assert (a["compressao"]["autor"], a["compressao"]["fs"]) == ("aoki", 1.1)
    b = aut().aplicar("tubulao_sem_base", v(), {"compressao": "terzaghi"}, extras=extra)
    assert (b["compressao"]["autor"], b["compressao"]["criterio"], b["compressao"]["fs"]) == ("terzaghi", "escolha", 1.4)

def test_nao_atende_vence_mesmo_com_fs_maior():
    r = {"x": {"fs": 0.9, "atende": True}, "y": {"fs": 1.2, "atende": False}}
    assert aut().conservador(r) == "y"

def test_autor_desconhecido_e_erro():
    import pytest
    with pytest.raises(ValueError, match="Autor desconhecido"):
        aut().aplicar("sapata", {"compressao": {"fs": 1, "hipotese": None, "atende": True}}, {"compressao": "vesic"})

def test_motor_devolve_autor_nas_verificacoes():
    from fundacoes import api
    r = api.dimensionar(caso("tubulao_sem_base_1"))
    v = next(d for d in r["solos"].values() if d["adotada"])["adotada"]["verificacao"]["verificacoes"]
    assert v["tombamento"]["autor"] == "broms" and v["arrancamento"]["autor"] == "biarez"
```

- [ ] **Step 2: Run** `python -X utf8 -m pytest 2.0/tests/test_autores.py -q -p no:cacheprovider`. Expected: FAIL with `ImportError` or `ModuleNotFoundError` for `fundacoes.autores`.

- [ ] **Step 3: Implement** `autores.json` and `autores.py` as in the Interfaces.
  - A `escolhas[esf]` que não está em `resultados` levanta `ValueError(f"Autor desconhecido para {esf}: {id}")`.
  - `ContextoTubulao` e `ContextoSapata` ganham `autores: dict` (via `e.get("autores", {})` em `preparar_tubulao` e `preparar`).
  - Chame `aplicar` imediatamente antes de calcular `governa`, nos três `verificar_solo`:
    - em `resultado_tubulao`, acrescente o parâmetro `solo` (os dois chamadores passam o nome) e `tipo_motor` (os módulos passam `"tubulao_sem_base"` e `"tubulao_com_base"`);
    - na sapata, use `"sapata"`;
    - a escolha é `ctx.autores.get(solo)`.

- [ ] **Step 4: Regenerate and run.**
  - Gere de novo: `python -X utf8 2.0/ferramentas/embutir.py`.
  - Rode: `python -X utf8 -m pytest 2.0/tests/test_autores.py 2.0/tests/test_api.py 2.0/tests/test_embutidos.py 2.0/tests/test_estrutura_pacote.py -q -p no:cacheprovider`. Expected: PASS.
  - Depois rode a suíte Python inteira. Expected: tudo passa, inclusive `test_golden.py` e `test_busca.py`, sem tocar em fixtures.

- [ ] **Step 5: Commit**

```bash
git add 2.0/motor/fundacoes/autores.json 2.0/motor/fundacoes/autores.py 2.0/motor/fundacoes/tubulao_comum.py 2.0/motor/fundacoes/tubulao_sem_base.py 2.0/motor/fundacoes/tubulao_com_base.py 2.0/motor/fundacoes/sapata.py 2.0/app/embutidos.js 2.0/tests/test_autores.py
git commit -m "2.0: registro de autores por esforço no motor (métodos de hoje como primeiro autor)"
```

### Task 2: Estado versão 4

**Files:**
- Modify: `2.0/app/estado.js`
- Test: `2.0/tests_js/estado.test.js`

**Interfaces:**
- Consumes: nada.
- Produces:
  - `torre.tipoEstrutura`: `'autoportante' | 'estaiada'`, padrão `'autoportante'`.
  - `linha.torresLinha`: `[{ id, nome, estruturaId, altura_m, pes: { A|B|C|D: { tipId, solo, afl_m } } }]`, padrão `[]`.
  - `tipos[t].autores`: `{esforco: autorId}`, padrão `{}`.
  - `tipos[t].autoresMotivo`: `{esforco: texto}`, padrão `{}`.
  - `F2.estado.migrar(estado) -> estado`. Substitui `migrarV2`, mas mantém `migrarV2` exportado como apelido. Leva o estado de v2 ou v3 para v4, completando só os campos que faltam.
  - `padrao().versao === 4`; `serializar` grava `versao: 4`; `abrir` aceita as versões 2, 3 e 4.
  - `F2.estado.pesVazios() -> {A,B,C,D}`, cada pé `{ tipId: null, solo: null, afl_m: null }`.
  - Nomes padrão novos: `tipificacoes[0].nome = 'Conjunto 1'`. O nome `'Torre 1'` continua, porque a importação casa estruturas pelo nome.

- [ ] **Step 1: Write the failing tests:**
  - `padrão é versão 4 com estrutura autoportante e tipificação vazia`: `padrao().versao === 4`, `torres[0].tipoEstrutura === 'autoportante'`, `linhas[0].torresLinha.length === 0`, `itemSolo().tipos.tsb.autores` deep-equal `{}`.
  - `projeto v3 abre como v4 sem perder adotado, geometria digitada nem alternativas`:
    - monte um JSON `{app:'fundacoes', versao:3, estado}` com `fund.t1.tp1.I = {adotado:'tcb', tipos:{tcb:{modo:'verificar', geometria:{diametro_m:1}, adotada:{geometria:{diametro_m:1.2}, alternativas:[1]}, escolhaManual:true}, …}}`;
    - depois de `abrir`, confira `versao === 4`, `adotado === 'tcb'`, `tipos.tcb.geometria.diametro_m === 1`, `tipos.tcb.adotada.geometria.diametro_m === 1.2`, `tipos.tcb.escolhaManual === true`, `tipos.tcb.autores` deep-equal `{}` e `torres[0].tipoEstrutura === 'autoportante'`.
  - `migrar não sobrescreve autores nem torresLinha existentes`: `migrar` duas vezes deixa `autores` e `torresLinha` iguais.

- [ ] **Step 2: Run** `npm --prefix 2.0 test`. Expected: os três testes novos falham.

- [ ] **Step 3: Implement** as in the Interfaces. Use `migrar` em `abrir`, `carregarLocal` e `deV1`. `CHAVE_LOCAL` não muda.

- [ ] **Step 4: Run** `npm --prefix 2.0 test`. Expected: PASS. Quem comparava `versao` com 3 passa a comparar com 4.

- [ ] **Step 5: Commit**

```bash
git add 2.0/app/estado.js 2.0/tests_js/estado.test.js
git commit -m "2.0: estado v4 (tipo de estrutura, torres da linha, autores escolhidos)"
```

### Task 3: Entrada com autores e bloqueio de estaiada

**Files:**
- Modify: `2.0/app/entrada.js`
- Test: `2.0/tests_js/entrada.test.js`

**Interfaces:**
- Consumes: os campos da Task 2.
- Produces:
  - `montar(...)` inclui `entrada.autores = {solo: {...tipos[tipo].autores}}` para cada solo da entrada com pelo menos uma escolha. Sem nenhuma escolha, o campo fica ausente.
  - `torre.tipoEstrutura === 'estaiada'` faz `montar` devolver `erros` contendo exatamente `'Estrutura estaiada: dimensionamento a implementar.'`, com `entrada: null`.

- [ ] **Step 1: Write the failing tests:**
  - `autores escolhidos vão para a entrada do motor`: com `fund.t1.tp1.I.tipos.tsb.autores = {compressao:'terzaghi'}`, `montar(e,'t1','tp1',{modo:'dimensionar',tipo:'tsb'}).entrada.autores` deep-equal `{I:{compressao:'terzaghi'}}`.
  - `sem escolhas não há campo autores`: confira `'autores' in entrada === false`.
  - `estaiada não monta entrada`: `e.torres[0].tipoEstrutura='estaiada'` → `erros` inclui a frase e `entrada === null`.

- [ ] **Step 2: Run** `npm --prefix 2.0 test`. Expected: os 3 testes novos falham.
- [ ] **Step 3: Implement** in `montar`. Faça o teste de estaiada antes de qualquer outra validação.
- [ ] **Step 4: Run** `npm --prefix 2.0 test`. Expected: PASS.
- [ ] **Step 5: Commit**: `git commit -m "2.0: entrada leva os autores escolhidos e recusa estaiada"`.

### Task 4: Autores na tabela comparativa

**Files:**
- Modify: `2.0/app/tipos.js`, `2.0/app/dimensionamento.js`, `2.0/estilos.css`
- Test: `2.0/tests_js/tipos.test.js`, `2.0/tests_js/dimensionamento.test.js`

**Interfaces:**
- Consumes: `verificacoes[esf] = {fs, hipotese, atende, autor, criterio, autores:{id:{fs,hipotese,atende}}}` (Task 1) e `F2_EMBUTIDOS.py['fundacoes/autores.json']`.
- Produces:
  - `F2.tipos.registroAutores() -> objeto do autores.json`.
  - `F2.tipos.autoresDe(tipo: 'tsb'|'tcb'|'sap', esforco) -> [{id,nome,situacao}]`, com o mapeamento `tsb → tubulao_sem_base` etc. pelo campo `motor` de `LISTA`. Devolve `[]` quando o esforço não tem autores.
  - `F2.tipos.linhasAutores(verificacao, esforco, tipo) -> [{id, nome, fs, hipotese, atende, vale: boolean, criterio}]`, na ordem do registro. Devolve `[]` se a verificação não tem `autores`.
  - `tabelaComparativa(solo, porTipo, adotado, opcoes?)`:
    - abaixo da linha de cada esforço com autores, desenha uma sub-linha `tr.autor` por autor, com nome, FS (ou "atende"/"não atende") e hipótese;
    - o autor que vale leva a classe `vale` e o texto "(mais conservador)" ou "(escolha do engenheiro)";
    - um autor com `situacao !== 'validado'` leva ao lado o texto "método novo, validar";
    - quando há mais de um autor, a sub-linha do esforço tem um `select[data-acao-change="trocarAutor"][data-solo][data-tipo][data-esforco]`, com a primeira opção `''` "Mais conservador (automático)" seguida dos ids.

- [ ] **Step 1: Write the failing tests:**
  - tipos: `autoresDe('tsb','tombamento')[0].nome === 'Broms'`; `autoresDe('tsb','n1')` deep-equal `[]`.
  - tipos: `linhasAutores` com dois autores sintéticos (`terzaghi` fs 1,4; `aoki` fs 1,1; `autor:'aoki'`, `criterio:'conservador'`) devolve dois itens, e só o `aoki` tem `vale`.
  - dimensionamento: com um autor por esforço, o HTML tem `tr.autor` com "Broms" e **não** tem `select[data-acao-change="trocarAutor"]`.
  - dimensionamento: com dois autores na compressão do `tsb`, há exatamente um `select[data-acao-change="trocarAutor"][data-esforco="compressao"][data-tipo="tsb"]`, e a sub-linha do `aoki` tem a classe `vale` e o texto "(mais conservador)".

- [ ] **Step 2: Run** `npm --prefix 2.0 test`. Expected: os testes novos falham.
- [ ] **Step 3: Implement.** No CSS, `tr.autor td` com fonte menor e recuo à esquerda; `tr.autor.vale` em negrito, sem cor nova.
- [ ] **Step 4: Run** `npm --prefix 2.0 test`. Expected: PASS.
- [ ] **Step 5: Commit**: `git commit -m "2.0: autores de cada esforço na tabela comparativa"`.

### Task 5: Módulo da Tipificação

**Files:**
- Create: `2.0/app/tipificacao.js`
- Modify: `2.0/index.html` (o script entra depois de `dimensionamento.js`)
- Test: `2.0/tests_js/tipificacao.test.js`

**Interfaces:**
- Consumes:
  - estado v4 (Task 2);
  - `F2.tipos.resumo(verificacao, tipo)`, que devolve `{profundidade, concreto, aco, escavacao, …}`;
  - `F2.formato.num`.
- Produces (todas puras, sem DOM):
  - `colar(texto: string, estado) -> { linhas: torreLinha[], problemas: [{linha:number, msg:string}] }`:
    - texto separado por TAB, como o Excel copia;
    - 15 colunas: Torre, Estrutura, Altura (m), e para cada pé A, B, C, D, na ordem: Conjunto, Solo, Afloramento (m);
    - estrutura e conjunto são casados pelo nome, sem diferenciar maiúsculas;
    - números com vírgula ou ponto;
    - uma linha com problema entra mesmo assim, com o campo problemático `null`;
    - um cabeçalho igual a "Torre" na primeira linha é ignorado.
  - `avisos(estado, linhaId) -> [{torre: nome, pe: 'A'|…|null, msg}]`, com as mensagens exatas:
    - `'sem estrutura'`;
    - `'estrutura estaiada: a implementar'`;
    - `'conjunto não ligado à estrutura'`;
    - `'solo inexistente no conjunto'`;
    - `'sem tipo adotado'`;
    - `` `afloramento fora de G mín/G máx (${fmt(min,2)} a ${fmt(max,2)} m)` ``.
  - `totalLinha(estado, linhaId, resultadoDe) -> { concreto, aco, escavacao, pes: n, pendentes: [{torre, pe, motivo}] }`:
    - `resultadoDe(estruturaId, tipId, solo, tipo)` devolve uma verificação ou `null`;
    - um pé sem resultado vira pendente;
    - soma-se o `resumo` de cada pé.
  - `resultadoSalvo(estado) -> resultadoDe`: lê `fund[e][tp][solo].tipos[tipo].adotada.verificacao` quando o modo é Programado. Em Digitado devolve `null`.

- [ ] **Step 1: Write the failing tests**, num estado com estrutura `t1` "Torre 1" ligada ao conjunto `tp1` "Conjunto 1", solos I e II, e `fund.t1.tp1.I` adotado `tsb` com `adotada.verificacao` (`volume_concreto_m3: 3`, `profundidade_m: 4`, `quantitativos.linhas: [{peso_total_kgf: 200, escavacao_m3: 5}]`) e `afl {min:0.3, max:1.5}`:
  - `colar lê vírgula decimal e casa nomes`: `'T01\ttorre 1\t30\tConjunto 1\tI\t1,20\t…'` (os 4 pés preenchidos) → `linhas[0].estruturaId === 't1'`, `pes.A.afl_m === 1.2`, `pes.A.tipId === 'tp1'`, sem problemas.
  - `colar marca estrutura e solo desconhecidos`: estrutura "X" → problema na linha 1 contendo "estrutura" e `estruturaId === null`.
  - `colar com colunas faltando marca problema e não quebra`.
  - `avisos: solo excluído e afloramento fora`: o pé A aponta para o solo "V", que não existe, e devolve `'solo inexistente no conjunto'`; o pé B com `afl_m: 2` devolve `'afloramento fora de G mín/G máx (0,30 a 1,50 m)'`.
  - `totalLinha soma os pés com resultado e lista pendentes`: 4 pés no solo I → `concreto === 12`, `aco === 800`, `escavacao === 20`, `pendentes.length === 0`. Trocar um pé para o solo II, sem adotado, dá `pendentes.length === 1`.

- [ ] **Step 2: Run** `npm --prefix 2.0 test`. Expected: FAIL (módulo inexistente).
- [ ] **Step 3: Implement** `2.0/app/tipificacao.js` no padrão dos outros módulos (IIFE, `raiz.F2.tipificacao`, `module.exports`).
- [ ] **Step 4: Run** `npm --prefix 2.0 test`. Expected: PASS.
- [ ] **Step 5: Commit**: `git commit -m "2.0: módulo da Tipificação (colar do Excel, avisos e total da linha)"`.

### Task 6: Abas novas: navegação, Série de estruturas, Solos típicos e Materiais

**Files:**
- Modify: `2.0/app/tela.js`, `2.0/estilos.css`
- Test: `2.0/tests_js/tela.test.js`, `2.0/tests_js/ponta_a_ponta.test.js`

**Interfaces:**
- Consumes: as Tasks 2 e 5.
- Produces:
  - `ETAPAS = [['serie','Série de estruturas'],['solos','Solos típicos'],['materiais','Materiais'],['dimensionamento','Dimensionamento'],['tipificacao','Tipificação'],['quantitativos','Quantitativos e esquemas']]`; a etapa inicial é `'serie'`.
  - `etapasConcluidas(estado, torreId) -> {serie, solos, dimensionamento, tipificacao}`:
    - `serie` = a estrutura tem stub válido e pelo menos uma hipótese, todas com `tipo_carga`;
    - `solos` = como o antigo `solos`;
    - `dimensionamento` = como hoje;
    - `tipificacao` = há torres na linha da estrutura e `avisos` está vazio.
  - `telaSerie()` junta o conteúdo de `telaLinhas`, `telaTorre` e `telaCargas`, nesta ordem de cartões:
    1. Empreendimento: o nome da linha, os campos `doc.*` que hoje estão em Memória (`numDoc`, `rev`, `titulo`, `subtitulo`, `status`, `data`, `execucao`, `verificacao`, `aprovacao`) e `+ Empreendimento`;
    2. Estruturas da série: a tabela de `telaLinhas`, filtrada pelo empreendimento da estrutura atual;
    3. Estrutura: identificação, mais `seletor('torres.i.tipoEstrutura', …, [['autoportante','Autoportante'],['estaiada','Estaiada']])`;
    4. Stub, mais `quadroStub`;
    5. Geometria da torre;
    6. Cargas: importação, conferência e tabelas, sem mudanças.

    Os textos "Torre", "Linha" e "Tipificação" viram "Estrutura", "Empreendimento" e "Conjunto de solos".
  - `telaSolos()`:
    1. seletor de conjunto e `+ Conjunto`;
    2. para cada solo, os parâmetros do solo;
    3. depois, uma tabela "Por estrutura", com uma coluna por estrutura ligada ao conjunto (`torres.filter(t => t.tips.includes(tip.id))`) e linhas para G mín, G máx, σadm, solo-cimento, γ solo-cimento, Ø base, Ø fuste e barras extras. Cada célula edita `fund.<torreId>.<tipId>.<solo>.afl.*` / `.sap.*`, criando o item com `itemSolo()` se faltar.
  - `telaMateriais()` = o atual `criterios()` mais as bitolas de N1 e N2 disponíveis (`padrao.armaduras.bitolas_*`, travadas fora do modo avançado).
  - As antigas `telaLinhas`, `telaTorre`, `telaCargas`, `telaDesenho` e `telaMemoria` deixam de existir como telas. Os pedaços passam a ser funções internas usadas pelas telas novas.

- [ ] **Step 1: Write the failing tests** em `tela.test.js`:
  - `menu tem as seis abas do fluxograma, na ordem`: os textos dos `nav.menu [data-etapa]` são iguais à lista de `ETAPAS`.
  - `Série mostra empreendimento, tipo de estrutura, stub e cargas`: `main` contém "Empreendimento", `select[data-path="torres.0.tipoEstrutura"]`, `#quadro-stub` e o botão "Importar".
  - `Solos típicos edita G mín por estrutura`: com duas estruturas ligadas a `tp1` e o solo I, mudar o input `data-path="fund.<t2>.tp1.I.afl.min"` para "0,5" grava `0.5` só na `t2`.
  - `Materiais tem fck travado fora do modo avançado`.

  Atualize os testes existentes que navegam para `linhas`, `torre`, `cargas`, `desenho` ou `memoria`, trocando para `serie` ou `quantitativos`, sem mudar o que eles conferem.

- [ ] **Step 2: Run** `npm --prefix 2.0 test`. Expected: os testes novos falham.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `npm --prefix 2.0 test`. Expected: PASS.
- [ ] **Step 5: Commit**: `git commit -m "2.0: abas pelo fluxograma — Série de estruturas, Solos típicos e Materiais"`.

### Task 7: Dimensionamento: seletores, resumo por solo, estaiada e troca de autor

**Files:**
- Modify: `2.0/app/tela.js`
- Test: `2.0/tests_js/tela.test.js`

**Interfaces:**
- Consumes: as Tasks 3, 4 e 6.
- Produces, em `telaDimensionamento()`:
  1. Um cartão no topo com os seletores Estrutura (`data-acao-change="trocarTorre"`) e Conjunto de solos (`trocarTip`), mais o botão de calcular.
  2. Se `torre().tipoEstrutura === 'estaiada'`: só um `div.aviso` com "Estrutura estaiada: dimensionamento a implementar." e nenhum botão de calcular.
  3. Um cartão "Resultado por solo", `table.resumo-solos`, com uma linha por solo e as colunas:
     - Solo;
     - Tipo adotado (ou "—");
     - Geometria (`textoGeometria`);
     - Governa: esforço e autor (`verificacoes[gov].autor` → nome);
     - Situação.
  4. Os blocos por solo de hoje.
- Ações novas:
  - `trocarAutor` (change no select da Task 4) grava `app.trocaAutor = {solo, tipo, esforco, autor}` e mostra, logo abaixo da tabela daquele solo, `input[data-campo="motivoAutor"]` e o botão `data-acao="confirmarAutor"`.
  - `confirmarAutor`:
    - com motivo vazio (só espaços), não grava nada e põe a classe `invalido` no input;
    - com motivo, grava `tipos[tipo].autores[esf] = autor` (ou `delete` quando `autor === ''`) e `autoresMotivo[esf] = motivo`;
    - limpa `tipos[tipo].adotada`, `app.verificados[tipo][solo]` e o detalhe;
    - mostra o aviso "Autor trocado: recalcule o solo <solo>.".

- [ ] **Step 1: Write the failing tests:**
  - `estaiada mostra aviso e não chama o motor`: `tipoEstrutura='estaiada'`, com etapa dimensionamento e um motor espião. O texto contém a frase, não há `[data-acao="calcular"]` e o espião registra 0 chamadas.
  - `resumo por solo mostra tipo adotado e autor que governa`: um item com `adotado:'tsb'` e `adotada.verificacao` em que `governa.verificacao='tombamento'` e `verificacoes.tombamento.autor='broms'` → `table.resumo-solos` contém "Tubulão sem base" e "Broms".
  - `trocar autor sem motivo não aplica`: injete dois autores em `app.resultados` (use o formato que `celulaTipo` já lê), dispare change no select com o valor `terzaghi`, clique em `confirmarAutor` com o input vazio. Confira que `tipos.tsb.autores` continua `{}` e que o input tem a classe `invalido`.
  - `trocar autor com motivo grava e pede recálculo`: o mesmo, com o motivo "ensaio local". Confira `autores.compressao === 'terzaghi'`, `autoresMotivo.compressao === 'ensaio local'`, `adotada === null` e o aviso com "recalcule".

- [ ] **Step 2: Run** `npm --prefix 2.0 test`. Expected: os testes novos falham.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `npm --prefix 2.0 test`. Expected: PASS.
- [ ] **Step 5: Commit**: `git commit -m "2.0: Dimensionamento com resumo por solo, estaiada e troca de autor"`.

### Task 8: Abas Tipificação e Quantitativos e esquemas

**Files:**
- Modify: `2.0/app/tela.js`, `2.0/estilos.css`
- Test: `2.0/tests_js/tela.test.js`

**Interfaces:**
- Consumes:
  - `F2.tipificacao.colar`, `avisos`, `totalLinha` e `resultadoSalvo` (Task 5);
  - `botoesAdotados`, `carregarDetalhe` e `chaveDet`, já existentes;
  - `F2.figuras.doRun`.
- Produces:
  - `telaTipificacao()`:
    - seletor de empreendimento;
    - tabela editável `table.tipificacao`, uma linha por torre da linha. Os inputs têm `data-path="linhas.<i>.torresLinha.<j>.…"`, com selects de estrutura, conjunto e solo;
    - `+ Torre`;
    - área "Colar do Excel": `textarea[data-campo="colarTipificacao"]` e o botão `data-acao="colarTipificacao"`. As linhas lidas são **acrescentadas**, e os problemas aparecem em `div.aviso-erro`;
    - a lista de `avisos`;
    - a coluna "Fundação" mostra o tipo adotado de cada pé, ou "—".
  - `telaQuantitativos()`, nesta ordem de cartões:
    1. "Fundações adotadas" da estrutura e do conjunto atuais: uma linha por solo adotado com tipo, geometria, concreto (m³), aço (kg) e escavação (m³), a partir de `resultadoDe`, que tenta primeiro `resultadoSalvo` e depois `app.verificados`. Cada linha tem o botão `data-acao="esquema" data-solo data-tipo`.
    2. "Esquemas": para o solo escolhido, o corte e a planta (`figuras.corte`, `figuras.planta` do run), carregados pelo mesmo mecanismo e cache do detalhe.
    3. "Total da linha": concreto, aço e escavação de `totalLinha`, mais a lista de pendentes.
    4. "Documento": os botões de `botoesAdotados('previa', …)`, imprimir, Word, Excel, a prévia em iframe e `botoesAdotados('dxf', 'DXF — ')`.

- [ ] **Step 1: Write the failing tests:**
  - `Tipificação: colar acrescenta torres e mostra problemas`: preencha a textarea com uma linha válida e uma com a estrutura "X" e clique em colar. Confira `linhas[0].torresLinha.length === 2` e que o `main` contém "estrutura".
  - `Tipificação mostra a fundação adotada de cada pé`: com o pé A no solo I adotado `sap`, a linha contém "Sapata".
  - `Quantitativos soma o total da linha`: o mesmo estado da Task 5. O cartão "Total da linha" contém `12,00` (concreto, com `fmt`) e nenhum pendente.
  - `Quantitativos mantém memória e DXF`: com um solo adotado e geometria, existem `[data-acao="previa"]` e `[data-acao="dxf"]`.

- [ ] **Step 2: Run** `npm --prefix 2.0 test`. Expected: os testes novos falham.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `npm --prefix 2.0 test`. Expected: PASS.
- [ ] **Step 5: Commit**: `git commit -m "2.0: abas Tipificação e Quantitativos e esquemas"`.

### Task 9: Autores na memória de cálculo e fechamento

**Files:**
- Modify: `2.0/app/saidas.js`, `2.0/app/relatorio20.js`, `docs/superpowers/specs/2026-12-07-fundacoes-2-0-fluxograma-design.md` (a linha "Situação")
- Test: `2.0/tests_js/saidas.test.js`, `2.0/tests_js/ponta_a_ponta.test.js`

**Interfaces:**
- Consumes: `F2.tipos.autoresDe` (Task 4) e os campos `autores` / `autoresMotivo` (Task 2).
- Produces:
  - `run.extras20.autores = [{solo, esforco, autor: nome, criterio: 'conservador'|'escolha', motivo|null}]`, para cada solo do run e cada esforço com autores do tipo:
    - sem escolha: `autor` = o nome do primeiro autor do registro (o único nesta etapa) e `criterio` = `'conservador'`;
    - com escolha: o nome do autor escolhido, `'escolha'` e o motivo.
  - Em `relatorio20.js`, dentro de "Critérios da 2.0", uma tabela "Autores dos métodos" com as colunas Solo, Esforço, Autor e Critério, mais o motivo quando houver. "Critério" mostra "mais conservador" ou "escolha do engenheiro".

- [ ] **Step 1: Write the failing tests:**
  - saidas: `run lista os autores de cada esforço`: para o tsb, `r.extras20.autores.filter(a => a.solo === 'I').map(a => a.autor)` inclui "Terzaghi", "Biarez (Grenoble)" e "Broms", todos com `criterio === 'conservador'`.
  - saidas: com `tipos.tsb.autores = {tombamento:'broms'}` e o motivo "x", a linha do tombamento tem `criterio === 'escolha'` e `motivo === 'x'`.
  - ponta_a_ponta: o HTML da memória (`memoriaHtml`) contém "Autores dos métodos" e "Biarez (Grenoble)".

- [ ] **Step 2: Run** `npm --prefix 2.0 test`. Expected: os testes novos falham.
- [ ] **Step 3: Implement.** No spec, troque a situação para "aprovado pela engenheira responsável em 08/12/2026".
- [ ] **Step 4: Run** the JS suite, then the Python suite. Expected: tudo passa nas duas. `python -X utf8 2.0/ferramentas/embutir.py --conferir` sai com 0.
- [ ] **Step 5: Commit**: `git commit -m "2.0: autores na memória de cálculo"`.
