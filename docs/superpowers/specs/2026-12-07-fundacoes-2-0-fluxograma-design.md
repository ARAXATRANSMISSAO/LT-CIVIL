# Fundações 2.0 reorganizada pelo fluxograma: documento de projeto

Data: 07/12/2026 · Situação: aprovado pela engenheira responsável em 08/12/2026

Este documento complementa o [documento de projeto da 2.0](2026-11-30-fundacoes-2-0-design.md). Onde os dois divergem, vale este.

Os itens marcados **[decisão do projetista]** foram propostos por quem escreveu o documento e podem ser revisados pela engenheira. Os demais foram definidos por ela.

## 1. Intenção

A revisão de 02/12, que criou a aba Dimensionamento comparando os três tipos e tirou a escolha do tipo da aba Solos, ficou difícil de entender. A engenheira prefere a disposição de abas da primeira versão. Por isso, ela desenhou no Miro um fluxograma do programa ("Fluxograma do programa de fundações", transcrito no Apêndice A).

Esta etapa tem dois objetivos:
1. **Reorganizar as telas da 2.0 seguindo o fluxograma**, com a organização e o visual da primeira versão: menu lateral, cartões e uma aba por etapa do trabalho.
2. **Preparar o cálculo para vários autores por esforço.** Cada motor de cálculo passa a ser o método de um autor (Terzaghi, Décourt-Quaresma, Broms…), e um mesmo tipo de fundação pode ter mais de um autor para o mesmo esforço.

## 2. Objetivos, não objetivos e o que seria fracasso

**Objetivos desta etapa**
- Abas na ordem do fluxograma (seção 4).
- Estrutura de autores no motor e na tela (seção 5), já com os métodos que existem hoje como primeiro autor de cada esforço.
- Tipificação no fim do fluxo, por torre da linha e por pé, com dados do eletromecânico digitados (seção 4.5).
- Resultado por solo típico (I a V), como pede a nota "Geral" do fluxograma.

**Não objetivos desta etapa** (ficam para etapas seguintes, cada uma com seu documento ou revisão):
- Autores novos: Décourt-Quaresma, Aoki-Velloso, Alonso, Winkler, Curva P-y e Broms modificado (argila). Eles dependem das pendências P2 e P4 e, os dois primeiros, do perfil de SPT.
- Bloco ancorado (P6) e estaiadas (mastro e estai, incluindo viga L, tirante e sapata para mastro).
- Novas verificações estruturais (P1, P7, P8).
- Investigação geotécnica (sondagens, ensaios, QGIS).
- Importar o eletromecânico de planilha ou do PLS-CADD.
- SINAPI.

**Seria fracasso, mesmo funcionando**
- Mudar qualquer resultado já validado. Os métodos de hoje continuam dando os mesmos números, agora com o nome do autor.
- Esconder qual autor governou um esforço, ou trocar de autor sem deixar registro na memória.
- Perder o que a revisão de 02/12 entregou e a engenheira quis manter: E do stub calculado, importação por arquivo de vento ou sem vento, FS por esforço e desenhos na tela.
- Alterar os arquivos da primeira versão (o `index.html` da raiz, `motor/` e `modelo/`).

## 3. Restrições

As restrições do documento de 30/11 continuam valendo:
- página estática, aberta também por `file://`;
- cálculo em Pyodide num Web Worker;
- números no padrão brasileiro;
- planilhas de referência fora do git;
- os casos de referência continuam passando sem mudança de resultado.

## 4. Abas

Menu lateral, na ordem do fluxograma, com ✓ nas etapas concluídas (estilo C1 da seção 6.8 do documento de 30/11):

```
Série de estruturas │ Solos típicos │ Materiais │ Dimensionamento │ Tipificação │ Quantitativos e esquemas
```

| Aba nova | Substitui na 2.0 atual | Na primeira versão |
|---|---|---|
| Série de estruturas | Linhas e torres, Torre, Cargas | Estruturas |
| Solos típicos | Solos | Solos |
| Materiais | parte de Linhas e torres (padrão) | Materiais |
| Dimensionamento | Dimensionamento | Fundações + Comparar |
| Tipificação | (não existia) | (não existia) |
| Quantitativos e esquemas | Desenho, Memória de cálculo | Documento |

