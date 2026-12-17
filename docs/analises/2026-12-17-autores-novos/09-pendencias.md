# Pendências para decisão (17/12/2026)

Esta lista junta, por motor, o que só a engenheira pode decidir. A ordem vai do que destrava mais trabalho para o que
destrava menos. Cada item aponta o documento onde está a explicação completa, com os números.

Legenda: **[trava]** o motor não sai sem a resposta · **[muda número]** o motor já existe e a resposta muda um
resultado validado · **[detalhe]** pode seguir com a proposta e ajustar depois.

---

## 1. Alonso (compressão) — feito nos tubulões com as escolhas abaixo; ver 01-alonso.md §5

| # | Pergunta | Como ficou por ora |
|---|---|---|
| A1 | De onde vem o N: NSPT inferior, médio (inf+sup)/2 ou a sondagem metro a metro da torre (bulbo de 2·Db, como o livro)? | NSPT inferior, como a planilha RXXg |
| A2 | σadm = N/3 kgf/cm² (planilha) ou N/30 MPa (livro, cerca de 2% maior)? | N/3; o valor do livro aparece no detalhe |
| A3 | Carga: a do Terzaghi (γf·C + peso próprio − atrito) ou P puro, como o livro (sem peso e sem atrito)? | A do Terzaghi, como a planilha |
| A4 | NSPT > 20: limitar a 20, não aplicar ou só avisar? E N < 5? | Limita a 20 e avisa; N baixo calcula normalmente |
| A5 | Tubulão sem base: aplicar com o D do fuste (o livro só fala em base)? | Sim |
| A6 | **[trava]** Sapata: o motor da sapata ainda não tem a estrutura "um autor, um motor". Converto a sapata para essa estrutura (Terzaghi, Biarez, tombamento e deslizamento viram autores registrados, sem mudar números) e então o Alonso N/50 entra como autor próprio? Ou o Alonso só alimenta o σadm de referência do critério empírico que já existe? | Não feito |
| A7 | Sapata: borda ≤ 1,3·σadm sempre (livro) ou só nas hipóteses de vento (como o Terzaghi do programa)? | — |

## 2. Tubulão (planilha RXXg × motores atuais) — ver 08-tubulao-rxxg.md §3

| # | Pergunta | Tipo |
|---|---|---|
| T1 | Teto de 6 kgf/cm² no σadm de Terzaghi (a RXXg limita; o motor não) | [muda número] |
| T2 | Atrito do tubulão com base fora de 1,5·D (RXXg) ou de 1,5·Db (motor) | [muda número] |
| T3 | N1: γf dentro da raiz no momento de projeto e braço do caso coesivo (RXXg) × motor | [muda número] |
| T4 | Estribos N2: critério da RXXg e estribo mínimo; no solo T-II o motor não acha combinação | [muda número] |

## 3. Sapata (planilha RXX × motor) — ver 06-sapata-rxx.md §3

| # | Pergunta | Tipo |
|---|---|---|
| S1 | Tombamento com a resultante √(T² + L²) (planilha) ou com a maior componente (motor)? No solo I o veredito inverte (0,946 × 1,113) | [muda número] |
| S2 | Punção e base: d com La + Lb (planilha) e excentricidade acidental / Md mínimo? Diferença de 36–60% | [muda número] |
| S3 | Base com h = 0,2 sai da tabela kc no solo I (o motor dá erro): limitar, avisar ou outra tabela? | [muda número] |

## 4. Broms modificado (argila) — implementado igual à planilha; ver 02-broms-modificado.md §5

| # | Pergunta | Tipo |
|---|---|---|
| B1 | FS em comprimento (Lent/Lmín, planilha) ou em força (Hu/γf·H, como o Broms do livro)? | [muda número] |
| B2 | γf duplo na 1ª hipótese (célula B173): corrigir ou manter? | [muda número] |
| B3 | Atalho Lmín = 3D na 3ª/4ª hipótese: trocar pelo cálculo exato? O atalho chega a ser contra a segurança | [muda número] |
| B4 | Incluir a estaca longa (Mu do fuste) e ficar com o menor, como no Broms do livro? | [muda número] |
| B5 | Solo com c e φ: argila só se c > 0? Usar cu = c ou reduzir (0,75·c)? | [detalhe] |

## 5. Bloco ancorado em rocha — ver 03b-defeitos-planilha-bloco-ancorado.md (itens 🔎)

