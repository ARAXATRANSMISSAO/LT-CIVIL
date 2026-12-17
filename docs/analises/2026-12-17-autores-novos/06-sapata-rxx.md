# Validação: planilha "01b-CCCC-SAPATA - RXX.xlsm" × motor/sapata.py

Data: 17/12/2026. Nenhum arquivo do repositório foi alterado. Scripts, entradas e tabelas completas estão em
`C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/sapata-rxx/`.

## 0. O que a planilha nova contém

- As 5 abas TEMPLATE-S-I..V têm **fórmulas idênticas**. As únicas diferenças entre elas são K10 (A = 1,8 / 2,0 / 2,1 / 2,2 / 2,3 m)
  e o rótulo E11. **As 5 abas usam o mesmo solo** (B6 = "I": γ = 1700, φ = 34°, c = 0, σ = 4 kgf/cm²), as mesmas cargas
  (4 hipóteses de compressão e 4 de tração), a = 0,6, Lb = 0,2, Lf = 1,4, Gmín/Gmáx = 0,3/1,8, fck 25, CA-50, γf = 1,1/1,1, e
  La = ROUNDUP((A−a)/3;1) − Lb (0,2 / 0,3 / 0,3 / 0,4 / 0,4).
  Ou seja, elas não testam 5 solos: testam 5 tamanhos de sapata no solo I.
- Métodos selecionados: Biarez cat. 2, areia, D < Dc (B154), base kc/ks (C172), "super-dimensionamento" = Não (C174),
  tensão de borda pelo método "Rodrigo" (tabela k, H70), tombamento pelo "Arrancamento" (B84), N1 pelo ábaco.
- Saiu da planilha antiga: o solo-cimento (C6, K27 Psc, empuxo H40 que reduzia ex/ey) e os transpasses (H182/H219/H261).

## 1. Entradas equivalentes (exercícios)

`sapata-rxx/entrada_RXX_S-I.json` … `entrada_RXX_S-V.json`, no formato de `compressao_terzaghi/exemplo.json` (1 solo
por arquivo; solo_cimento = "Não"; barra_base 10 mm, barra_fuste 10 mm, barras_extra_base 0 (F217 vazio); stub N6..N13).
Os valores da planilha por hipótese estão em `rxx_planilha_valores.json`; a saída do motor (ábaco e envoltória) em
`rxx_motor_saida.json`. Scripts: `extrai.py` (lê a planilha e monta os JSON), `roda.py` (roda o motor por partes),
`compara.py` (tabelas), `reproduz.py` (prova das causas), `dif.py` (diferenças de fórmula: planilha antiga × nova).

## 2. Tabela aba × verificação  (planilha / motor (diferença))

Valor mínimo entre as hipóteses. N1 e N2 do motor com metodo_n1 = "abaco"; a envoltória dá a mesma N1 (20 Ø 10).