### 4.1 Série de estruturas
- No topo ficam o **empreendimento** (nome da linha e dados do documento) e a lista das estruturas da série.
- Ao selecionar uma estrutura, a tela mostra, em cartões:
  - **Tipo de estrutura:** autoportante ou estaiada.
    - Escolhendo estaiada, aparecem os campos de mastro e estai, mas o dimensionamento mostra "a implementar".
    - **[decisão do projetista]** O tipo fica gravado desde já, para não precisar migrar os projetos depois.
  - **Geometria do stub**, com o quadro do E calculado. Fica como hoje.
  - **Cargas:** entram **como na 2.0 atual** (definição da engenheira em 07/12/2026):
    - importação por CSV/XLSX, em que o engenheiro escolhe se o arquivo é de vento (1,3) ou sem vento (1,0);
    - um segundo arquivo soma hipóteses às existentes;
    - sem a coluna Descrição;
    - o sistema de cargas da estrutura fica como hoje;
    - a digitação continua possível.

    Os quatro grupos do fluxograma (com e sem vento, cada um retangular e oblíquo) **não** viram quatro campos separados. O cálculo usa todas as hipóteses, como hoje.
- O **BD de estruturas** do fluxograma é, nesta etapa, a própria série gravada no projeto. Um banco compartilhado pelo setor fica para depois.

### 4.2 Solos típicos
- Os parâmetros de cada solo (γ, φ, c, aderência, submerso), G mín e G máx (afloramento) e os parâmetros da sapata, como na aba Solos atual.
- **Vários conjuntos de solos típicos por projeto, por trecho ou região** (definição da engenheira em 08/12/2026). São as "tipificações" de solo de hoje, agora chamadas de "conjuntos de solos" para não confundir com a aba Tipificação.
  - Cada conjunto tem os seus solos (I, II, III…), e o solo III de um conjunto pode ser diferente do solo III de outro.
  - Cada estrutura continua ligada a um ou mais conjuntos, como hoje.
  - O dimensionamento continua por estrutura × conjunto × solo. Os projetos salvos não precisam juntar nem renomear solos.

### 4.3 Materiais
- fck, fyk, cobrimento, coeficientes γ, γf geotécnico e estrutural, pesos específicos e bitolas disponíveis, como na aba Materiais da primeira versão.
- Os valores vêm do Padrão ARAXA, e o modo avançado libera a edição.
- **[decisão do projetista]** A aba Materiais fica separada porque o fluxograma não mostra onde esses dados entram, e a primeira versão os tinha à parte.

### 4.4 Dimensionamento
- A tela segue a ordem do fluxograma: **estrutura → solo típico → tipo de fundação → geotécnico → solicitante ≤ resistente? → estrutural**.
  - Se não atende, redimensiona (busca do modo Programado).
  - Se atende, passa para o estrutural.
- Fica como na revisão de 02/12:
  - a comparação dos três tipos por solo;
  - os modos Programado e Digitado;
  - os desenhos na tela;
  - o cálculo executado;
  - o botão Adotar.
- **Muda o FS por esforço**: cada esforço mostra os seus autores lado a lado (seção 5.3).
- **Resultado por solo (I a V):** um quadro-resumo mostra, para cada solo típico, o tipo adotado, a geometria, o esforço e o autor que governam e a situação. Esse quadro é a nota "Geral" do fluxograma.

### 4.5 Tipificação
É nova. Corresponde a "escolha de pés", "eletromecânico" e "afloramento" do fluxograma.
- Uma tabela digitada com **as torres da linha**, uma linha por torre, com as colunas:
  - número/nome da torre;
  - estrutura (da série);
  - altura;
  - para cada pé (A, B, C, D):
    - conjunto de solos e solo típico;
    - afloramento (m);
  - fundação resultante, que é o tipo adotado no Dimensionamento para aquela estrutura e aquele solo.
- O programa avisa, sem bloquear:
  - quando a combinação estrutura × solo ainda não tem tipo adotado;
  - quando o afloramento do pé está fora do G mín/G máx do solo.
- **[decisão do projetista]** A tabela aceita colar várias linhas do Excel (Ctrl+V), além da digitação célula a célula, porque uma linha tem dezenas de torres.

### 4.6 Quantitativos e esquemas
- Esquema de corte da fundação, esquema de planta, seção e armadura, e quantitativos de concreto, aço e escavação de cada fundação adotada.
- Ficam aqui também a memória de cálculo, o DXF, o Word e o Excel, como hoje.
- **[decisão do projetista]** Com a Tipificação preenchida, a aba mostra também o **total da linha**: soma dos quantitativos de todos os pés de todas as torres.

## 5. Autores (motores por método)

