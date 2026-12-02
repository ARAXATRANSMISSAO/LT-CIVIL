# Dimensionamento de Fundações 2.0 — documento de projeto

Data: 30/11/2026 · Situação: aprovado pela engenheira responsável em 30/11/2026

Itens marcados com **[decisão do projetista]** foram propostos durante a conversa e não vieram da engenheira responsável. Ela pode revisá-los. Os demais foram definidos por ela.

## 1. Intenção

O programa atual ([index.html](../../../index.html)) dimensiona fundações de torres de linha de transmissão em três tipos: sapata, tubulão sem base e tubulão com base. Ele só **verifica** a geometria que o engenheiro digita (D, L, A, a etc.). O engenheiro chega a essa geometria por tentativa e erro.

A versão 2.0 tem quatro objetivos:

- **Dimensionar sozinha.** A partir das cargas da torre e dos parâmetros do solo, ela encontra a geometria que atende e escolhe a de **menor profundidade**. As demais opções que atendem aparecem numa lista.
- **Pedir menos dados.** O que não muda entre obras fica num perfil "Padrão ARAXA". As cargas vêm de uma planilha Excel.
- **Ser fácil de usar** para engenheiros da ARAXA de qualquer nível, de estagiário a sênior. Quando algo não passa, o programa sempre diz por quê.
- **Ter um visual profissional**, nas cores da ARAXA, menos com "cara de IA", e números no padrão brasileiro.

O custo pelo SINAPI é um **extra**: ele mostra a opção mais barata, mas não decide nada.

## 2. Usuários

São engenheiros da própria ARAXA, de estagiário a sênior. Todos usam o mesmo programa. Os parâmetros técnicos ficam travados no Padrão ARAXA, e um modo avançado libera a edição.

## 3. Objetivos, não objetivos e o que seria fracasso

**Objetivos**
- Dimensionamento automático por tipo de fundação, com a regra de escolha da seção 6.3.
- Importação das hipóteses de carga por Excel.
- Motores de cálculo revisados, mais rápidos, com casos de referência automáticos e com os cálculos que hoje "não são habilitados" (seção 6.5).
- Custo estimado pelo SINAPI da UF da obra, atualizado todo mês.
- Tela nova no estilo C1 (seção 6.8), com números no padrão brasileiro em todas as saídas.

**Não objetivos**
- O programa **não** escolhe o tipo de fundação. O engenheiro escolhe, solo a solo.
- O programa **não** define γ, φ, c e aderência do solo. A parametrização é sempre do engenheiro.
- Ler as cargas direto dos PDFs dos fornecedores está fora. O caminho é o Excel.
- Servidor, login ou banco de dados estão fora. O programa continua sendo uma página estática.

**Seria fracasso, mesmo funcionando**
- Aprovar uma fundação que não atende porque considerou só uma hipótese "mais solicitante". Toda verificação roda **todas** as hipóteses.
- Mudar resultados validados sem que se saiba. Toda diferença em relação à versão 1 precisa ser intencional e documentada.
- Travar a tela durante a busca, ou deixar o usuário sem saber por que um solo não tem solução.
- Mostrar números em formato americano (0.80; 40,000) em qualquer saída.

## 4. Situação atual (para quem vai construir)

- **Tela:** [index.html](../../../index.html) é um pacote exportado e compactado, de cerca de 900 KB, com JS, fontes e imagens em base64 e gzip num manifesto. Não dá para editar de forma prática. A 2.0 **não** parte dele.
- **Motores Python** em [motor/](../../../motor/): [sapata.py](../../../motor/sapata.py), [tubulao_sem_base.py](../../../motor/tubulao_sem_base.py) e [tubulao_com_base.py](../../../motor/tubulao_com_base.py). Cada um expõe `rodar(entrada_json)` e roda no navegador via Pyodide. Foram convertidos de planilhas e notebooks e imitam o arredondamento do Excel (ROUND, ROUNDUP). Usam variáveis globais.
- **Saídas reaproveitáveis:**
  - memória de cálculo: [modelo/relatorio.js](../../../modelo/relatorio.js), padrão Eletrobras/Araxá, A4, com impressão e PDF;
  - DXF: [modelo/dxf.js](../../../modelo/dxf.js) e [motor/desenho_dxf.py](../../../motor/desenho_dxf.py), com ezdxf no Pyodide e [modelo/ezdxf-1.4.5-py3-none-any.whl](../../../modelo/);
  - Word: [modelo/docx.iife.js](../../../modelo/docx.iife.js);
  - Excel: exportação própria em `.xls`.
