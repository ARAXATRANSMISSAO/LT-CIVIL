# Planilha BLOCO ANCORADO.xlsx — defeitos encontrados e correções propostas

17/12/2026 · caso de referência: aba `M5AH-VIb (0A)` (torre M5AH, rocha VIb, 8 furos, chumbadores φ25, Lb = 4,55 m).
Livro de referência: *Fundações de Torres de Linhas de Transmissão* (2004), item 7.3.7, pp. 178–187 do PDF.
Detalhe das fórmulas e valores: [03-bloco-ancorado.md](03-bloco-ancorado.md).

**Situação:** ✅ decidido pela engenheira em 17/12 · 🔎 para avaliar · ℹ️ não é erro, é escolha de parâmetro.

## Decisões de 17/12

- Os **FS mínimos** da aba PARÂMETROS passam a valer (atende / não atende).
- **Aço do chumbador pelo livro** (eq. 7.59/7.60).
- **Erros da planilha corrigidos conforme o livro**: referência do fuste, 1,1 duplo, La³.
- **FS de aderência e de cone sobre o comprimento ou sobre a força?** O livro foi consultado; a resposta está logo abaixo.

## FS sobre o comprimento ou sobre a força: o que o livro diz

- **O livro mede a segurança pela relação de forças.** O FS ao arrancamento é "a relação entre a carga Pu e a carga de
  tração atuante Pa", FSA = Pu/Pa (2004, p. 132). O Velloso define o fator global como resistência / solicitação
  (cap. 2, pp. 32–34).
- **Aderência aço × argamassa e argamassa × rocha** (eq. 7.62 e 7.63, pp. 184 e 186): o livro calcula o comprimento
  mínimo e corrige-o "na proporção das forças, força atuante / força máxima". O comprimento é **proporcional** à
  força (ll = N/(π·φfuro·τ)), então **Lb/ll é igual a Rresist/N**. Nesses dois casos os dois FS são o mesmo número, e o
  1,211 do caso real vale como FS de força.
- **Cone de rocha** (p. 186): o livro faz "o equilíbrio da barra […] verificando-se a tensão de cisalhamento na
  superfície de ruptura", uma verificação de **força** (τ × área do cone contra a carga). Aqui os dois FS **não** são
  iguais: a área cresce com L², então FS de força = (FS de comprimento)². No caso real, 2,478 em comprimento equivale a
  **6,14 em força**.
- **Proposta:** FS sempre em força, como o livro. Aderência: o valor não muda. Cone: FS = τbr·Acone/Nt, o que deixa o
  critério 1,25 menos exigente que o da planilha (1,25 em comprimento equivale a 1,56 em força). O comprimento mínimo
  continua aparecendo no detalhe.

## Defeitos

