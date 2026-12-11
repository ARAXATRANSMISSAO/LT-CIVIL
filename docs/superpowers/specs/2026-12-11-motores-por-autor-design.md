# Motores por autor — projeto

Data: 11/12/2026 · Branch: `fundacoes-1.1` · Programa: tela da v1 (`fonte_v1/tela.html` → `index.html`)

## Intenção

Cada autor (método de cálculo) passa a ser um **motor próprio**, que roda sozinho: recebe os dados já prontos e devolve
o resultado completo daquele esforço. Hoje os autores ficam em arquivos separados (`motor/autores/.../calculo.py`), mas
são só funções coladas dentro do motor geral do tipo (`motor/sapata.py`, `motor/tubulao_sem_base.py`,
`motor/tubulao_com_base.py`). Quem decide qual autor usar, quais hipóteses percorrer e como montar a saída é o motor geral,
e os autores dependem de funções dele (`arred_excel`, `fatores_solo`, classes `Solo`/`Geometria`…).

O porquê: a aba de dimensionamento de cada tipo (já existente na tela) compara os autores por esforço — compressão,
arrancamento, tombamento — e a usuária escolhe qual vai para o relatório. Para isso cada autor precisa chegar pelo mesmo
caminho, e um autor novo (Curva P-y, Décourt-Quaresma, Aoki-Velloso, Alonso) precisa entrar criando só a sua pasta, sem
mexer no motor geral.

**Decisões da usuária (11/12/2026):**
- A dimensão da fundação é definida uma vez (entrada ou "Calcular dimensão ótima") e é a mesma para todos os autores.
  Os autores só verificam se ela atende; não entram na busca da dimensão.
- A aba de comparação mostra **o que está no relatório**, verificação por verificação — não só os esforços geotécnicos.
- Na armadura do fuste (N1) o método do relatório é **apenas a envoltória** (NBR 6118).
- O **ábaco fica**, como motor próprio, para conferir a coerência com a planilha Excel antiga enquanto o programa está em
  validação. No cartão N1 ele aparece como **"informativo — conferência com a planilha"**, ao lado da envoltória, e não
  pode ser escolhido para o relatório.

### Cartões da aba de comparação (seguindo as seções "Dimensionamento" do relatório)

| Cartão | Tubulão sem base | Tubulão com base | Sapata | Métodos hoje |
|---|---|---|---|---|
| Compressão | ✓ | ✓ | ✓ | Terzaghi (sapata: + critério empírico) |
| Deslizamento | | | ✓ | método da planilha |
| Arrancamento | ✓ | ✓ | ✓ | Biarez |
| Tombamento | ✓ | ✓ | ✓ | Broms planilha, Broms livro, Winkler arenoso/argiloso (tubulões); método da planilha (sapata) |
| Armadura do fuste (N1) | ✓ | ✓ | ✓ | envoltória NBR 6118 (relatório); ábaco (informativo, conferência com a planilha) |
| Estribos (N2) | ✓ | ✓ | ✓ | um método |
| Armadura da base | | ✓ (se o relatório tiver) | ✓ | um método |
| Punção | | | ✓ | um método |

Proposta aceita pela usuária: cartões estruturais iguais aos geotécnicos (resultado, atende/não atende, detalhe ao
clicar); com um só método, o cartão não oferece escolha. "Armaduras adotadas", "Resumo das verificações" e
"Quantitativos" são consolidações e ficam fora da aba (seguem no relatório e na aba de resultados).
Os chips de autores ainda inexistentes (Décourt-Quaresma, Aoki-Velloso, Alonso, P-y, Broms modificado) continuam como
"aguardando".

## Objetivos

1. **Contrato único de autor.** Toda pasta de autor tem um `calculo.py` que declara quem ele é (nome, esforço, tipos de
   fundação a que se aplica, fonte, situação: "validado (planilha)" ou "método novo, validar") e uma função de cálculo que
   recebe um **pacote** e devolve um **resultado**, sempre no mesmo formato.
2. **Autor roda sozinho.** O `calculo.py` não usa nada do motor geral. Ajudas comuns a vários autores (arredondamento como
   o Excel, Kp, tabelas do cap. 15) ficam em arquivo comum dentro de `motor/autores/`, carregado junto do autor.
   Cada pasta tem um exemplo de pacote e é possível rodar o autor isolado com ele.