- **Fluxo atual:** linha → torres e tipificações → hipóteses de carga → solos (I, II, III…) → geometria por solo → calcular → exportar. Há salvar e abrir projeto em arquivo e salvamento automático no `localStorage` (`fundacoes_app_v1`).
- **Hospedagem:** GitHub Pages (`.nojekyll`).
- **Desempenho medido:** cerca de 0,75 s por combinação D×L no Python nativo, com o motor completo do tubulão sem base. As 84 combinações de um solo levaram 64 s. No Pyodide é mais lento.

## 5. Restrições

- Continua sendo uma página estática no GitHub Pages: abre pelo link, sem instalar nada.
- O cálculo roda no navegador (Pyodide).
- Os resultados da versão 1 são a referência. Qualquer mudança de resultado precisa estar listada (seção 6.5).
- A versão 1 continua no ar até a 2.0 passar nos casos de referência.
- A 2.0 é desenvolvida na pasta [2.0/](../../../2.0/).

## 6. Decisões

### 6.1 Fluxo e entradas

As etapas ficam no menu lateral, com ✓ nas que estão completas:

1. **Torre:** linha, torre e stub (secantes, alturas, projeções), excentricidades e afloramentos por solo, como hoje.
2. **Cargas:** importação do Excel (seção 6.2) ou digitação, como hoje.
3. **Solos:** parâmetros de cada solo e **tipo de fundação escolhido pelo engenheiro** para cada solo.
4. **Local (opcional):** UF da obra, para o SINAPI.
5. **Resultados**, **Desenho** e **Memória de cálculo**.

A estrutura de projeto atual é mantida:
- **Torre** é o tipo de estrutura. Ela tem stub, dados e as **cargas** nos dois sistemas da versão 1: ortogonais e retangulares.
- **Tipificação** é o conjunto de solos (I, II, III…) com seus parâmetros.
- Cada torre está ligada a uma ou mais tipificações.
- O dimensionamento roda por **torre × tipificação × solo**, com as cargas da torre.

**[decisão do projetista]** A 2.0 abre os arquivos de projeto salvos pela versão 1. O formato é o estado da tela (`dadosProjeto()` no script não compactado do [index.html](../../../index.html)), com `torres`, `tipificacoes`, `fund`, `mat` e `doc`.

**Padrão ARAXA:** fck, fyk, coeficientes γ, cobrimento, coeficientes geotécnico e estrutural, bitolas disponíveis de N1 e N2 e ângulo da base vêm pré-preenchidos e travados.
- O **modo avançado** libera a edição.
- Todo valor alterado fica marcado na tela e sai destacado na memória de cálculo, com o valor padrão e o valor usado.
- Os valores iniciais do Padrão ARAXA são os padrões atuais da versão 1.

### 6.2 Importação de cargas por Excel

- O programa oferece para baixar o **modelo de planilha ARAXA** (`.xlsx`) com as colunas: Torre · Hipótese · Tipo (Compressão ou Tração) · V · T · L.
- A unidade (kgf, tf ou kN) e o sistema de cargas (ortogonais ou retangulares, como na versão 1) são escolhidos em células do topo.
- A "Torre" do Excel é a torre (tipo de estrutura) do projeto.
- Um arquivo pode conter **várias torres**. Cada uma é associada à torre de mesmo nome no projeto, ou criada se não existir.
- **Tela de conferência obrigatória** antes de usar:
  - quantidade de hipóteses por torre;
  - valores convertidos para kgf;
  - linhas com problema destacadas (vazio, tipo desconhecido, torre duplicada).