| Verificação | S-I | S-II | S-III | S-IV | S-V |
|---|---|---|---|---|---|
| σadm Terzaghi (kgf/cm²) | 6.190 / 6.285 (+1.54%) | 6.602 / 6.704 (+1.54%) | 6.671 / 6.774 (+1.54%) | 7.015 / 7.123 (+1.54%) | 7.084 / 7.193 (+1.54%) |
| Compressão Terzaghi (FScomp1) | 3.520 / 3.442 (-2.21%) | 4.604 / 4.675 (+1.54%) | 5.144 / 5.223 (+1.54%) | 5.793 / 5.883 (+1.54%) | 6.374 / 6.472 (+1.54%) |
| Compressão empírica (FScomp2) | 2.449 / 2.449 (0%) | 3.015 / 3.015 (0%) | 3.334 / 3.334 (0%) | 3.584 / 3.584 (0%) | 3.905 / 3.905 (0%) |
| Empírica de borda com k (E22 "FStomb, compressão")* | 2.358 / 2.358 (0%) | 3.015 / 3.015 (0%) | 3.334 / 3.334 (0%) | 3.584 / 3.584 (0%) | 3.905 / 3.905 (0%) |
| Arrancamento Biarez | 1.296 / 1.296 (0%) | 1.639 / 1.639 (0%) | 1.746 / 1.746 (0%) | 2.037 / 2.037 (0%) | 2.160 / 2.160 (0%) |
| Tombamento (E23 = B84) | **0.946** / 1.113 (+17.7%) | 1.295 / 1.523 (+17.7%) | 1.433 / 1.684 (+17.5%) | 1.755 / 2.072 (+18.1%) | 1.939 / 2.288 (+18.0%) |
| Tombamento USBR (B94) | 0.909 / 0.909 (0%) | 1.235 / 1.235 (0%) | 1.350 / 1.350 (0%) | 1.668 / 1.668 (0%) | 1.823 / 1.823 (0%) |
| Deslizamento | 9.133 / 9.133 (0%) | 10.053 / 10.053 (0%) | 10.448 / 10.448 (0%) | 11.138 / 11.138 (0%) | 11.597 / 11.597 (0%) |
| Tensão mínima (kgf/cm²) | -0.033 / -0.033 (0%) | 0.127 / 0.127 (0%) | 0.185 / 0.185 (0%) | 0.233 / 0.233 (0%) | 0.271 / 0.271 (0%) |
| Punção | 11.009 / 4.461 (-59.5%) | 15.425 / 8.581 (-44.4%) | 15.425 / 8.581 (-44.4%) | 19.938 / 12.695 (-36.3%) | 19.938 / 12.695 (-36.3%) |
| Base: As calc máx (cm²) | 9.94 / **erro** | 13.03 / 8.68 (-33.4%) | 13.68 / 8.79 (-35.8%) | 16.78 / 11.43 (-31.9%) | 17.54 / 11.95 (-31.9%) |
| Base: nº barras por direção (Ø 10) | 13 / **erro** | 17 / 13 | 18 / 14 | 22 / 17 | 23 / 18 |
| Base: espaçamento (cm) | 14 / — | 12 / 15.67 | 12 / 15.23 | 10 / 13.00 | 10 / 12.82 |
| N1 (As req; barras; esp.) | 14.4; 20 Ø 10; c/10 = igual | igual | igual | igual | igual |
| N2 Ø / espaçamento | 6.3 c/15 / 6.3 c/10 | idem | idem | idem | idem |
| N2: Vd máx, Vsw (c/15) | 2435.9, 8945.1 = igual | igual | igual | igual | igual |
| N2: As/m ÷ As,mín (c/15) (B337) | 0.608 / 0.608 | idem | idem | idem | idem |

\* O motor não devolve esse FS. Ele foi recomposto como 1,3·σemp/σborda(k) a partir de `sigma_borda`, que já está
na tabela de compressão do motor.
A tabela por hipótese (σméd, σborda, k, Mtomb, Meq, Qrt, τsd, Md/kc/ks/As da N3/N4, Md/ω/As da N1) está em
`sapata-rxx/tabela_hipoteses.md`. σméd, σborda linear, k de contato (2,08 em S-I hip. 2 a 4), σborda(k), Qrt, Meq,
σmín, Mdmín da N4 e a FS do deslizamento conferem em todas as hipóteses (diferença 0,00%).

## 3. Divergências, causas e origem

Todas as causas abaixo foram **confirmadas numericamente** em `reproduz.py`: aplicando ao motor só a causa indicada,
o resultado reproduz a planilha com 0,0000% de diferença em todas as hipóteses das 5 abas.