3. **Motor do tipo vira maestro.** O motor do tipo monta a geometria, o peso próprio, as cargas e o que não depende de autor
   (ver "Pacote"), chama **todos os autores registrados** para cada esforço e entrega a lista de resultados.
   Os métodos estruturais (N1 por envoltória, N2, base, punção) também viram motores com o mesmo contrato, um por pasta.
   Quantitativos, armaduras adotadas e transpasse padronizado continuam no motor do tipo (são consolidação).
   Há dependências que o maestro respeita na ordem: N2 (bitola do estribo) → N1 → autores que usam o Mu da N1
   (Broms do livro).
6. **A aba de comparação lê a lista do motor.** Nome, esforço, situação e resultado de cada autor vêm do próprio motor;
   um autor novo aparece na aba sem editar a tela, com um detalhamento padrão (valores de `detalhe` e `passos`).
   Os detalhamentos especiais que já existem (fórmulas de Terzaghi, Broms, Winkler…) continuam desenhados na tela.
   A aba ganha os cartões estruturais da tabela acima.
4. **Nada muda nos números validados.** Os 10 autores "validado (planilha)" dão exatamente os mesmos valores de hoje: todos
   os `validar.py` passam sem regravar `esperado.json`. Broms do livro e Winkler também mantêm os valores atuais.
   O mesmo vale para a parte estrutural: a saída completa de `rodar` (armaduras, quantitativos, transpasse) dos exemplos
   existentes deve ser igual antes e depois; os métodos estruturais ganham pasta própria com `validar.py` e `esperado.json`
   gravado a partir dos valores atuais.
5. **Tela e relatório continuam funcionando.** A aba de comparação lê os autores do novo formato; os campos que a tela, o
   relatório (`modelo/relatorio.js`), o DXF e a busca da dimensão ótima usam hoje (`fs_compressao`, `fs_tombamento`,
   `tombamento`, `detalhe_tombamento`…) continuam preenchidos pelo autor padrão de cada esforço (o da planilha).

## Fora do escopo (não-objetivos)

- Autores novos (Curva P-y, Décourt-Quaresma, Aoki-Velloso, Alonso, Broms modificado): só ficam fáceis de acrescentar.
- Mudar fórmulas, critérios ou fatores de qualquer autor.
- Mudar a busca da dimensão ótima (`motor/busca/tubulao.py`) ou o critério ARAXA de dimensão ótima.
- Redesenho do relatório, ou da tela além dos cartões novos da aba de comparação.
- O texto desatualizado do cartão "Dimensão ótima" na tela (correção à parte).
- A versão 2.0 (`2.0/`).

## O que faria isto ser um fracasso mesmo funcionando

- Qualquer número validado mudar, mesmo na última casa.
- O `index.html` aberto direto do disco (sem servidor) parar de calcular.
- Um autor com erro derrubar o cálculo inteiro do tipo (hoje um erro em Broms do livro/Winkler vira aviso no chip; isso
  vale para todos os autores).
- Geometria, peso próprio ou cargas copiados para dentro dos autores (duas contas da mesma coisa que podem divergir).

## Restrições

- O programa roda no navegador com Pyodide. Os motores são buscados em `motor/` quando o site está publicado ou servido, e
  usam a cópia embutida no `index.html` quando aberto do disco. `motor/embutir.py` e a lista `MOTORES.partes` da tela
  precisam continuar iguais entre si (ou ser substituídos por um mecanismo único).
- Hoje as partes são concatenadas num único espaço de nomes Python; com o contrato único, vários autores terão funções com o
  mesmo papel. Os nomes não podem colidir (cada autor em seu próprio espaço de nomes, ou nomes únicos registrados).
- Fluxo de edição: editar `fonte_v1/tela.html` e os motores, depois `python -X utf8 fonte_v1/montar.py` e
  `python -X utf8 motor/embutir.py`. Não publicar nem dar push sem a usuária pedir.
- Autores do cap. 15: qualquer divergência com a planilha é levada à usuária como pergunta (não se aplica aqui, pois as
  fórmulas não mudam).