- O engenheiro confirma ou cancela.
- O cálculo usa **todas** as hipóteses. Os resultados mostram qual hipótese governa cada verificação (compressão, arrancamento, tombamento, fuste/N1, N2, punção).

### 6.3 Dimensionamento automático

**Valores testados.** São definidos pela engenheira, exceto onde está marcado.

| Tipo | Variável | Valores |
|---|---|---|
| Tubulão (sem e com base) | D (fuste) | 0,60 · 0,80 · 1,00 · 1,20 m |
| Tubulão (sem e com base) | L (comprimento enterrado) | passos de 0,50 m. **[decisão do projetista]** de 2,00 a 12,00 m |
| Tubulão com base | Db | **[decisão do projetista]** passos de 0,50 m, de D + 0,50 até 3,00 m. Rodapé e ângulo (60°) seguem o Padrão ARAXA |
| Sapata | A e profundidade total | passos de 0,50 m. **[decisão do projetista]** A de 1,00 a 6,00 m; profundidade de 1,50 a 5,00 m |
| Sapata | a (fuste) | **[decisão do projetista]** o menor valor que atende o stub e as armaduras. Não é varrido livremente |
| Sapata | Lb | **[decisão do projetista]** o valor padrão da versão 1 (no Padrão ARAXA), respeitando os cobrimentos |
| Sapata | La | **[decisão do projetista]** começa no menor valor, em passos de 0,05 m, que satisfaz a rigidez `La + Lb ≥ (A − a)/3`. Se a punção ou a armadura não passar, La sobe em passos de 0,05 m até passar ou até esgotar a profundidade. Só então a combinação (A, profundidade) é descartada |

Os limites de faixa (L máximo do tubulão, A e profundidade da sapata) ficam no Padrão ARAXA e podem ser alterados no modo avançado.

**O que "atende" quer dizer:** são exatamente os mesmos critérios da coluna "situação" da versão 1, por tipo de fundação.
- **Sapata:** compressão (FS e empírico), deslizamento, arrancamento, tombamento, punção e rigidez. O FS USBR continua só informativo.
- **Tubulões:** compressão, tombamento, arrancamento, N1, N2 e Vsw > Vd, como hoje.
- Nenhum critério é acrescentado ou retirado.

**Regra de escolha:**
1. Entre as combinações que atendem, a **adotada** é a de **menor profundidade**.
2. **[decisão do projetista]** Em caso de empate, vence a de menor diâmetro ou menor A. Se ainda houver empate, a de menor volume de concreto.
3. Abaixo da adotada aparece uma **lista com as demais opções que atendem**: D, L (ou A e profundidade), concreto, aço, FS mínimo, o que governa e o custo, quando houver UF. **[decisão do projetista]** A lista mostra até 5 opções: a menor de cada diâmetro e a mais barata.
4. O engenheiro pode **adotar outra opção** da lista. A escolha manual fica registrada no projeto e na memória de cálculo.
5. **Não atende:** quando nenhuma combinação passa, o programa diz por quê, em linguagem simples. Exemplo: "Solo III não atende: até L = 12,00 m o arrancamento governa (FS 0,92 com D 1,20 e L 12,00). Considere tubulão com base." O motivo aparece para todos os usuários, não só no modo avançado.
6. O que hoje é exceção do motor passa a ser motivo de descarte, com texto. Exemplos: fora do ábaco, As > 8%, nenhum estribo atende.

**Modo "verificar geometria"** (definido pela engenheira): o engenheiro pode digitar a geometria de um solo (D e L; Db no tubulão com base; A, a, La, Lb e Lf na sapata), inclusive fora da grade de valores, e o programa só verifica, como na versão 1.
- O resultado mostra as mesmas verificações, o que governa e o motivo quando não atende.
- Na tela e na memória de cálculo, a geometria aparece como "digitada".
- Um projeto aberto da versão 1 entra nesse modo com as geometrias que já tinha.
- O botão **"Redimensionar"** roda a busca automática naquele solo.
- Os casos de referência (seção 6.5) usam esse modo.