### 5.1 Conceito
- Cada esforço geotécnico de cada tipo de fundação tem uma **lista de autores**.
- Um autor é um método de cálculo com:
  - nome (o do fluxograma);
  - a função que calcula o FS e a hipótese que governa;
  - uma marca de situação: **validado** (conferido com as planilhas) ou **método novo, validar**.
- Um autor novo é acrescentado à lista sem mexer nos outros.

### 5.2 Autores desta etapa
São os métodos que já existem, cada um com o nome do autor:

| Tipo | Esforço | Autor (método atual) |
|---|---|---|
| Tubulão sem base | Compressão | Terzaghi (capacidade de carga com Nc, Nq e Nγ e fatores de forma, menos o atrito lateral) |
| Tubulão sem base | Arrancamento | Biarez / Grenoble |
| Tubulão sem base | Tombamento | Broms (empuxo passivo, Kp·γ·D·L³/2) |
| Tubulão com base | Compressão | Terzaghi |
| Tubulão com base | Arrancamento | Biarez / Grenoble |
| Tubulão com base | Tombamento | Broms |
| Sapata | Compressão | Terzaghi (tensão de borda e FS da planilha) |
| Sapata | Arrancamento | Biarez / Grenoble |
| Sapata | Tombamento, deslizamento | "Sapata" (método da planilha, pendência P3) |

- **P4:** o método de Grenoble é o de Biarez e Barraud. O programa mostra "Biarez (Grenoble)" até a engenheira confirmar o nome.
- As verificações estruturais (N1, N2, Vsw, base, punção, rigidez) continuam com um método só nesta etapa. A lista de autores vale só para os esforços geotécnicos.

### 5.3 Como o resultado funciona (opção C, escolhida pela engenheira)
1. O programa calcula **todos os autores** de cada esforço.
2. Na tela, cada esforço mostra uma linha por autor, com o FS e a hipótese que governa. O **mais conservador** (menor FS) vem marcado como o que vale.
3. O engenheiro pode **trocar o autor** de um esforço. Ao trocar, o programa pede o motivo, recalcula e registra a troca e o motivo na memória de cálculo.
4. "Atende" passa a querer dizer: em cada esforço, o autor que vale tem FS ≥ 1,00.
5. **[decisão do projetista]** A troca de autor é feita por **estrutura × solo × tipo × esforço**, o mesmo nível em que se adota o tipo.
6. **[decisão do projetista]** A busca automática (Programado) usa o autor que vale em cada esforço: o mais conservador ou o escolhido.

Nesta etapa cada esforço tem um autor só. A tela já deve funcionar com um ou com vários: com um autor, aparece uma linha só, sem botão de troca.

### 5.4 No motor Python
- Cada módulo de fundação passa a declarar seus autores por esforço num registro (`AUTORES`).
- A verificação devolve, por esforço:
  - os resultados de cada autor;
  - qual vale e por quê ("mais conservador" ou "escolha do engenheiro").
- O formato atual de `verificacoes[esforço]`, com `fs`, `hipotese` e `atende`, continua existindo e reflete o autor que vale. Assim, a memória, o DXF e o Excel continuam funcionando.

## 6. Abordagens consideradas

1. **Reorganizar a 2.0 atual com a organização e o visual da primeira versão** (**escolhida** pela engenheira):
   - reaproveita o motor Python, a importação, o E do stub, os desenhos, as saídas e os testes;
   - muda as telas;
   - acrescenta o registro de autores.
2. **Copiar a primeira versão para a pasta 2.0 e ligar o cálculo novo.** Ficaria idêntica ao que a engenheira conhecia. Foi descartada porque o `index.html` da primeira versão é um pacote compactado de quase 1 MB, sem testes de tela, e cada etapa futura ficaria cara e arriscada.
3. **Refazer as telas do zero.** Foi descartada porque joga fora telas testadas sem ganho sobre a abordagem 1.

## 7. Decisões da revisão do documento

- **[decisão do projetista]** G mín, G máx e os parâmetros da sapata continuam por **estrutura × solo**, como hoje (`fund[estrutura][conjunto][solo].afl` e `.sap`), para nenhum valor de entrada já validado mudar. Na aba Solos típicos eles aparecem numa tabela com uma coluna por estrutura.
- **[decisão do projetista]** Um projeto pode ter vários empreendimentos (as `linhas` de hoje). Cada um tem a sua Tipificação e o seu total.
- **[decisão do projetista]** O quadro "Resultado por solo" do Dimensionamento mostra a estrutura selecionada. A visão estrutura × solo do projeto inteiro fica na Tipificação.
- **[decisão do projetista]** A altura da torre e o afloramento do pé, nesta etapa, só informam e geram avisos. Não mudam cargas, stub nem geometria. O total da linha soma os quantitativos da geometria adotada.
- **[decisão do projetista]** Os autores que já existem começam como "validado", porque reproduzem as planilhas conferidas. As pendências P3 e P7 tratam do nome do método e de verificações que faltam, não da validação dos números de hoje.

