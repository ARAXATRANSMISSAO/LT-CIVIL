# Pendências para decisão (17/12/2026)

Esta lista junta, por motor, o que só a engenheira pode decidir. A ordem vai do que destrava mais trabalho para o que
destrava menos. Cada item aponta o documento onde está a explicação completa, com os números.

Legenda: **[trava]** o motor não sai sem a resposta · **[muda número]** o motor já existe e a resposta muda um
resultado validado · **[detalhe]** pode seguir com a proposta e ajustar depois.

---

## 1. Alonso (compressão) — feito nos tubulões com as escolhas abaixo; ver 01-alonso.md §5

| # | Pergunta | Como ficou por ora |
|---|---|---|
| A1 | ✅ **18/12: o NSPT inferior que o engenheiro digita na tabela de solos da tipificação** | feito (já era assim) |
| A2 | ✅ **18/12: σadm = NSPT inferior / 5** (fórmula da planilha de tipificação). A coluna σadm editável na tabela de solos da tipificação chegou a entrar (6ad9ec4) e foi **retirada a pedido da usuária** no mesmo dia | feito |
| A3 | Carga com peso próprio e atrito (Terzaghi) ou só P (livro)? **A explicar de novo (18/12)** | A do Terzaghi |
| A4 | ✅ **18/12: não limitar o NSPT** | feito |
| A5 | ✅ **18/12: sim**, tubulão sem base com o D do fuste | feito |
| A6 | ✅ **18/12: converter a sapata para um motor por autor** (sem mudar números) e o Alonso N/50 como autor próprio | feito |
| A7 | ✅ **18/12: borda ≤ 1,3·σadm sempre** (livro), no Alonso da sapata | feito |

## 2. Tubulão (planilha RXXg × motores atuais) — ver 08-tubulao-rxxg.md §3

| # | Pergunta | Tipo |
|---|---|---|
| T1 | ✅ **18/12: não limitar a 6 kgf/cm²** | o motor já não limitava |
| T2 | ✅ **18/12: 1,5·Db** | o motor já usava |
| T3 | N1: γf dentro da raiz no momento de projeto e braço do caso coesivo (RXXg) × motor | [muda número] |
| T4 | Estribos N2: critério da RXXg e estribo mínimo; no solo T-II o motor não acha combinação | [muda número] |

## 3. Sapata (planilha RXX × motor) — ver 06-sapata-rxx.md §3

| # | Pergunta | Tipo |
|---|---|---|
| S1 | ✅ **Decidido em 17/12: resultante √(T² + L²)**, como a planilha. Implementado; USBR segue com a maior componente | feito |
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
| R1 | σ no aço com a tração média e τ misturando H da compressão (item 7) | ✅ 18/12: "a horizontal da tração é diferente da horizontal de compressão" → τ com a horizontal da **própria hipótese de tração** (HTR), sem misturar com HCR; σ com a tração do **chumbador mais carregado** (reação por furo, R9) |
| R2 | Ábaco do fuste não interpola (item 8) | ✅ 18/12: **interpolar de verdade** |
| R3 | Cisalhamento da base com d = 2,35 m num bloco de 0,8 m (item 9) | ✅ 18/12: **d = La − cob − φ** |
| R4 | +11 barras fixas na face superior (item 10) | ✅ 18/12: **tirar** |
| R5 | ω do ábaco × 1,15 (item 12) | ✅ 18/12: **tirar** o × 1,15 (era uma calibração com o PCalc; agora a armadura do fuste segue a envoltória resistente) |
| R6 | Peso de terra com γ da rocha (item 13) | ✅ 18/12: **γ da rocha** (o bloco está ancorado na rocha), da tabela "Rochas da tipificação" (γt), separada dos solos |
| R7 | Classe VIc sem parâmetros (item 14) | ✅ 18/12: **parâmetros da tabela "Rochas da tipificação"** (γt, σr, τar, τbr, Φ), digitados pelo engenheiro; não há classes fixas (VIc deixa de ser problema) |
| R8 | Cone do grupo com 0,25·Lb (item 15) | ✅ 18/12: **deduzir pela geometria de 30°**. A planilha já é um cone de 30° com cantos arredondados: 1,15·Lb = Lb/cos 30° (geratriz) e 2,1·Lb² = π·(Lb·tg 30°)·(Lb/cos 30°) (os 4 quartos de cone dos cantos). Pela geometria, as 4 faces planas têm largura L1 (o lado do grupo), sem o + 0,25·Lb: SL = 4·(Lb/cos 30°)·L1 + π·tg 30°/cos 30°·Lb². No caso M5AH: SL 111,2 → 87,5 m² (−21 %); FS do cone 1,963 → 1,544 (hip. A5 11HR) |
| R9 | Reação por furo sem peso de terra e sem excentricidade (item 16) | ✅ 18/12: **incluir, como no livro** |
| R10 | σmín ≥ 0 e a coluna fixa de 7,8 kgf/cm² (item 17) | ✅ 18/12: **desconsiderar** a coluna 7,8 (era uma validação em paralelo); vale σmáx ≤ σr da tabela de rochas |
| R11 | Deslizamento não verificado (item 18) | ✅ 18/12: **incluir** |
| R12 | Fendilhamento do mastro sem tração dá #DIV/0! (item 21) | ✅ 18/12: **não considerar o fendilhamento do mastro por enquanto** |
| R13 | γf do aço: proposta no fim do 03b | ✅ 18/12: **1,75 no aço do chumbador, conforme normativa** (como a planilha, C17 "FSchumb"), no lugar do fyk/1,15 do livro decidido em 17/12. Confirmado 18/12: **como a planilha**, fyd = fyk/1,75 × 0,9 (C10) e a carga com o 1,1 (C14); FS 1,19 no caso M5AH |