| # | Item | Planilha (célula) | Motor (arquivo/função) | Causa | Mudou da planilha antiga? | Quem está certo |
|---|---|---|---|---|---|---|
| 1 | σadm Terzaghi, +1,54% | B36: Nq = **2,7^(3,14·tanφ)**·tan²(45+φ/2) | `compressao_terzaghi/calculo.py` `sapata_sigma_adm_terzaghi`: exp(π·tanφ) | aproximação numérica de e e π | **Sim**: a antiga usava EXP(PI()·TAN) | motor (a planilha nova piorou) |
| 2 | FScomp1 em S-I, −2,2% | E19 = MIN(B43;B45) só na 1ª hipótese; F19..H19 = C45..E45 (só borda). B45 usa σborda **linear** (B35) | `verificar_geotecnia`: borda de Terzaghi com σborda pela **tabela k** (zona 3/4/5) | método: a planilha usa o k só no critério empírico (H68/H70); o motor usa o k no Terzaghi. Em S-II..V é tudo zona 1, então sobra só o item 1 | C44/C48 ganharam o ×1,3 nas colunas C–E (a antiga esquecia) e H69 passou de B44 (Terzaghi) para B48 (empírico) | decisão de critério; o FS empírico com k (E22) ficou idêntico |
| 3 | Tombamento, +17,7 a +18,1% | B82: Mtomb = (γf·T − PfM,sub)·A/3 + γf·**HRT**·(L+Gmáx), com HRT = √(HTT²+HLT²) (E15) | `tombamento_sapata/calculo.py` `sapata_tombamento`: h = **max(HT; HL)** (vem de `verificar_geotecnia`) | parâmetro: o motor usa o maior componente e não a resultante. O Mtomb do motor é igual ao Mat do USBR (B88, que usa MAX) | **Não**: a antiga já usava E15. A diferença passou na validação antiga (1,248 × 1,252) porque lá HL era pequeno (1126/389) | planilha. **Efeito prático: S-I tem FS 0,946 (NÃO ATENDE) na planilha e 1,113 (ATENDE) no motor** |
| 4 | Punção, −36 a −60% | B344: d = B184/100 = **(La+Lb)**·100 − cob − 1,5·ØN3; Msd = B275 (com excentricidade acidental, ver item 7); k = B345..E345 = 0,6 / 0,6 / 0,6 / **1,6** | `verificar_puncao`: d com **La** apenas; Msd = Md_adot; k = 0,6 | (a) parâmetro: a altura na face do pilar é La+Lb; (b) Msd diferente; (c) **erro da planilha nova**: E345 = 1,6 (deveria ser 0,6), e isso derruba a 4ª hipótese, que governa | (a) **Sim**: a antiga usava K6 (La); (c) **Sim**: na antiga E345 = 0,6 | (a) planilha nova (o motor fica conservador, com FS menor); (c) motor |
| 5 | Base S-I: o motor **falha** ("Seção fora dos limites da tabela kc/ks") | N3 com h = K8 = La+Lb: d = 33,5 cm | `dimensionar_base` N3: altura = **La** (0,2 m), d = 13,5 cm, kc ≈ 1,6, abaixo da tabela | parâmetro (h da N3) | **Sim**: a antiga usava K6 (La) em B182..B188 | planilha nova. Hoje o motor não calcula a S-I (nem pelo `rodar()`) |
| 6 | Base As −32 a −36%; nº de barras −4 a −5 | N3: q = (T·γe − **Pfm**)/A² (sem PS e sem max(0)); W, Mdmín, d e As,mín com K8; kc = **a**·d²/**máx(Md;Mdmín)**; As = ks·máx(Md;Mdmín)/d. N4: kc com **a** (antes A) e As com **máx(Md;Mdmín)** (antes só Md). d das duas com ØN3 (I180). G217 = ⌈máx(As N4; As,mín N4)/Ab⌉ + F217 (**só a N4**, a N3 não entra); K217 = ROUND(esp;0) | `dimensionar_base`: N3 q = máx(0;(V·γe − Pmin − Ps)/A²), h = La, kc com Md; N4 kc com A, As com Md; n sobre N3 e N4; esp sem arredondar | método e parâmetro; o Mdmín (momento mínimo, h = 0,5 m → 22 668 kgf·m) governa a N4 na planilha nova | **Sim**: B180, B182..B188, B222 e B224 mudaram (ver `dif.txt`) | a planilha nova é mais coerente (altura total na face, momento mínimo); o motor segue a antiga |
| 7 | N1 Md −4 a −8%; ω −1 a −6% | B259/B275: Md = HRd·ℓ + peso·tanβ·ℓ/2 **+ Nd·máx(a/30; 0,02)** quando C252 = "Médio" (λ = 36,95 > 35); ω do ábaco **×1,1** (F265); na compressão sempre usa o Mtot de 2ª ordem (G430: B300, porque G292 = "OK" sempre que λ ≤ 90) | `dimensionar_fuste`: sem excentricidade acidental; 2ª ordem só se λ > λ1 (38,9); ω sem fator | método | excentricidade: **não** (já existia; a antiga também era "Médio"). Fator 1,1 em F265: **sim** (antes 1) | sem efeito no resultado: o As,mín = 0,4%·a² = 14,4 cm² governa e dá 20 Ø 10 nos dois lados |
| 8 | N2 c/15 × c/10 | K320 = 15 é dado de entrada; B337 = As/m ÷ As,mín = **0,608 < 1**, sem aviso (não há célula OK/X) | `escolher_estribos` descarta c/15 (As,mín) e escolhe c/10 | a planilha aceita estribo abaixo do mínimo | não (já acontecia na antiga, com 0,73) | motor |
| 9 | Vd do cisalhamento | B319 = MAX(E15;E10)·γe por coluna (ok) | máximo sobre todas as hipóteses | — | — | igual (2435,9) |

Outros pontos observados:
- **La**: K6 passou de CEILING.MATH((A−a)/3; 0,05) − Lb para ROUNDUP((A−a)/3; 1) − Lb. No motor, La é dado de entrada,
  então isso só importa para quem gera a entrada.
- Nomes de hipótese repetidos na planilha ("9 i D 5" e "9 D 4" aparecem 2 vezes). O motor roda, mas
  `dimensionar_fuste` (busca com `next(... hipotese == ...)`) pega a primeira.
- O motor ainda trata solo-cimento (Psc, empuxo em ex/ey), e esse caso não tem mais referência na planilha nova.

## 4. O que a planilha nova tem e o programa não tem

- **Nenhum autor novo de compressão.** Não há Alonso, Meyerhof, Décourt-Quaresma ou Aoki-Velloso no arquivo (busca
  sem resultado). A compressão continua só com Terzaghi-Vesic e o critério empírico.
- **Critério empírico de borda com a tabela k** (E22/H70, "método Rodrigo"): o motor calcula σborda(k), mas só o usa no
  Terzaghi. Ele não devolve o FS empírico com k, que é o que a planilha usa.
- Método "Carlos" de σmáx por α (B70:B73, fórmula 12 − 3,9(6α−1)(1−2α)(2,3−2α)): não está ativo e não existe no motor.
- Biarez categoria 1 (B114/L124), categoria 2 argila (B141) e localizada D > Dc (L147, e o "pior caso" para D = Dc):
  o motor só tem cat. 2, areia, D < Dc, e lança erro nos demais casos.
- Sobrecarga q0 (B99) e presença de água (B9; γ submerso em B18, K24, K25): o motor não tem água nem sobrecarga.
- Base pelos métodos "Viga" (B191..B202 / B228..B239) e "Bielas e tirantes" (B205..B210 / B242..B247), e a opção de
  super-dimensionamento 2·Md (C174): o motor só tem kc/ks.
- Momento mínimo na base (Mdmín, NBR 6118 17.3.5.2.1) aplicado ao As das duas malhas.
- hmín alternativo K20 = 1,44·√((C+PfM+PS)·1,96/(0,85·fck)) (o motor só confere a rigidez (A−a)/3).
- Fuste: classificação curto/médio (C252) com excentricidade acidental; flambagem por Pcr (B309) e o bloco M1/e1
  (B310..B314); 2ª ordem sempre aplicada na compressão.
- Critério da tensão mínima (F160: σmín > −0,5 kgf/cm²): o motor calcula σmín, mas não a julga.
- Quantitativos e custo (J31:L38, Y:AL): fora do escopo.

## 5. Resumo

1. As 5 abas RXX são o mesmo solo I com A = 1,8 a 2,3 m. As fórmulas são idênticas entre as abas, então valem como 5 exercícios de geometria.
2. Conferem a 0,00%: compressão empírica, empírica com k, arrancamento Biarez, tombamento USBR, deslizamento, tensão mínima, k de contato, N1 (20 Ø 10) e Vd/Vsw da N2.
3. Terzaghi difere em +1,54%: a planilha nova trocou EXP(PI()·tanφ) por 2,7^(3,14·tanφ). Isso piorou a planilha; o motor está certo.
4. Em S-I, o Terzaghi difere em −2,2% porque o motor usa a borda pela tabela k e a planilha usa a borda linear.
5. Tombamento: o motor dá FS 18% maior porque usa max(HT; HL) e a planilha usa a resultante HRT. Essa diferença já existia (a planilha antiga também usava HRT) e ficou escondida pela tolerância.
6. Na S-I isso inverte o veredito: planilha 0,946 (NÃO ATENDE), motor 1,113 (ATENDE).
7. Punção: a planilha nova usa d de La+Lb (antes La), o que eleva o FS em 36 a 60%. Ela também tem um erro de digitação: k = 1,6 na 4ª hipótese (E345), que governa o mínimo.
8. Base, mudanças na planilha nova: h = La+Lb na N3; q da N3 sem o peso do solo; kc com a nas duas malhas; As com máx(Md; Mdmín); nº de barras só pela N4.
9. O efeito na base: a planilha pede 4 a 5 barras a mais por direção (As 32 a 36% maior).
10. O motor não consegue calcular a base da S-I: a N3 com h = La = 0,2 m sai da tabela kc/ks e o `rodar()` devolve erro para o solo.
11. N1: a planilha soma a excentricidade acidental Nd·0,02 (λ "médio") e multiplica ω por 1,1 (novo, F265). Não muda o resultado, porque o As,mín governa.
12. N2: a planilha fixa c/15 com As/m = 0,61·As,mín, sem aviso. O motor escolhe c/10, e o motor está certo.
13. Não há autor novo de compressão (nem Alonso, nem semi-empírico). O que falta no programa: o FS empírico com k como saída, Biarez cat. 1, argila e localizada, água e sobrecarga, base por viga e bielas, Mdmín, flambagem e o critério de σmín.
14. Todas as causas foram reproduzidas a 0,0000% em `reproduz.py`.
15. Decisões para a usuária: tombamento por resultante ou por máximo; d da punção e altura da N3 = La+Lb; adotar ou não o Mdmín na base; corrigir E345 e o Nq na planilha.