**Transpasse padronizado entre solos:** mantém a regra atual, o maior valor entre os solos, aplicada depois da escolha.

### 6.4 Desempenho

- A busca roda num **Web Worker**, para a tela não travar, com barra de progresso por torre e solo.
- **Duas etapas:**
  1. Varrer as combinações só com as verificações **geotécnicas**, que são rápidas.
  2. Rodar as **armaduras e verificações estruturais** em ordem de profundidade, até achar a primeira que passa em tudo (essa é a adotada). Depois, rodar só as opções que vão para a lista.
- **N1 dos tubulões:** usa o método da envoltória N-M, padrão da versão 1, com a mesma resolução. **[decisão do projetista]** Não se simplifica o cálculo para ganhar velocidade, porque isso mudaria resultados.
- **Lista de alternativas:** **[decisão do projetista]** aparece primeiro com os resultados geotécnicos, que são imediatos. Aço, armaduras e custo de cada alternativa são completados em segundo plano, linha a linha. Enquanto uma linha não termina, ela mostra "calculando…" e não pode ser adotada.
- **Meta:** **[decisão do projetista]** a **opção adotada** de cada solo aparece em até cerca de 10 s por torre com até 3 solos, num notebook comum da empresa. A lista completa termina depois, em segundo plano.

### 6.5 Motores de cálculo

1. **Módulo comum.** Ábacos, envoltória N-M, materiais, arredondamentos, stub e seções saem dos três motores para um módulo compartilhado. Hoje esse código está copiado de forma idêntica nos três.
2. **Sem variáveis globais.** Cada cálculo recebe tudo pelos argumentos, o que é necessário para chamar o motor milhares de vezes na busca.
3. **Casos de referência.** Um conjunto de torres já validadas na versão 1 e nas planilhas vira teste automático. A cada alteração, os resultados são comparados. Toda diferença precisa constar na lista de mudanças intencionais abaixo.
4. **Mudanças intencionais de resultado.** Cada uma é registrada com o antes e o depois nos casos de referência.
   - **tan φ:** hoje é arredondado com 6 casas no 1º solo e 4 nos demais (`fatores_solo`). Passa a usar a mesma precisão para todos. **[decisão do projetista]** 6 casas.
   - **fbd:** a condição `fck_mpa <= 500` passa a ser `<= 50`, conforme a NBR 6118. Sem efeito até C50.
   - **Sapata, número de hipóteses:** hoje são no máximo 4 de compressão e 4 de tração (colunas `'BCDE'[i]` da planilha). Passa a aceitar qualquer quantidade.
   - **Sapata, fator 1,3 na tensão de borda:** hoje vale só para a 1ª hipótese de compressão (`adm_b = sadm*(1.3 if i==0 else 1)`). Passa a depender do **tipo de carga de cada hipótese** (definição da engenheira em 01/12/2026, que substitui a decisão anterior de aplicar em todas): **1,3 nas hipóteses de vento e 1,0 nas de construção/montagem**, só na verificação de compressão. As planilhas validadas confirmam a regra (hipóteses "A…" com 1,0). Cada hipótese tem o campo `tipo_carga` (vento | construcao); sem o campo, o motor usa vento. O FS empírico continua com 1,3 em todas, como na v1 e nas planilhas.
   - **Importação (plano 1B):** o arquivo de cargas ganha a coluna **Descrição**, copiada da lista de hipóteses do início da memória da torre (o código varia por fornecedor). O programa classifica pela descrição (vento → 1,3; construção, montagem ou manutenção → 1,0), guarda no projeto a relação código → tipo de cada fornecedor e mostra a classificação na tela de conferência. Hipótese não reconhecida fica destacada e bloqueia o cálculo até o engenheiro escolher; o programa não assume vento sozinho. Importa `.xlsx` e `.csv` (ponto e vírgula, vírgula decimal).
   - **Erro encontrado na planilha de sapata (não reproduzido):** na tensão de borda (linha 35), o teste de solo-cimento usa referência relativa (`IF(C6=…)`, `IF(D6=…)`…). Nas hipóteses 2 a 4 ele cai no nome da hipótese e usa sempre o peso do reaterro com solo-cimento, o que eleva a σborda em cerca de 6 %. A 2.0 usa o reaterro correto do solo.