**Motor do bloco feito em 18–23/12** (`motor/bloco_ancorado.py` e 3 autores; commit 13fd575) e **na tela desde 23/12**
(2108c6c). A revisão independente levantou estas questões de método (hoje o motor segue o livro/planilha como abaixo):

| # | Pergunta | Tipo |
|---|---|---|
| R14 | Alívio da excentricidade (R9): M = H·γf·Hmáx − N·e1 ± PF·e2. Pode ficar abaixo de H·Hmáx, sendo que o H pode vir de vento? O N do alívio leva o γf 1,1? | [muda número] |
| R15 | Braço e1 = h_fuste·tgα (hoje) ou (h_fuste + La)·tgα, até a base? | [muda número] |
| R16 | Cisalhamento da base: hoje com a força horizontal (FS 9,5 no M5AH). Pela flexão da aba seria a força vertical, cerca de σ·A·(A − a)/2 ≈ 128 t, e o FS cai para cerca de 1,29. Trocar? | [muda número] |
| R17 | Φ da tabela de rochas é a abertura do cone (30°, como a planilha) ou o ângulo de atrito (38°/45° da aba PARÂMETROS)? Com 38° o cone do grupo vai de 1,66 para 2,15 | [muda número] |
| R18 | "Super Dimensionamento" da planilha (M202, ×2): trazer para o motor? | [detalhe] |
| R19 | μ (atrito rocha × concreto): hoje é digitado por rocha na tela do bloco. Vai para a tabela "Rochas da tipificação" ou fica no bloco? Algum valor de referência? | [detalhe] |
| R20 | Mais de um chumbador por furo (feixe): a planilha calcula φequi,adot = φ√n (`C96` = 35,4 mm com 2 Ø25), mas **não o usa**: a ancoragem no bloco e na nata (`N95`, `R95`) é feita com o φ de uma barra (25 mm), e o motor faz igual. A NBR 6118 ancora o feixe com φn = φ√n, o que aumenta lb em √n (2 Ø25: lb nec no bloco 55 → ≈ 80 cm, contra 75 cm disponíveis; η3 cai para 0,96 com φn > 32 mm). Ancorar com φ da barra (planilha) ou com φn (norma)? | [muda número] |

Ainda não feito: armadura longitudinal do fuste (N1) pela envoltória resistente (R2/R5).

## 6. Estaiadas: estai em tubulão, tirante e mastro — ver 05-estai-tubuloes-tirante.md §6 e 07-mastro-viga-l-rxx.md