## 8. Perguntas para a engenheira

Respondidas em 07 e 08/12/2026: cargas como na 2.0 atual (seção 4.1) e vários conjuntos de solos (seção 4.2). Não há perguntas em aberto.

## 9. Deixado a quem constrói

- Como converter o estado salvo (v3 → v4) e abrir os projetos antigos sem perder dados. Os projetos da revisão de 02/12 e os da primeira versão precisam abrir.
- O layout de cada aba dentro do estilo C1 e dos cartões da primeira versão.
- Os nomes internos do registro de autores, desde que a tela leia da mesma lista.
- A ordem das tarefas da implementação.

## Apêndice A. Fluxograma (transcrição)

Legenda: aba do programa · BD do setor · entrada · fundação · verificação · motor de cálculo · a implementar (tracejado).

**Entradas:**
- CSV carga com vento (retangular, oblíqua) e sem vento (retangular, oblíqua), geometria do stub e tipo de estrutura (autoportante; estaiada: mastro, estai) → BD estruturas.
- BD estruturas + empreendimento → **Série de estruturas**.
- Investigação geotécnica: referências, QGIS, sondagens (SPT, mista), ensaios (caracterização, cisalhamento direto) → **Parâmetros dos solos típicos**.

**Dimensionamento das fundações:**
- **Autoportantes, geotécnico:**
  - Tubulão sem base:
    - compressão: Terzaghi, Décourt-Quaresma, Aoki-Velloso, Alonso (P2);
    - arrancamento: Biarez (P4), Décourt-Quaresma, Aoki-Velloso;
    - tombamento: Broms, Broms modificado (argila), Winkler (P2), Curva P-y (P2).
  - Tubulão com base:
    - compressão: Terzaghi, Alonso (P2);
    - arrancamento: Biarez (P4);
    - tombamento: os mesmos quatro do tubulão sem base.
  - Sapata (P7):
    - compressão: Terzaghi, Alonso (P2);
    - arrancamento: Biarez;
    - tombamento e deslizamento: Sapata (P3).
  - Bloco ancorado (P6): compressão e arrancamento do bloco.
- **Autoportantes, estrutural:**
  - tubulões: flexo-compressão, flexo-tração e cisalhamento (ábacos 5.2/5.4, P1);
  - sapata: armadura principal do fuste (ábaco 3.8), flexão da base (superior e inferior), flexo-tração e flexo-compressão do fuste, flambagem, cisalhamento, punção (tabela kc/ks, P1);
  - bloco ancorado: fuste e bloco (faces, cisalhamento), fendilhamento, ancoragem dos chumbadores; aderência concreto-rocha, ancoragem na argamassa, cisalhamento da rocha e do maciço, volume de rocha reagente.
- **Estaiadas:**
  - mastro: tubulão com base, sapata para mastro (P5), bloco ancorado, com geotécnico e estrutural;
  - estai:
    - tubulão sem base para estai e tubulão com base para estai (arrancamento e tombamento com os mesmos autores);
    - viga L: empuxo (P5); estrutural com flexão longitudinal e transversal, fretagem, punção da chapa, pressão de contato e espessura da placa;
    - tirante (P8).
- Em cada ramo: **solicitante ≤ resistente?** Não atende: redimensionar. Atende: segue.

**Saídas:**
- **Tipificação:** escolha de pés, eletromecânico, afloramento.
- **Quantitativos e esquemas:** corte da fundação; planta, seção e armadura; concreto, aço e escavação.

**Pendências do fluxograma:**
- P1: motores estruturais (kc/ks, ábacos 3.8, 5.2 e 5.4; Pinheiro ou Venturini).
- P2: Winkler, Curva P-y e Alonso não estão nas planilhas.
- P3: método "Sapata" de tombamento e deslizamento.
- P4: Biarez ou Grenoble.
- P5: sapata para mastro e empuxo da viga L (Rankine).
- P6: detalhar os chumbadores do bloco ancorado.
- P7: tensão de borda e mínima da sapata.
- P8: tirante sem verificações.
- Geral: resultado por tipo de solo.