5. **Cálculos novos (hoje "não habilitados"):**
   - **Esbeltez λ > 90 no fuste (sapata e tubulões):** segue a NBR 6118. Para 90 < λ ≤ 140, usa o pilar-padrão com relação M, N, 1/r, considerando a fluência. Acima de 140, a opção é descartada com o motivo.
   - **Sapata em solo coesivo (c ≠ 0):** arrancamento pelo método de Grenoble (Martin/Biarez) completo, com as categorias de solo coesivo. **[decisão do projetista]** A NBR 6122 não traz formulação. A categoria de solo de Grenoble é um campo novo do solo, preenchido pelo engenheiro, como os demais parâmetros.
   - **Sapata com D ≥ Dc:** modelo de ruptura localizada de Grenoble. **[decisão do projetista]**, pelo mesmo motivo.
   - Os resultados desses três cálculos saem marcados como "método novo, validar" até a engenheira conferir casos à mão. Depois disso a marca é retirada.

### 6.6 Custo pelo SINAPI (extra)

- **Atualização mensal automática:** uma tarefa no GitHub (GitHub Actions) baixa o SINAPI mais recente da Caixa, extrai só os insumos e composições usados e grava uma tabela pequena por UF junto do programa, com a referência (mês/ano), a UF e se é desonerado.
- **Itens** **[decisão do projetista]** (lista final a confirmar com a engenheira): concreto por fck, aço CA-50 (kg), escavação manual e mecânica (m³), reaterro compactado (m³), forma (m²) e solo-cimento (m³).
- **[decisão do projetista]** Padrão "não desonerado", com opção de trocar.
- O usuário escolhe a UF. A tela mostra "Preços: SINAPI mm/aaaa · UF". Ele pode editar qualquer preço manualmente, e a edição fica registrada.
- O custo é calculado com os quantitativos que o motor já gera (concreto, escavação, reaterro, aço) e aparece como coluna na lista de opções, com a marca "mais barata". **O custo não altera a opção adotada.**
- Sem UF informada, a coluna de custo não aparece.

### 6.7 Números no padrão brasileiro

- **Exibição:** vírgula no decimal e ponto no milhar (0,80 · 40.000 · R$ 6.420,15), com casas decimais fixas por grandeza.
- **Digitação:** aceita "0,8" e "0.8" e grava como número.
- **Saídas:** tela, Excel, memória de cálculo (Word/PDF) e textos do DXF seguem o mesmo padrão.
- **Excel:** os valores vão como números de verdade, não como texto.
- Uma única função de formatação é usada em todo o programa.

### 6.8 Visual (opção C1, escolhida)

- **Menu lateral claro**, com as etapas e ✓ nas concluídas. O item ativo tem fundo turquesa claro e uma barra turquesa à esquerda.
- **Sem logo e sem o nome "Fundações 2.0"** no topo do menu, por definição da engenheira. O menu começa direto pelas etapas.
- **Área de trabalho** com fundo cinza muito claro e conteúdo em cartões brancos com borda fina, sem sombras fortes e sem cantos muito arredondados.
- **Cores vindas do logo ARAXA:**
  - preto #16191B (texto e botão principal);
  - verde-água #30C8A0, turquesa #00B0B0 e ciano #039DCC (destaques);
  - turquesa escuro #00756F para texto sobre branco;
  - vermelho #B3261E só para "não atende".