| # | Pergunta | Tipo |
|---|---|---|
| E1 | O ângulo do estai na tela é medido da vertical ou da horizontal? | ✅ 23/12: **digitado pelo engenheiro, medido da vertical** |
| E2 | As cargas do estai chegam como V, T, L ou como tração no cabo (decompor pelo ângulo)? | ✅ 23/12: **chegam como V, T e L** (não decompor) |
| E3 | "Estai · Tirante" é: barra + bloco enterrado (Meyerhof-Adams), barra em rocha (chumbador + cone) ou tirante injetado? | ✅ 23/12: **tirante injetado**. Referência encontrada: `00-CCCC-TIRANTE EM ROCHA - RXX.xlsx` (barra autoinjetável INCO/GEWI, furo 100 mm, ancorada em rocha, para estais), que o estudo de 17/12 não tinha visto |
| E4 | Arrancamento do estai em tubulão: só Biarez ou também o tronco de cone como 2º autor (α 20°/30°, FS 1,5/2,0)? | [detalhe] |
| E5 | Onde aplicar H: topo do concreto ou olhal do grampo (≈ 0,20 m acima)? | [detalhe] |
| E6 | FS do estai: γf 1,1 e FS ≥ 1 das planilhas, ou 2,5 (Meyerhof-Adams) / 1,5–2,0 (cone)? | ✅ 23/12: **os das planilhas** |
| E7 | Mastro: qual Terzaghi (o da planilha, sem fatores de forma, ou o do programa)? Diferença de 27–53% | [trava] |
| E8 | Mastro: FS teórico exigido ou só informativo (hoje os casos só passam no empírico)? | [trava] |
| E9 | Mastro: deslizamento com ou sem coesão; solo-cimento (espessura, peso, τcs) | [detalhe] |
| E10 | Mastro: verificar pino/calota/chapa? Com qual referência? | [detalhe] |
| E11 | Tirante injetado: só em rocha, como a planilha `TIRANTE EM ROCHA` (aderência nata × rocha e cone de rocha), ou também em solo (bulbo, NBR 5629, sem planilha nem fonte)? | ✅ 23/12: **só em rocha** |
| E12 | Estai com cargas V, T, L (E2): para que entra o ângulo digitado (E1)? Só na inclinação do tirante/tubulão (eixo da barra e comprimento na rocha) ou também em alguma verificação? | ✅ 23/12: **informativo** (não entra nas verificações) |
| E13 | A busca da dimensão ótima ("Calcular dimensão ótima") exige compressão ATENDE e, no estai (compressão NA), reprova todas as geometrias. Ajustar quando o critério de dimensão ótima sair da espera? | ✅ 23/12: **desconsiderar a compressão nesse caso** (commit 7e694ba) |

**Estai em tubulão — feito em 23/12** (commits 9508a52 e 81bd8e4, método novo, validar). Usa os mesmos motores do tubulão sem base e com base:
- na torre estaiada, os cartões "Estai · Tubulão sem base / com base" aparecem;
- só as hipóteses de tração entram, com V, T e L como chegam (E2), e `cargas_compressao` vai vazia;
- Terzaghi e Alonso dão NA ("sem hipótese de compressão"), e a situação do solo não reprova por isso;
- os códigos TE e TBE da tipificação apontam para tsb e tcb;
- E4 e E5 seguem a proposta, sem confirmação: só Biarez no arrancamento, e H no topo do concreto, como na autoportante;
- os números da autoportante não mudaram (golden e suíte inteira passando).

**Tirante injetado em rocha** — planilha `00-CCCC-TIRANTE EM ROCHA - RXX.xlsx`; análise em 10-tirante-rocha.md

| # | Pergunta | Tipo |
|---|---|---|
| TI1 | A planilha recebe uma só carga T; chegam V, T e L (E2). Tração no tirante = √(V² + T² + L²)? | [trava] |
| TI2 | FS em comprimento (planilha: Lr/lad, Lr/lb, Lr/lan) ou em força (como o bloco, 17/12)? Só o cone individual muda: 1,97 → 3,88 | [trava] |
| TI3 | A planilha calcula com a GEWI 25 fixa (I8 = U41) e escolhe outra barra (J8 = INCO LT33AI). Calcular com a barra escolhida do catálogo? | [muda número] |
| TI4 | Volume de rocha: cone com tg α no lugar de tg² α (só igual a 45°; VIb: 22,1 × 17,3 m³, contra a segurança) e 1º termo em m⁵. Corrigir para π/3·Lr³·tg² α? | [muda número] |
| TI5 | α do cone pela tabela de rochas (45/38/30°, como a planilha do tirante) — vale também para o bloco (R17)? | [muda número] |
| TI6 | FS mínimo 1,5 em todas (aba de parâmetros) ou > 1 no volume e no cisalhamento do maciço (D61, D69)? | [detalhe] |
| TI7 | Sempre um tirante por fundação de estai? | [detalhe] |