Já decidido: FS mínimo, FS em força, aço do chumbador do livro, correção dos três erros da planilha.

| # | Item da planilha | Proposta |
|---|---|---|
| R1 | σ no aço com a tração média e τ misturando H da compressão (item 7) | Nt do furo crítico, H da mesma hipótese |
| R2 | Ábaco do fuste não interpola (item 8) | Interpolar de verdade |
| R3 | Cisalhamento da base com d = 2,35 m num bloco de 0,8 m (item 9) | d = La − cob − φ |
| R4 | +11 barras fixas na face superior (item 10) | Tirar ou explicar |
| R5 | ω do ábaco × 1,15 (item 12) | Manter ou tirar |
| R6 | Peso de terra com γ da rocha (item 13) | γ do solo da tipificação |
| R7 | Classe VIc sem parâmetros (item 14) | Preencher pelo livro ou não oferecer |
| R8 | Cone do grupo com 0,25·Lb (item 15) | Explicar ou deduzir pela geometria de 30° |
| R9 | Reação por furo sem peso de terra e sem excentricidade (item 16) | Incluir, como o livro |
| R10 | σmín ≥ 0 e a coluna fixa de 7,8 kgf/cm² (item 17) | Manter σmáx, retirar a coluna |
| R11 | Deslizamento não verificado (item 18) | Incluir H ≤ μ·N |
| R12 | Fendilhamento do mastro sem tração dá #DIV/0! (item 21) | Tratar T = 0 |
| R13 | γf do aço: proposta no fim do 03b | Confirmar |

## 6. Estaiadas: estai em tubulão, tirante e mastro — ver 05-estai-tubuloes-tirante.md §6 e 07-mastro-viga-l-rxx.md

| # | Pergunta | Tipo |
|---|---|---|
| E1 | O ângulo do estai na tela é medido da vertical ou da horizontal? | [trava] |
| E2 | As cargas do estai chegam como V, T, L ou como tração no cabo (decompor pelo ângulo)? | [trava] |
| E3 | "Estai · Tirante" é: barra + bloco enterrado (Meyerhof-Adams), barra em rocha (chumbador + cone) ou tirante injetado? | [trava] |
| E4 | Arrancamento do estai em tubulão: só Biarez ou também o tronco de cone como 2º autor (α 20°/30°, FS 1,5/2,0)? | [detalhe] |
| E5 | Onde aplicar H: topo do concreto ou olhal do grampo (≈ 0,20 m acima)? | [detalhe] |
| E6 | FS do estai: γf 1,1 e FS ≥ 1 das planilhas, ou 2,5 (Meyerhof-Adams) / 1,5–2,0 (cone)? | [trava] |
| E7 | Mastro: qual Terzaghi (o da planilha, sem fatores de forma, ou o do programa)? Diferença de 27–53% | [trava] |
| E8 | Mastro: FS teórico exigido ou só informativo (hoje os casos só passam no empírico)? | [trava] |
| E9 | Mastro: deslizamento com ou sem coesão; solo-cimento (espessura, peso, τcs) | [detalhe] |
| E10 | Mastro: verificar pino/calota/chapa? Com qual referência? | [detalhe] |

## 7. Viga L (estai) — ver 04-viga-l.md §5 (19 dúvidas)

As que travam o motor:

| # | Pergunta |
|---|---|
| V1 | Qual arquivo é a referência: `VIGA L.xlsm` (12/2026) ou o RXX (01/2026)? E o que é "POWER RAT42"? |
| V2 | Categoria do solo pela digitada ou derivada de φ (o livro só aceita categoria 1 com φ ≤ 15°)? |
| V3 | Ruptura localizada: Mφ de placa circular (planilha) ou retangular (livro, cerca de 3,5× menor)? |
| V4 | Na categoria 2: escolher o regime por D × Dc ou calcular os dois e ficar com o menor (livro)? |
| V5 | Carga do arrancamento: V digitado ou Tr·cos β (com qual β)? |
| V6 | FS mínimos: 1,35 (arrancamento) e 1,2 (empuxo) da aba SOLO, já com o 1,1 na carga? |
| V7 | Espessura da placa: o W está por placa inteira e o M por cm (com W por cm o FS cai de 21,6 para 1,08) |

As outras 12 (D com solo-cimento, α π/16 × arctg 0,2, empuxo integrado, NA, As mín, rótulos CRup/CEsc…) podem seguir
com a proposta do 04-viga-l.md e ser revistas depois.