- O turquesa é usado **com moderação**: item ativo, opção adotada e progresso.
- **Fonte:** Segoe UI / Arial, as do Windows. Números com algarismos tabulares, alinhados à direita nas tabelas.
- **Referência da tela de resultados:** o mockup C1 aprovado (cabeçalho "Torre · Solo · Tipo", tabela de opções com a linha adotada destacada, hipóteses que governam e aviso de "não atende" com borda vermelha).
- **Fora do estilo:** pílulas arredondadas, degradês decorativos, emojis e ícones em excesso. Esses elementos são justamente a "cara de IA" que se quer evitar.

### 6.9 Saídas

- A memória de cálculo, o DXF, o Word e o Excel continuam existindo, adaptados aos dados novos:
  - opção adotada;
  - escolha manual, quando houver;
  - hipóteses que governam;
  - valores alterados em relação ao Padrão ARAXA;
  - custo, quando houver UF;
  - métodos novos marcados.
- **Excel:** passa a ser `.xlsx` de verdade, com números nativos.

## 7. Abordagens consideradas

1. **Reformar o pacote atual.** É o mais rápido para trocar cores. Foi descartado porque o `index.html` é um pacote compactado e não editável na prática: as mudanças de fluxo seriam arriscadas e difíceis.
2. **Tela nova na pasta 2.0 com os mesmos motores, revisados.** — **escolhida**
   - Tela reescrita em arquivos legíveis e cálculo no navegador (Pyodide em Web Worker).
   - Reaproveita os motores, a memória de cálculo e o DXF.
   - Mantém o uso pelo link e a versão 1 no ar até a validação.
3. **Programa com servidor Python.** Seria 2 a 3 vezes mais rápido e simplificaria o SINAPI. Foi descartado porque exige servidor e TI e muda a forma de uso. Com a busca em duas etapas, a velocidade no navegador é suficiente.

## 8. Etapas de entrega

Cada etapa deixa o programa utilizável.

1. **Núcleo:**
   - motores revisados (módulo comum, sem globais, correções da seção 6.5, itens 1 a 4) com casos de referência;
   - dimensionamento automático em duas etapas num Web Worker;
   - tela C1, Padrão ARAXA e números brasileiros;
   - importação de cargas por Excel;
   - memória de cálculo, DXF e Excel adaptados.
2. **Custo SINAPI:** tarefa mensal, tabela por UF e coluna de custo.
3. **Cálculos novos:** λ > 90, Grenoble coesivo e Grenoble com D ≥ Dc.
4. **Tipificação (fase futura).** Detalhar num documento próprio quando chegar a vez.
   - NSPT digitado por sondagem, com coordenadas.
   - Ligação automática de cada sondagem à torre mais próxima.
   - Média de NSPT e resultados dos ensaios (cisalhamento seco e úmido, granulometria) mostrados ao lado dos parâmetros.
   - O engenheiro continua definindo γ, φ, c e aderência.

## 9. Em aberto

- **Casos de referência (recebidos em 30/11/2026).** Cinco planilhas validadas (`.xlsm`) estão na pasta `2.0/referencia/`:
  - sapata: torres M5SL e M5TR;
  - tubulão sem base: M5SLSC-T;
  - tubulão com base: M5SLSC-TB;
  - tubulão com 5 solos: M2SP.

  Os valores de entrada e os resultados salvos nas planilhas (aba Inputs e abas por solo) viram os casos de teste. As planilhas são abertas só para leitura, sem executar macros. Projetos salvos da versão 1 não foram fornecidos. A abertura desses arquivos é testada com projetos montados a partir das mesmas torres.
- **Confidencialidade.** As planilhas têm códigos de documento da ARAXA e do cliente. **[decisão do projetista]** A pasta `2.0/referencia/` fica fora do git (`.gitignore`), porque o repositório é publicado pelo GitHub Pages. Os testes guardam só os números de entrada e saída necessários, sem nomes de cliente nem códigos de documento.
- As abas `SPT` e `BD Fundações` das planilhas de tubulão servem de referência para a etapa 4 (tipificação).