## Abordagens consideradas

- **A. Contrato padrão + maestro (escolhida).** Cada autor recebe o mesmo pacote e devolve o mesmo formato; o motor do tipo
  calcula o que é comum uma vez e chama os autores. Geometria e estrutura ficam num só lugar; autor novo = pasta nova.
- **B. Motor totalmente independente por autor.** Cada autor calcula a própria geometria, peso próprio e cargas. Roda sem
  nada em volta, mas a mesma geometria ficaria copiada em ~12 lugares; uma correção esquecida em um deles daria resultados
  diferentes para a mesma fundação. Descartada.
- **C. Só reorganizar pastas.** Não faz o autor rodar sozinho. Descartada.

A usuária escolheu A em 11/12/2026, ao confirmar que a dimensão é a mesma para todos os autores.

## Desenho

### Pacote (entrada de um autor)

Dados simples (dicionários e números, sem classes do motor geral), montados pelo motor do tipo:

- `tipo_fundacao`: `sapata` | `tubulao_sem_base` | `tubulao_com_base`
- `solo`: nome, γ, φ, c, σadm de referência, solo-cimento, ordem na tipificação e os fatores do solo já calculados (Kp etc.)
- `geometria`: a dimensão definida (D/A, L enterrado, G mín/máx, base…) e o que deriva só dela (pesos próprios, áreas, alturas)
- `materiais`: fatores (γf geotécnico etc.)
- `cargas`: lista de hipóteses de compressão e de tração (V, T, L/H, tipo de carga)
- `solicitacoes` (quando dependem só de geometria + cargas, não de autor): ex. tensões de contato da sapata por hipótese
- `estrutural` (opcional): valores da parte estrutural que um autor usa — hoje o Mu da armadura N1 no Broms do livro

### Resultado (saída de um autor)

- `autor`: id, nome, esforço, fonte, situação
- `fs`: o fator de segurança que governa (menor entre as hipóteses)
- `atende`: sim / não / não se aplica (com motivo, ex. "solo sem coesão")
- `hipoteses`: o valor por hipótese de carga
- `detalhe` e `passos`: os valores intermediários para a memória de cálculo
- `erro`: texto, quando o autor falhar (sem derrubar os demais)

### Maestro (motor do tipo)

Para cada solo: monta o pacote → para cada esforço do tipo, roda todos os autores aplicáveis → grava
`resultados[solo]["autores"][esforço][id_autor] = resultado` → copia os valores do autor padrão de cada esforço para os
campos que a tela, o relatório, o DXF e a busca já usam. A função `autores_tombamento` deixa de existir, absorvida por isso.

### Validação

- Os `validar.py` existentes continuam rodando o motor completo e comparando com `esperado.json` (prova de que nada mudou).
- Cada pasta ganha a possibilidade de rodar o autor isolado com o seu exemplo de pacote.
- Os exemplos `exemplo*.json` atuais são entradas do motor completo; os pacotes isolados são novos e gerados a partir deles.

### Falhas e cálculos antigos (decisões de quem escreveu, para conferir)

- **Autor padrão com erro:** o solo inteiro vai para `erros`, como hoje — tela, relatório, DXF e busca nunca recebem uma
  linha pela metade. **Outro autor com erro:** vira aviso no chip daquele autor, e os demais seguem.
- **Cálculos salvos no formato antigo** (até 15 no navegador e nos arquivos de projeto, com `autores_tombamento` e sem
  `autores`): a aba de comparação continua abrindo esses cálculos, lendo o formato antigo quando o novo não existir.
- Os `extrair` dos `validar.py` podem ser ajustados para ler o formato novo; o `esperado.json` não muda.
- A busca da dimensão ótima usa só os autores padrão.

## O que fica para quem constrói

- O mecanismo exato de espaço de nomes/registro dos autores no Pyodide e no Python local.
- Como o `embutir.py` e a tela passam a listar os autores (manter as duas listas ou uma lista única).
- A divisão fina entre "solicitação comum" e "conta do autor" na compressão da sapata (critério: se não depende de
  fórmula de autor, fica no maestro), desde que os números não mudem.
- A ordem de migração (sugestão: tubulão sem base → com base → sapata, um esforço por vez, validando a cada passo).
