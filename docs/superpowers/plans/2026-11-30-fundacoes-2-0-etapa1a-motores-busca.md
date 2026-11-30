# Fundações 2.0 · Etapa 1A: motores revisados e dimensionamento automático — Plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Criar em `2.0/motor/fundacoes/` um pacote Python com os três motores (sapata, tubulão sem base e tubulão com base) organizado da seguinte forma:
- código comum compartilhado e nenhuma variável global;
- as mudanças intencionais aprovadas aplicadas;
- busca automática da geometria de menor profundidade;
- casos de referência automáticos tirados das planilhas validadas.

**Architecture:** Os motores da versão 1 ([motor/](../../../motor/)) são copiados e refatorados em módulos menores, sem mudar resultados. Toda a refatoração é travada por testes "golden", que comparam com a saída da versão 1. A busca (`busca.py`) chama cada motor por solo e por geometria, em duas etapas: geotecnia rápida e, depois, estrutura. Uma API fina (`api.py`) é o único ponto que a tela (Plano 1B) vai chamar, via Pyodide num Web Worker.

**Tech Stack:** Python 3.12+ (o mesmo código roda no Pyodide; não usar recursos exclusivos do 3.13). Bibliotecas: numpy e pandas (só as que o Pyodide já carrega hoje). Testes: pytest. Leitura das planilhas: openpyxl, só nas ferramentas e nos testes, nunca no pacote.

**Spec:** [docs/superpowers/specs/2026-11-30-fundacoes-2-0-design.md](../specs/2026-11-30-fundacoes-2-0-design.md). Este plano cobre as seções 6.3, 6.4 e 6.5 (itens 1 a 4) e o modo "verificar geometria". A tela, a importação de Excel, as saídas, o Padrão ARAXA na tela e a abertura de projetos da versão 1 ficam para o **Plano 1B**.

## Global Constraints

- O pacote só importa da biblioteca padrão, `numpy` e `pandas`.
- Os motores da versão 1 em `motor/` **não são alterados**. Eles continuam servindo o `index.html` atual.
- Todo resultado da 2.0 é igual ao da versão 1 (tolerância relativa de 1e-9), exceto nas quatro mudanças intencionais da Task 4.
- Valores da busca, copiados da spec:
  - tubulão: D ∈ {0,60; 0,80; 1,00; 1,20} m e L de 2,00 a 12,00 m em passos de 0,50;
  - tubulão com base: Db de D + 0,50 até 3,00 m em passos de 0,50; rodapé 0,20 m e ângulo de 60°;
  - sapata: A de 1,00 a 6,00 m e profundidade total de 1,50 a 5,00 m, ambos em passos de 0,50; La em passos de 0,05 m.
- Regra de escolha: menor profundidade; em empate, menor D (ou A); depois, menor volume de concreto.
- Lista de alternativas: até 5 opções no total, contando a adotada.
- "Atende" usa exatamente os critérios da coluna "situação" da versão 1. O FS USBR é só informativo.
- **Confidencialidade:** nada vindo de `2.0/referencia/` entra no git. Isso vale para planilhas, números extraídos, nomes de pessoas e códigos de documento. Os casos versionados são **sintéticos**.
- Os testes rodam a partir da raiz do repositório com `python -m pytest 2.0/tests -q`.

## Review Focus

1. **Torre sem hipóteses de tração.** O arrancamento e o tombamento contam como "não se aplica" (atende) e a busca não pode quebrar. Teste na Task 5: `test_sem_tracao_dimensiona`.
2. **Estrutura falha em todas as geometrias** (geotecnia passa, mas As > 8% ou nenhum estribo atende). O resultado é "não atende" com o motivo estrutural, sem exceção. Teste na Task 5: `test_estrutura_falha_em_tudo_vira_motivo`.
3. **Combinações impossíveis na grade.** São casos como La + Lb ≥ profundidade, A ≤ a, ou Db ≤ D. Elas são puladas em silêncio e não aparecem como erro nem como "não atende". Teste na Task 5: `test_combinacoes_invalidas_sao_puladas`.
4. **Cargas grandes demais.** O motivo usa a maior geometria da grade, com a verificação que governa e o FS, e sugere tubulão com base quando o tipo é sem base e governa o arrancamento ou a compressão. Teste na Task 5: `test_nada_atende_motivo_maior_geometria`.
5. **Sapata em solo coesivo (c ≠ 0) antes da etapa 3.** Vira "não atende" com o código `metodo_nao_disponivel`, nunca uma exceção solta. Teste na Task 5: `test_sapata_coesiva_motivo`.

---

## Estrutura de arquivos