## 7. Viga L (estai) — ver 04-viga-l.md §5 (19 dúvidas)

As que travam o motor:

| # | Pergunta |
|---|---|
| V1 | Qual arquivo é a referência: `VIGA L.xlsm` (12/2026) ou o RXX (01/2026)? E o que é "POWER RAT42"? ✅ 18/12: **VIGA L.xlsm** |
| V2 | Categoria do solo pela digitada ou derivada de φ (o livro só aceita categoria 1 com φ ≤ 15°)? ✅ 18/12: **digitada** |
| V3 | Ruptura localizada: Mφ de placa circular (planilha) ou retangular (livro, cerca de 3,5× menor)? ✅ 18/12: **circular** (como a planilha) |
| V4 | Na categoria 2: escolher o regime por D × Dc ou calcular os dois e ficar com o menor (livro)? ✅ 18/12: **calcular os dois e ficar com o menor** |
| V5 | Carga do arrancamento: V digitado ou Tr·cos β (com qual β)? ✅ 18/12: **V digitado** (confirmado pela usuária em 18/12) |
| V6 | FS mínimos: 1,35 (arrancamento) e 1,2 (empuxo) da aba SOLO, já com o 1,1 na carga? ✅ 18/12: **sim** |
| V7 | Espessura da placa: o W está por placa inteira e o M por cm (com W por cm o FS cai de 21,6 para 1,08) ✅ 18/12: **W por cm** |

**Motor da viga L feito em 18/12** (`motor/viga_l.py` e `motor/autores/viga_l/`; na tela desde 23/12, só em estrutura
estaiada, com a carga do estai digitada). Confere com as
células da planilha nos 15 casos (erro 4e-16); difere só onde as decisões V4 e V7 pedem. A revisão independente
levantou estas questões de método (hoje o motor segue a planilha):

| # | Pergunta | Tipo |
|---|---|---|
| V8 | Submerso: só o concreto perde 1000 kgf/m³. O solo, o solo-cimento, o Rankine e o alívio da flexão seguem com γ natural. Usar γ submerso em todos? | [muda número] |
| V9 | Rankine: média de σp em D = H − c e em H. A face vertical vai de H − A até H (média em H − A/2). No solo I da 0Aa o Fp sai ≈ 8 % maior, contra a segurança. Corrigir para a face real? | [muda número] |
| V10 | D com solo-cimento: H − c sem e H − A/2 com, o que dá um salto (sc 0 → 2,35 m; sc 0,01 → 2,245 m). Qual referência? | [muda número] |
| V11 | Flexão das abas: aplicar As ≥ As,mín (b·h na aba horizontal, a·h na vertical), como a célula A157? Hoje sai a As calculada e o domínio 4 (x > 0,628·d) é marcado como NÃO ATENDE, sem armadura dupla | [detalhe] |
| V12 | Papel de a e b na flexão (a longitudinal da aba horizontal divide por l·a; a transversal por l·b) e a bitola N1 no d da transversal da aba vertical: hoje não muda número porque a = b | [detalhe] |

As outras 12 (D com solo-cimento, α π/16 × arctg 0,2, empuxo integrado, NA, As mín, rótulos CRup/CEsc…) podem seguir
com a proposta do 04-viga-l.md e ser revistas depois.

## 8. Tela do bloco e da viga L (23/12)

| # | Pergunta | Tipo |
|---|---|---|
| L1 | Código da tipificação da LT para bloco e viga L: qual sigla a planilha usa (ex.: M5AH-BA-VIb, M2EL-VL-I)? Sem isso o perfil da linha mostra "tipo não calculado" | [detalhe] |
| L2 | Relatório Word/PDF e DXF do bloco e da viga L: mesmo modelo da memória dos tubulões? (hoje só Excel) | [detalhe] |
| L3 | Comparar e radar: incluir bloco e viga L (com quais grandezas)? | [detalhe] |
| L4 | Bloco como fundação de mastro (estaiada): mesmas verificações, só com compressão? | [detalhe] |
| L5 | Fuste do bloco inclinado como o stub vem marcado "Sim" (excentricidade do livro, R9). Manter esse padrão? | [detalhe] |