| # | Onde | Defeito | Efeito no caso real | Correção proposta | Situação |
|---|---|---|---|---|---|
| 1 | `PARÂMETROS!G2:G7` | FS mínimos (fchumb 1,00; σmax 1,00; ll 1,25; lc 1,25; Fru 1,25; σ1 1,25) **não são usados** por nenhuma fórmula ou formatação | aderência nata × rocha, hip. A5 11HR: **FS 1,211 < 1,25**, sem alerta | aplicar os mínimos como critério | ✅ |
| 2 | `S99` | ancoragem na nata compara o **texto** "η1 =" com 115 cm; no Excel texto ≥ número dá sempre VERDADEIRO, logo **sempre "OK"** | a verificação não existe na prática | comparar lb,nec com Lb (455 cm), com lb pela eq. 7.61/7.62 | ✅ (erro) |
| 3 | `E158`, `F158` | apontam `O344`/`P344` (vazias) em vez de `T344`/`Z344` → ω de **compressão** das hip. 3 e 4 sai **0** | sem efeito aqui (governa a tração, As = 64,09 cm²); corretos: As = 28,81 e 42,67 cm² | corrigir a referência | ✅ |
| 4 | `C205` (base, face superior) | Md = 3·Nt·0,105·**1,1**, mas Nt já tem o 1,1 das cargas → **1,1 aplicado duas vezes** | Md da face superior 10 % alto | tirar o segundo 1,1 | ✅ |
| 5 | fuste, λ "médio" | acréscimo Nd·**1,1**·máx(a/30; 0,02), com Nd já ×1,1 → **1,1 duplo** | 2ª ordem 10 % alta | tirar o segundo 1,1 | ✅ |
| 6 | `C206` | Md,mín = 0,8·(A·**La³**/6)·…; o W0 da NBR 6118 é b·h²/6 → **La²** | Md,mín 55 709 → **69 636 kgf·m** (a correção **aumenta** o mínimo) | La² | ✅ |
| 7 | `C140` (σ1 no aço) | σ usa a tração **média** T·1,1/n, e não o Nt do furo mais carregado; τ usa máx(HTR, HCR), misturando a horizontal da compressão com a tração | FS 2,726 provavelmente otimista | σ com Nt do furo crítico e τ com o H da **mesma** hipótese dividido por n (livro p. 181: H igual entre chumbadores) | 🔎 |
| 8 | interpolação do ábaco (fuste) | ROUNDUP(x;2) em ponto flutuante volta como ROUNDDOWN + 0,01 → o HLOOKUP **não interpola em μ** (hip. 2 e 4); a tabela de tração tem passo 0,02 e a interpolação divide por 0,01 | ω_trac hip. 2: 0,2070 → 0,2078; ω_comp hip. 2: 0,0484 → 0,0541 | interpolar corretamente | 🔎 (proposta: corrigir) |
| 9 | base, cisalhamento | VRd2, Vc e Vsw com **bw = A e d = A − cob = 2,35 m**, num bloco de **0,8 m** de altura; Vd só da compressão | FS 436 / 241 / 178 / 141, irrealmente altos | d = La − cob − φ; Vd da hipótese crítica, tração ou compressão | 🔎 (proposta: corrigir) |
| 10 | `J206` | **+11 barras fixas** somadas na face superior | 26 barras, das quais 11 sem cálculo | tirar ou explicar a origem | 🔎 |
| 11 | base, modelo | flexão de "3 furos × 0,105 m" com z = 0,8d; o livro usa **bloco rígido sobre estacas**: Tx = ΣNᵢxᵢ/d, As = γf·T/fyd (eq. 7.55–7.58, p. 182) | mesma ordem de grandeza | seguir o livro e mostrar o valor da planilha no detalhe | 🔎 |
| 12 | `G158` | ω do ábaco **× 1,15**, sem justificativa | As do fuste 15 % maior | manter (a favor da segurança) ou tirar | 🔎 |
| 13 | `C4` / `C103` | peso de terra sobre o bloco (PS) usa o **γ da rocha** (2000) como γ do solo | PS = 23 552 kgf; entra na compressão | γ do solo que cobre o bloco (da tipificação) | 🔎 |
| 14 | `PARÂMETROS`, VIc | classe VIc só tem φ; γr, σr, τar e τbr vazios → **#DIV/0!** | — | preencher (livro: τRA 0,15 MPa na rocha alterada; cone 0,10 MPa) ou não oferecer VIc | 🔎 |
| 15 | `C130` (cone do grupo) | SL = 4·1,15·Lb·(L1 + **0,25·Lb**) + 2,1·Lb²; a geometria de 30° dá **0,577·Lb**; o livro não traz fórmula de grupo (só a Fig. 7.36) | Fru 41 713 kgf; FS 1,963 | explicar a origem do 0,25 ou deduzir pela geometria de 30° | 🔎 |
| 16 | reação por furo | P sem o peso de terra; M sem a excentricidade do fuste inclinado (livro eq. 7.36/7.37) | Nt um pouco diferente | incluir, como o livro | 🔎 |
| 17 | compressão | σmax ≤ σr sem exigir **σmin ≥ 0** (o livro exige nos blocos comuns); coluna paralela com σ = 7,8 kgf/cm² (6·1,3) fixa e sem origem | FS 1,198 | manter σmax (os chumbadores absorvem a tração) e retirar a coluna 7,8 | 🔎 |
| 18 | — | **deslizamento** não verificado; o livro manda (atrito rocha × concreto na compressão, chumbadores na tração, pp. 180–181), sem fórmula | — | incluir: H ≤ μ·N na compressão; H/n por chumbador na tração | 🔎 |
| 19 | `C10` | fyd,chumb = fyk/**1,75·0,9** = 2 571 kgf/cm² | FS aço 1,188 | **livro**: Nu = As·fyd, fyd = fyk/1,15 = 4 348 kgf/cm² → FS ≈ 2,009 | ✅ |
| 20 | ancoragem | redução do lb por As,calc/As,ef com o fyd da planilha (0,842) | lb,nec = 115 cm | **livro**: redução por Nat/Nk (eq. 7.62) → ≈ 66 cm | ✅ (decorre do 19) |
| 21 | fendilhamento (mastro) | com T = 0 a ancoragem do topo dá **#DIV/0!** (`L248`) | — | tratar o caso sem tração (mastro de estaiada) | 🔎 |
| 22 | `PARÂMETROS` | τbr = 0,049 / 0,029 MPa, de 2 a 8 vezes menores que os do livro (0,10–0,25 MPa) | FS do cone mais baixos | manter os da planilha (mais conservadores) | ℹ️ |
| 23 | `PARÂMETROS` | RQD e φ da rocha não são usados; cone fixo em 30° | — | 30° coincide com o livro; manter | ℹ️ |

## O que falta definir para a implementação

- **γf do aço (eq. 7.60).** O livro não dá o valor de γf em Nk = Nu/γf. **Proposta:** a carga já entra com γf = 1,1 (como em
  todo o programa) e FS = As·fyd / Nt ≥ 1,00 (mínimo da aba PARÂMETROS), sem aplicar outro γf na resistência.
- **Itens 🔎:** para a engenheira avaliar; até a decisão, o motor segue a proposta da tabela e marca a diferença com a
  planilha no detalhe.