```
.gitignore                         (já ignora 2.0/referencia/)
2.0/
  requirements-dev.txt             pytest, numpy, pandas, openpyxl
  motor/fundacoes/
    __init__.py
    erros.py                       NaoAtende + códigos
    comum.py                       arredondamentos, concreto, seções, envoltória N-M, ábacos
    tubulao_sem_base.py            motor por contexto (sem globais)
    tubulao_com_base.py            idem
    sapata.py                      idem
    busca.py                       grade, duas etapas, escolha, alternativas, motivo
    api.py                         verificar / dimensionar / completar_alternativa / padrao_araxa
    padrao_araxa.json              materiais, armaduras e limites da grade
  ferramentas/
    gerar_golden.py                roda os motores v1 (motor/*.py) nos casos sintéticos
    extrair_referencias.py         lê as .xlsm e grava fixtures locais (gitignored)
    comparar_v1.py                 gera 2.0/MUDANCAS.md (antes × depois)
  tests/
    conftest.py
    casos/*.json                   casos sintéticos (versionados)
    golden/*.json                  saída v1 dos casos sintéticos (versionada)
    test_golden.py
    test_estrutura_pacote.py
    test_contexto.py
    test_mudancas.py
    test_busca.py
    test_api.py
    test_desempenho.py
    test_referencias.py            pula se 2.0/referencia/fixtures/ não existir
  MUDANCAS.md
```

---

### Task 1: Base de testes, casos sintéticos e golden da versão 1

**Files:**
- Create: `2.0/requirements-dev.txt`, `2.0/motor/fundacoes/__init__.py`, `2.0/motor/fundacoes/{sapata,tubulao_sem_base,tubulao_com_base}.py` (cópia dos v1), `2.0/motor/fundacoes/api.py`, `2.0/ferramentas/gerar_golden.py`, `2.0/tests/conftest.py`, `2.0/tests/casos/*.json`, `2.0/tests/golden/*.json`, `2.0/tests/test_golden.py`
- Delete: `2.0/2.0` (arquivo vazio)

**Interfaces:**
- Produces:
  - `fundacoes.api.verificar(entrada: dict) -> dict`. `entrada["tipo"]` ∈ `{"sapata", "tubulao_sem_base", "tubulao_com_base"}`. O resto de `entrada` é exatamente o JSON que o `rodar()` do motor v1 correspondente lê.
  - O retorno é o `json.loads` da saída v1.
  - Os casos ficam em `2.0/tests/casos/<tipo>_<n>.json` e o golden correspondente em `2.0/tests/golden/<tipo>_<n>.json`.
  - A fixture `casos` (em `conftest.py`) devolve uma lista de pares `(nome, entrada, golden)`.

- [ ] **Step 1: Instalar as ferramentas de teste**

Criar `2.0/requirements-dev.txt` com `pytest`, `numpy`, `pandas` e `openpyxl`, sem versões fixas.
Run: `python -m pip install -r 2.0/requirements-dev.txt`
Expected: instalação sem erro. `python -m pytest --version` mostra a versão.

- [ ] **Step 2: Escrever os casos sintéticos**

São 9 arquivos, 3 por tipo (`sapata_1..3`, `tubulao_sem_base_1..3`, `tubulao_com_base_1..3`). Os valores partem dos padrões da versão 1, que estão no script não compactado do `index.html`: procure `defFund(`, `defSap(`, `defaults()` e o objeto da torre com `cargas: { ort:`.

Requisitos:
- cada caso tem de 2 a 5 solos;
- no máximo 4 hipóteses de compressão e 4 de tração (limite da sapata v1);
- pelo menos um caso por tipo tem um solo que **não atende** (cargas maiores ou geometria pequena);
- um caso de tubulão sem base tem esbeltez acima de 90 num solo (L longo com D 0,60), para exercitar o erro.

Use números inventados, sem nada das planilhas de `2.0/referencia/`. A tração vai com `vertical_kgf` **positivo**, que é a convenção da versão 1 para os três motores.

- [ ] **Step 3: Implementar `ferramentas/gerar_golden.py`**

Assinatura: `python 2.0/ferramentas/gerar_golden.py [--fonte v1|2.0]`.
- `v1` (padrão): importa os módulos de `motor/` com `importlib` a partir do caminho, roda `rodar(json.dumps(entrada_sem_tipo))` e grava o resultado formatado (`indent=1`, `sort_keys=True`).
- `2.0`: usa `fundacoes.api.verificar`. É o modo usado na Task 4.
- Silenciar o `print` dos motores com `contextlib.redirect_stdout`.

Run: `python 2.0/ferramentas/gerar_golden.py`
Expected: 9 arquivos em `2.0/tests/golden/`.

- [ ] **Step 4: Escrever o teste golden**

```python
def test_verificar_igual_golden(casos):
    for nome, entrada, golden in casos:
        assert_quase_igual(api.verificar(entrada), golden, rel=1e-9, caminho=nome)
```

`assert_quase_igual` (em `conftest.py`) percorre dicts e listas recursivamente. Compara números com `math.isclose(rel_tol=rel, abs_tol=1e-12)` e o resto com `==`. Na falha, informa o caminho completo da chave.

- [ ] **Step 5: Rodar o teste e ver falhar**

Run: `python -m pytest 2.0/tests/test_golden.py -q`
Expected: FAIL, porque `fundacoes.api` ainda não existe.