## 10. Deixado a quem constrói

- Organização de arquivos e estrutura do código na pasta 2.0. Biblioteca de leitura e escrita de `.xlsx` (por exemplo, SheetJS).
- Como o Web Worker conversa com a tela e como o progresso é mostrado.
- Formato interno do projeto salvo, desde que a 2.0 abra os projetos da versão 1.
- Detalhes de layout das telas além da de resultados, seguindo o estilo C1.
- Como a tarefa do SINAPI localiza os arquivos da Caixa e quais códigos de composição correspondem a cada item.

## 11. Revisão de 02/12/2026: comparação dos tipos de fundação

Definida pela engenheira depois de usar a primeira versão da tela.

**Mudança de premissa.** O programa passa a calcular **os três tipos** (tubulão sem base, tubulão com base e sapata) **para cada solo**. O engenheiro compara os resultados e **adota um**. Essa decisão substitui o "O programa não escolhe o tipo de fundação" da seção 3: o programa continua sem escolher, mas agora calcula todos. O campo "Fundação" sai da aba Solos.

**Extensibilidade.** Cada tipo de fundação é uma peça registrada no programa: um motor Python na API, mais uma entrada na lista de tipos da tela. Bloco ancorado e viga L entram no futuro como novas colunas, sem reescrever a tela.

**Aba Dimensionamento** (substitui "Resultados"). Para cada solo:
- **Tabela comparativa dos tipos**, uma coluna por tipo:
  - geometria adotada;
  - FS de **cada tipo de esforço**, uma linha por esforço, com o FS obtido, o FS mínimo exigido e a hipótese que governa:
    - tubulões: compressão, tombamento, arrancamento, fuste (N1), cisalhamento (N2 / Vsw > Vd);
    - sapata: compressão (FS e empírico), tombamento, arrancamento, deslizamento, punção e rigidez;
    - quando um tipo não tem aquele esforço, a célula mostra "—"; FS abaixo do mínimo aparece em vermelho;
  - a verificação que governa;
  - valores principais: profundidade, concreto (m³), aço (kg) e escavação (m³);
  - armadura: N1 (quantidade × Ø), N2 (Ø e espaçamento) e a base da sapata;
  - situação ("atende" ou "não atende", com o motivo);
  - botão "Adotar". A adotada é a que vai para a memória, o DXF e o Excel.
- **Detalhe do tipo selecionado:**
  - modo **Programado** (busca automática, com a lista de alternativas) ou **Digitado** (geometria informada, como na versão 1), escolhido por tipo;
  - **desenhos na tela**: corte em escala com stub, níveis, solo e cotas, e planta com as barras N1 e o estribo N2 (as mesmas figuras da memória, portadas da versão 1);
  - **cálculo executado**: as tabelas de cada verificação, com os valores intermediários e a hipótese que governa (como a aba "Tabelas" da versão 1).

**Aba Torre.** Mostra E real, E transversal, E longitudinal, a inclinação e o e1 calculados pelo programa: E = H·√(sec² − 1), sendo H a altura vertical do stub e sec a secante da direção (β real, α transversal, α longitudinal). Equação confirmada pela engenheira (é a do Excel e a que o motor já usa em `calcular_stub`). Os campos E continuam opcionais: quando digitados, prevalecem sobre o calculado, e a tela mostra os dois.

**Aba Cargas.**
- Na importação, o engenheiro escolhe se o arquivo é de **vento (1,3)** ou **sem vento / construção (1,0)**, e todas as hipóteses do arquivo recebem esse tipo.
- A coluna **Descrição** sai do modelo e da conferência.
- Importar outro arquivo **soma** hipóteses às existentes; as de mesmo nome são atualizadas.
- A classificação por descrição e por código de fornecedor (seção 6.5, item 4) deixa de ser necessária.

**Desempenho.** São três buscas por tipificação, uma por tipo. A meta continua sendo cerca de 10 s por torre no navegador.