- [ ] **Step 6: Copiar os motores v1 para `2.0/motor/fundacoes/` sem mudanças e criar `api.verificar`**

`api.verificar` escolhe o módulo pelo `tipo`, chama `rodar(json.dumps(...))` e devolve `json.loads(...)`. `conftest.py` coloca `2.0/motor` no `sys.path`.

- [ ] **Step 7: Rodar e ver passar**

Run: `python -m pytest 2.0/tests -q`
Expected: PASS.

- [ ] **Step 8: Commit**

```bash
git add 2.0/requirements-dev.txt 2.0/motor 2.0/ferramentas/gerar_golden.py 2.0/tests
rm -f 2.0/2.0
git commit -m "2.0: base de testes com casos sintéticos e golden da versão 1"
```

---

### Task 2: Módulo comum

**Files:**
- Create: `2.0/motor/fundacoes/comum.py`, `2.0/tests/test_estrutura_pacote.py`
- Modify: `2.0/motor/fundacoes/{sapata,tubulao_sem_base,tubulao_com_base}.py`

**Interfaces:**
- Produces: `fundacoes.comum` com tudo o que hoje está **idêntico** em dois ou mais motores. Entre outros: `arred_excel`, `arred_cima_excel`, `arred_baixo_excel`, `parametros_concreto`, `secao_circular`, `secao_quadrada`, `barras_circulares`, `barras_quadradas`, `caminho_ultimo`, `Envoltoria`, `envoltoria_pontos`, `fibras_circulo`, `fibras_quadrado`, `barras_circulares_xy`, `barras_quadradas_xy`, `contorno_mxmy`, `alfa_c`, `ABACO_52`, `ABACO_54`, `interpolar_abaco`, `Materiais`.
- O critério é a igualdade de código: confira com `diff` entre os motores. O que difere fica no motor, com o nome atual.

- [ ] **Step 1: Escrever os testes de estrutura**

```python
def test_sem_definicoes_duplicadas():
    # nomes de def/class de nível superior não podem se repetir entre os três motores
    assert duplicadas(["sapata", "tubulao_sem_base", "tubulao_com_base"]) == set()

def test_importacoes_permitidas():
    # todo import do pacote está na stdlib, numpy, pandas ou no próprio pacote
    assert importacoes_externas("2.0/motor/fundacoes") <= {"numpy", "pandas"}
```

Implemente os dois auxiliares com `ast`, no próprio arquivo de teste.

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest 2.0/tests/test_estrutura_pacote.py -q`
Expected: FAIL. `duplicadas` lista `arred_excel`, `Envoltoria`, `contorno_mxmy` etc.

- [ ] **Step 3: Mover o código idêntico para `comum.py` e importar nos motores**

- [ ] **Step 4: Rodar tudo**

Run: `python -m pytest 2.0/tests -q`
Expected: PASS, com o golden inalterado.

- [ ] **Step 5: Commit** — `git commit -m "2.0: código comum dos motores em fundacoes/comum.py"`

---

### Task 3: Motores por contexto, sem globais, com `NaoAtende` e verificação por solo

**Files:**
- Create: `2.0/motor/fundacoes/erros.py`, `2.0/tests/test_contexto.py`
- Modify: os três motores e `api.py`

**Interfaces:**
- Produces:
  - `erros.NaoAtende(Exception)` com `codigo: str` e `detalhe: dict`. `str(exc)` devolve **exatamente** a mensagem v1, para o golden continuar igual. Códigos:
    - `fora_abaco`
    - `as_maior_8`
    - `esbeltez_90`
    - `estribo_nao_atende`
    - `metodo_nao_disponivel` (solo coesivo; D ≥ Dc)
    - `fora_tabela_contato`
    - `fora_tabela_kc`
    - `geometria_invalida`
    - `fuste_curto`
  - Em cada motor:
    - `preparar(entrada: dict) -> Contexto`: um dataclass com materiais, cargas, stub, armaduras, solos e fatores. É tudo o que hoje são globais. A ordem dos solos em `ORDEM_SOLOS` continua existindo até a Task 4.
    - `verificar_solo(ctx: Contexto, solo: str, geometria: dict, etapa: str = "completa") -> dict`. `etapa` ∈ `{"geotecnia", "completa"}`. As chaves de `geometria` são as mesmas do v1:
      - tubulão sem base: `diametro_m`, `comprimento_enterrado_m`, `afloramento_min_m`, `afloramento_max_m`;
      - tubulão com base: além dessas, `diametro_base_m`, `altura_rodape_m` e `angulo_base_graus`;
      - sapata: o dict do solo v1, com `A`, `a`, `La`, `Lb`, `Lf`, `gmin`, `gmax` e os demais campos.
    - `verificar(entrada: dict) -> dict`: a saída v1, igual ao golden.
  - Retorno de `verificar_solo`:
    ```
    {"atende": bool,
     "verificacoes": {nome: {"fs": float|None, "hipotese": str|None, "atende": bool}},
     "governa": {"verificacao": str, "fs": float|None, "hipotese": str|None},
     "volume_concreto_m3": float,          # com afloramento máximo
     "profundidade_m": float,              # L do tubulão; La+Lb+Lf na sapata
     "linha": dict|None,                   # linha de resultados v1 (só na etapa "completa")
     "quantitativos": dict|None}
    ```
  - Nomes das verificações:
    - tubulões: `compressao`, `tombamento`, `arrancamento` (etapa geotecnia) e `n1`, `n2`, `vsw` (etapa completa);
    - sapata: `compressao`, `deslizamento`, `arrancamento`, `tombamento`, `rigidez` (geotecnia) e `puncao`, `n1`, `n2`, `base` (completa).
  - `governa` é a verificação que reprova com o menor FS. Se tudo atende, é a de menor FS.
  - `NaoAtende`, quando levantada dentro de `verificar_solo`, **propaga**. Quem decide o que fazer com ela é a busca.

- [ ] **Step 1: Escrever os testes**

```python
def test_sem_vazamento_entre_chamadas(casos):
    a, b = caso("tubulao_sem_base_1"), caso("tubulao_sem_base_2")
    ra1 = api.verificar(a); api.verificar(b); ra2 = api.verificar(a)
    assert_quase_igual(ra1, ra2, rel=0)

def test_modulos_sem_estado_global():
    # nenhum motor declara `global` nem atribui variável de módulo dentro de função
    assert usos_de_global("2.0/motor/fundacoes") == []

def test_geotecnia_bate_com_completa(casos):
    for nome, entrada, _ in casos:                      # todos os solos de todos os casos
      for solo in nomes_dos_solos(entrada):
        tipo = entrada["tipo"]
        ctx = motor(tipo).preparar(entrada); g = geometria_do_solo(entrada, solo)
        r_g = motor(tipo).verificar_solo(ctx, solo, g, "geotecnia")
        r_c = motor(tipo).verificar_solo(ctx, solo, g, "completa")
        for k, v in r_g["verificacoes"].items():
            assert r_c["verificacoes"][k] == v

def test_esbeltez_levanta_codigo():
    with pytest.raises(NaoAtende) as e: verificar_solo(ctx_esbelto, "V", geo_esbelta, "completa")
    assert e.value.codigo == "esbeltez_90"
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest 2.0/tests/test_contexto.py -q`
Expected: FAIL.

- [ ] **Step 3: Implementar**

- Trocar os globais por `ctx` passado como argumento.
- Trocar os `raise ValueError(...)` de regra de cálculo por `raise NaoAtende(codigo, detalhe, mensagem_v1)`.
- Reescrever `rodar()` e `verificar()` sobre `preparar` + `verificar_solo`.

A tabela `cel` (usada pela memória de cálculo) continua sendo preenchida como hoje.

- [ ] **Step 4: Rodar tudo**

Run: `python -m pytest 2.0/tests -q`
Expected: PASS, golden incluído.

- [ ] **Step 5: Commit** — `git commit -m "2.0: motores por contexto, NaoAtende com códigos e verificar_solo"`

---

### Task 4: Mudanças intencionais de resultado

**Files:**
- Create: `2.0/tests/test_mudancas.py`, `2.0/ferramentas/comparar_v1.py`, `2.0/MUDANCAS.md`
- Modify: `comum.py` (fbd), os três motores e `2.0/tests/golden/*.json` (regerado)

**Interfaces:**
- Consumes: `preparar` e `verificar_solo` (Task 3).
- Produces: `comparar_v1.py`, que roda os casos sintéticos nos motores v1 e na 2.0 e grava `2.0/MUDANCAS.md` com uma tabela `caso | solo | campo | v1 | 2.0 | mudança`.

- [ ] **Step 1: Escrever os testes**

```python
def test_tan_phi_nao_depende_da_posicao():
    # dois solos com os mesmos parâmetros, nas posições 0 e 1, dão o mesmo resultado
    r = api.verificar(entrada_com_solos_iguais("tubulao_sem_base"))
    assert r["resultados"]["A"]["fatores"] == r["resultados"]["B"]["fatores"]

def test_fbd_acima_de_c50():
    assert Materiais(fck_mpa=60, gamma_concreto=1.4, ...).fbd_mpa == 4.837
    assert Materiais(fck_mpa=25, gamma_concreto=1.4, ...).fbd_mpa == arred(0.7*0.3*25**(2/3)/1.4*2.25, 3)

def test_sapata_aceita_mais_de_4_hipoteses():
    e = caso("sapata_1"); e["cargas_compressao"] *= 2; e["cargas_tracao"] *= 2   # 8 de cada
    r = api.verificar(e)
    assert not r["erros"]
    assert len(r["tabelas"][solo]["compressao"]) == 8

def test_sapata_fator_13_em_todas():
    # mesma carga repetida nas posições 0 e 1 → mesmo FS de compressão
    linhas = api.verificar(sapata_com_hipoteses_repetidas())["tabelas"][solo]["compressao"]
    assert linhas[0]["FS_compressao"] == linhas[1]["FS_compressao"]
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest 2.0/tests/test_mudancas.py -q`
Expected: 4 FAIL.

- [ ] **Step 3: Implementar as quatro mudanças**

1. `fatores_solo(solo)` sem o parâmetro `indice`: tan φ sempre com 6 casas. A ordem dos solos sai do `preparar`.
2. `fbd_mpa`: trocar `<= 500` por `<= 50`.
3. Sapata: os laços sobre as hipóteses deixam de indexar `'BCDE'[i]` sem limite. As entradas de `cel` só são gravadas para `i < 4` (colunas B a E, que a memória de cálculo lê); as demais hipóteses entram só nas tabelas.
4. Sapata: `adm_b = sadm * 1.3` para todas as hipóteses de compressão.

- [ ] **Step 4: Regerar o golden a partir da 2.0 e gravar o comparativo**

Run: `python 2.0/ferramentas/gerar_golden.py --fonte 2.0 && python 2.0/ferramentas/comparar_v1.py`
Expected: `MUDANCAS.md` lista apenas campos explicados pelas quatro mudanças, cada linha com a coluna "mudança" preenchida.

Qualquer diferença que não se explique por uma das quatro mudanças é um defeito: corrija antes de seguir.

- [ ] **Step 5: Rodar tudo** — `python -m pytest 2.0/tests -q` → PASS

- [ ] **Step 6: Commit** — `git commit -m "2.0: mudanças intencionais (tan φ, fbd, hipóteses da sapata, fator 1,3) com comparativo"`

---

### Task 5: Busca automática por solo

**Files:**
- Create: `2.0/motor/fundacoes/busca.py`, `2.0/motor/fundacoes/padrao_araxa.json`, `2.0/tests/test_busca.py`

**Interfaces:**
- Consumes: `preparar` e `verificar_solo` de cada motor (Task 3) e `NaoAtende` com seus códigos.
- Produces:
  - `padrao_araxa.json` tem as chaves `materiais`, `armaduras`, `grade`, `tubulao_com_base` e `sapata`:
    - `materiais` e `armaduras` usam os valores atuais da v1, que estão no `defFund()` e no `defaults().mat` do `index.html`: fck 25, fyk 500, γ concreto 2,2 no tubulão e 1,4 nos demais, γ aço 1,15, concreto 2500, aço 7850, cobrimento 5, coeficientes geotécnico e estrutural 1,1, longitudinais "10, 12.5, 16, 20, 25", estribos "6.3, 8", espaçamentos 7/10/12/15;
    - `grade` tem `{"D": [0.6, 0.8, 1.0, 1.2], "L_min": 2.0, "L_max": 12.0, "L_passo": 0.5, "Db_folga_min": 0.5, "Db_max": 3.0, "Db_passo": 0.5, "A_min": 1.0, "A_max": 6.0, "A_passo": 0.5, "prof_min": 1.5, "prof_max": 5.0, "prof_passo": 0.5, "La_passo": 0.05, "a_opcoes": [0.6, 0.7, 0.8, 0.9, 1.0]}`;
    - `tubulao_com_base` tem `{"altura_rodape_m": 0.2, "angulo_base_graus": 60}`;
    - `sapata` tem `{"Lb": 0.2}`.
  - `busca.geometrias(tipo: str, solo_entrada: dict, grade: dict) -> Iterator[dict]`: devolve as geometrias válidas na ordem de escolha:
    1. profundidade crescente;
    2. depois D (ou A) crescente;
    3. depois Db crescente.

    Combinações impossíveis não são geradas.
  - `busca.dimensionar_solo(tipo: str, ctx, solo: str, solo_entrada: dict, grade: dict, progresso: Callable[[float], None] | None = None) -> dict`. Retorno:
    ```
    {"adotada": {"geometria": dict, "verificacao": <verificar_solo completa>} | None,
     "alternativas": [{"geometria": dict, "verificacao": <verificar_solo geotecnia>}],   # até 4
     "motivo": None | {"codigo": str, "verificacao": str|None, "fs": float|None,
                       "geometria": dict, "sugestao": "tubulao_com_base"|None}}
    ```
  - `solo_entrada` traz os afloramentos e os demais campos do solo que não variam (sapata: `sigma_adm`, `solo_cimento`, `gamma_sc`, barras etc.).

**Algoritmo** (o que a assinatura não determina):
1. **Etapa 1:** para cada geometria em ordem, rodar `verificar_solo(..., "geotecnia")`. Guardar as que atendem, até fechar as candidatas, e guardar o resultado da **maior geometria da grade** para usar no motivo.
2. **Etapa 2:** percorrer as candidatas em ordem e rodar `verificar_solo(..., "completa")`. A primeira que atende é a **adotada**.
   - **Sapata:** antes de descartar, testar `a` em `a_opcoes` crescentes e, para cada `a`, subir La de `La_passo` em `La_passo`. O La começa no mínimo de rigidez, `max(passo, (A − a)/3 − Lb)`, arredondado para cima no passo, e sobe até `La + Lb + 0,10 > profundidade`. O `Lf` é a profundidade menos La menos Lb.
   - `NaoAtende` conta como "não atende" daquela geometria.
3. **Alternativas:** a primeira candidata geotécnica de cada D (ou A) diferente do D (ou A) da adotada, em ordem, até 4.
4. **Motivo** (quando não há adotada):
   - se a maior geometria levantou `NaoAtende`, usa o código dela;
   - se não, usa o código `"nao_atende"` com o `governa` da maior geometria.

   A `sugestao` é `"tubulao_com_base"` quando o tipo é `tubulao_sem_base` e governa `arrancamento` ou `compressao`. Nos demais casos, é `None`.
5. Chamar `progresso(fração)` a cada geometria avaliada.

- [ ] **Step 1: Escrever os testes**

```python
def test_ordem_da_grade_tubulao():
    gs = list(busca.geometrias("tubulao_sem_base", solo_ent, GRADE))
    assert [(g["comprimento_enterrado_m"], g["diametro_m"]) for g in gs[:5]] == \
           [(2.0,0.6),(2.0,0.8),(2.0,1.0),(2.0,1.2),(2.5,0.6)]
    assert len(gs) == 4 * 21

def test_adotada_e_a_mais_rasa_que_atende():
    r = dimensionar("tubulao_sem_base_1", "I")
    adot = r["adotada"]["geometria"]
    # nenhuma geometria mais rasa (ou igual e de D menor) atende por completo
    for g in geometrias_antes_de(adot):
        assert not atende_completo(g)
    assert r["adotada"]["verificacao"]["atende"]

def test_alternativas_diametros_diferentes():
    r = dimensionar("tubulao_sem_base_1", "I")
    ds = [a["geometria"]["diametro_m"] for a in r["alternativas"]]
    assert len(ds) == len(set(ds)) <= 4 and r["adotada"]["geometria"]["diametro_m"] not in ds

def test_com_base_db_respeita_limites():
    for g in busca.geometrias("tubulao_com_base", solo_ent_tb, GRADE):
        assert g["diametro_base_m"] >= g["diametro_m"] + 0.5 - 1e-9 and g["diametro_base_m"] <= 3.0

def test_sapata_la_sobe_quando_puncao_falha():
    r = dimensionar("sapata_2", solo_com_puncao_critica)
    g = r["adotada"]["geometria"]
    assert g["La"] > minimo_rigidez(g)   # subiu além do mínimo

def test_sem_tracao_dimensiona():
    e = caso("tubulao_sem_base_1"); e["cargas_tracao"] = []
    assert dimensionar_entrada(e, "I")["adotada"] is not None

def test_estrutura_falha_em_tudo_vira_motivo():
    r = dimensionar_entrada(caso_momento_enorme_carga_vertical_pequena(), "I")
    assert r["adotada"] is None and r["motivo"]["codigo"] in {"as_maior_8", "estribo_nao_atende", "esbeltez_90"}

def test_combinacoes_invalidas_sao_puladas():
    for g in busca.geometrias("sapata", solo_ent_sap, GRADE):
        assert g["A"] > g["a"] and g["Lf"] > 0
    for g in busca.geometrias("tubulao_com_base", solo_ent_tb, GRADE):
        assert g["diametro_base_m"] > g["diametro_m"]

def test_nada_atende_motivo_maior_geometria():
    r = dimensionar_entrada(caso_tracao_enorme("tubulao_sem_base"), "I")
    m = r["motivo"]
    assert r["adotada"] is None and m["verificacao"] == "arrancamento" and m["fs"] < 1
    assert m["geometria"]["diametro_m"] == 1.2 and m["geometria"]["comprimento_enterrado_m"] == 12.0
    assert m["sugestao"] == "tubulao_com_base"

def test_sapata_coesiva_motivo():
    r = dimensionar_entrada(sapata_com_coesao(1000), "I")
    assert r["adotada"] is None and r["motivo"]["codigo"] == "metodo_nao_disponivel"
```

Os auxiliares (`dimensionar`, `geometrias_antes_de`, `atende_completo` etc.) ficam em `test_busca.py` e montam o `ctx` com `preparar`.

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest 2.0/tests/test_busca.py -q`
Expected: FAIL (o módulo `busca` não existe).

- [ ] **Step 3: Implementar `busca.py` e `padrao_araxa.json`**

- [ ] **Step 4: Rodar tudo** — `python -m pytest 2.0/tests -q` → PASS

- [ ] **Step 5: Commit** — `git commit -m "2.0: busca automática por solo (duas etapas, alternativas e motivo)"`

---

### Task 6: API para a tela

**Files:**
- Modify: `2.0/motor/fundacoes/api.py`
- Create: `2.0/tests/test_api.py`

**Interfaces:**
- Consumes: `busca.dimensionar_solo`, `preparar`, `verificar_solo` e `padrao_araxa.json`.
- Produces (é o contrato que o Plano 1B usa):
  - `api.padrao_araxa() -> dict`: o conteúdo de `padrao_araxa.json`.
  - `api.verificar(entrada) -> dict`: a geometria digitada, no modo "verificar geometria". Sem mudanças desde a Task 4.
  - `api.dimensionar(entrada: dict, progresso: Callable[[dict], None] | None = None) -> dict`:
    - `entrada` é igual à do `verificar`, mais `"grade"` (opcional; o padrão vem de `padrao_araxa()["grade"]`) e `"solos_dimensionar": [nomes]` (opcional; o padrão é todos).
    - As geometrias digitadas em `entrada` são ignoradas para os solos dimensionados.
    - `progresso` recebe `{"solo": str, "fracao": float}`.
    - Retorno: `{"solos": {nome: <dimensionar_solo>}, "transpasse": {"cm": float, "solo": str} | None, "erros": {nome: str}}`.
  - O transpasse de N1 segue a regra v1: o maior valor entre as adotadas, aplicado a todas, e cada uma guarda o seu valor em `transpasse_calculado_cm`.
  - `api.completar_alternativa(entrada: dict, solo: str, geometria: dict) -> dict`: o `verificar_solo(..., "completa")`, com a `NaoAtende` convertida em `{"atende": False, "motivo": {"codigo": ..., "detalhe": ...}}`.
  - Toda saída da API é serializável em JSON: sem `numpy.float64`, `NaN` ou `inf`. Use o `_limpa` da sapata v1 como base, movido para `comum.py`.

- [ ] **Step 1: Escrever os testes**

```python
def test_dimensionar_todos_os_solos_e_json():
    r = api.dimensionar(caso("tubulao_sem_base_1"))
    assert set(r["solos"]) == {s["nome"] for s in caso("tubulao_sem_base_1")["solos"]}
    json.dumps(r, allow_nan=False)

def test_transpasse_padronizado_entre_adotadas():
    r = api.dimensionar(caso("tubulao_sem_base_2"))
    vals = [s["adotada"]["verificacao"]["linha"]["transpasse_cm"] for s in r["solos"].values() if s["adotada"]]
    assert len(set(vals)) == 1 and vals[0] == r["transpasse"]["cm"]

def test_completar_alternativa_igual_verificar_solo():
    r = api.dimensionar(caso("tubulao_com_base_1")); s, alt = primeira_alternativa(r)
    assert api.completar_alternativa(caso("tubulao_com_base_1"), s, alt["geometria"])["verificacoes"].keys() >= {"n1", "n2"}

def test_progresso_chega_a_1():
    fr = []; api.dimensionar(caso("sapata_1"), lambda p: fr.append(p["fracao"]))
    assert fr and max(fr) == 1.0
```

- [ ] **Step 2: Rodar e ver falhar** — `python -m pytest 2.0/tests/test_api.py -q` → FAIL

- [ ] **Step 3: Implementar**

- [ ] **Step 4: Rodar tudo** — `python -m pytest 2.0/tests -q` → PASS

- [ ] **Step 5: Commit** — `git commit -m "2.0: API verificar/dimensionar/completar_alternativa"`

---

### Task 7: Desempenho

**Files:**
- Create: `2.0/tests/test_desempenho.py`
- Modify: `busca.py` e os motores, se for preciso

**Interfaces:**
- Consumes: `api.dimensionar`.

A meta da spec é a opção adotada em até cerca de 10 s por torre com 3 solos, no Pyodide. Como referência nativa, conta-se com o Pyodide 2,5 vezes mais lento: **4 s no Python nativo**.

- [ ] **Step 1: Escrever o teste**

```python
@pytest.mark.parametrize("nome", ["tubulao_sem_base_1", "tubulao_com_base_1", "sapata_1"])
def test_tres_solos_em_menos_de_4s(nome):
    e = com_tres_solos(caso(nome))
    t = time.perf_counter(); api.dimensionar(e); dt = time.perf_counter() - t
    assert dt < 4.0, f"{nome}: {dt:.1f} s"
```

- [ ] **Step 2: Rodar e medir** — `python -m pytest 2.0/tests/test_desempenho.py -q`. Registre os tempos.

- [ ] **Step 3: Otimizar só se falhar, sem mudar resultados**

Otimizações permitidas:
- calcular uma vez por solo o que não depende da geometria (fatores do solo, stub, materiais);
- etapa geotécnica sem montar DataFrame;
- guardar em cache a envoltória N-M por (seção, barras, bitola).

**Proibido:** reduzir `n_ang`, `n_t` ou o número de faixas e fibras. Isso mudaria resultados.

- [ ] **Step 4: Rodar tudo** — `python -m pytest 2.0/tests -q` → PASS, golden incluído

- [ ] **Step 5: Commit** — `git commit -m "2.0: busca dentro da meta de tempo"`

---

### Task 8: Casos de referência das planilhas validadas

**Files:**
- Create: `2.0/ferramentas/extrair_referencias.py`, `2.0/tests/test_referencias.py`
- Saída local (gitignored): `2.0/referencia/fixtures/*.json` e `2.0/referencia/comparacao.md`

**Interfaces:**
- Consumes: `api.verificar` (modo verificar geometria) e as cinco `.xlsm` de `2.0/referencia/`:

  | Arquivo | Tipo |
  |---|---|
  | `01b-7097-M5SL-S - R0Ab.xlsm` | sapata |
  | `01b-7097-M5TR-S - R0Ac.xlsm` | sapata |
  | `09-7097-M5SLSC-T-Estudo.xlsm` | tubulão sem base |
  | `09-7097-M5SLSC-TB.xlsm` | tubulão com base |
  | `09g-7097-TUBULÃO - M2SP - R0A.xlsm` | tubulão, 5 solos (confirmar sem ou com base pela aba Inputs) |

- Produces: uma fixture por planilha: `{"tipo": str, "entrada": <entrada da API>, "esperado": {solo: {campo: valor}}}`. Os campos comparados são:
  - tubulões: FS de compressão, tombamento e arrancamento; N1 (quantidade e bitola); N2 (bitola e espaçamento);
  - sapata: `FS_compressao_min`, `FS_deslizamento_min`, `FS_arrancamento_min`, `FS_tombamento_min`, `FS_puncao_min`, N1, N2 e a armadura da base.

**Como ler** (o que o implementador não tem como adivinhar):
- abrir com `openpyxl.load_workbook(caminho, data_only=True, read_only=True)` para pegar os valores calculados salvos, e com `data_only=False` para ver fórmulas. **Nunca** executar macros;
- as planilhas usam **nomes definidos** (`wb.defined_names`), como `nome_da_torre`, `X_real`, `D_I`, `Lf_reto_I`, `fck` e `Esp_stub`. Prefira o nome à coordenada;
- os motores v1 citam as células de origem nos comentários (por exemplo "Inputs!B71:F71" e "B147:B154"). Use essas citações para mapear entradas e resultados;
- os resultados por solo ficam nas abas de cada solo (`M5SL-S-I`, `M5SL-S-III`, `M2SP-T-I`…`V`) e, nos tubulões, na aba `Inputs`;
- **não** gravar nas fixtures nomes de pessoas, códigos de documento nem títulos. Gravar só números e os nomes de solo (I, II…).

- [ ] **Step 1: Escrever o teste**

```python
FIX = Path("2.0/referencia/fixtures")
pytestmark = pytest.mark.skipif(not FIX.exists(), reason="planilhas de referência ausentes (locais, fora do git)")

@pytest.mark.parametrize("arq", sorted(FIX.glob("*.json")) if FIX.exists() else [])
def test_bate_com_planilha(arq):
    f = json.loads(arq.read_text(encoding="utf-8")); r = api.verificar(f["entrada"])
    for solo, campos in f["esperado"].items():
        for campo, esperado in campos.items():
            obtido = extrair_campo(r, solo, campo)
            if isinstance(esperado, float): assert obtido == pytest.approx(esperado, rel=5e-3), (solo, campo)
            else: assert obtido == esperado, (solo, campo)
```

Uma diferença explicada por mudança intencional (Task 4) é marcada na fixture com `"mudanca": "<id>"` e pulada com essa justificativa.

- [ ] **Step 2: Implementar `extrair_referencias.py`**

Assinatura: `python 2.0/ferramentas/extrair_referencias.py`. Grava as fixtures e `comparacao.md`, com a tabela `planilha | solo | campo | planilha | 2.0 | ok?`.

- [ ] **Step 3: Rodar**

Run: `python 2.0/ferramentas/extrair_referencias.py && python -m pytest 2.0/tests/test_referencias.py -q`
Expected: 5 PASS.

Em caso de falha, verificar primeiro se a extração leu a célula certa. Se a diferença for real no motor, anotar em `comparacao.md` e informar a engenheira antes de mudar o cálculo.

- [ ] **Step 4: Confirmar que nada confidencial entrou no git**

Run: `git status --porcelain 2.0/referencia; git check-ignore 2.0/referencia/fixtures/x.json`
Expected: nenhum arquivo listado como novo. O `check-ignore` imprime o caminho.

- [ ] **Step 5: Commit** — `git add 2.0/ferramentas/extrair_referencias.py 2.0/tests/test_referencias.py && git commit -m "2.0: comparação automática com as planilhas validadas (fixtures locais)"`

---

## Depois deste plano

O **Plano 1B (tela)** consome `api.padrao_araxa`, `api.verificar`, `api.dimensionar` e `api.completar_alternativa` dentro de um Web Worker com Pyodide. Ele cobre:
- a tela C1;
- o Padrão ARAXA e o modo avançado;
- a importação de cargas por Excel, com a tração enviada com **V positivo** aos três motores, como o `index.html` v1 já faz (a mesma função `cg(C.tracao)`);
- a abertura dos projetos da versão 1;
- os números no padrão brasileiro;
- as saídas (memória de cálculo, DXF e `.xlsx`);
- a medição real de tempo no Pyodide.
