# 10 — Tirante injetado em rocha (estai) — planilha `00-CCCC-TIRANTE EM ROCHA - RXX.xlsx`

Decisões de 23/12: o "Estai · Tirante" é **tirante injetado, só em rocha** (E3, E11); FS **das planilhas** (E6); cargas
chegam como **V, T, L** (E2); o ângulo do estai é digitado e medido da vertical, **só informativo** (E1, E12).

Fonte: aba `TEMPLATE` (caso BBEL, rocha VIa, T = 22 113 kgf) e aba `Parametros da Rocha`. Valores calculados entre
parênteses. O livro de 2004 (eq. 7.59–7.63 e p.183–187) trata o chumbador em rocha com as mesmas três primeiras
verificações; a planilha acrescenta o volume de rocha e o cisalhamento do maciço.

## 1. Entradas

| Célula | Grandeza | Valor |
|---|---|---|
| F3 | T, carga do estai (uma só) | 22 113 kgf |
| C15 | γf da carga | 1,1 → Nk = 24 324 kgf |
| F6 | Lr, comprimento ancorado na rocha | 3 m |
| F7 | G, trecho fora da rocha | 0,8 m |
| F8 | Ø do furo | 100 mm |
| F10 | a, inclinação do tirante | 37,26° (só nas projeções HR/HS da tabela de dimensões e no 1º termo do volume) |
| C3 → `Parametros da Rocha` | γrocha, τar, τbr, σr e α (ângulo do cone) por classe | VIa 2600 / 40 000 / 5000 / 15 / 45°; VIb 2200 / 20 000 / 3000 / 8 / 38°; VIc 1800 / 9000 / 1500 / 5 / 30° |
| G2:G6 | FS mínimos | 1,5 em todas |
| C6, C17, C18 | fck da nata 250 kgf/cm², γc 1,4, FS do chumbador 1,75 | |

## 2. Verificações (todas com Nk = 1,1·T)

1. **Aderência nata × rocha** (B24:D30): Nr = π·Øfuro·Lr·τar (37 699 kgf); lad = Nk/(π·Øfuro·τar) (1,94 m);
   **FS = Lr/lad = 1,55** ≥ 1,5.
2. **Aderência barra × nata** (B33:D44): fbpd = η1·η2·η3·fctd = 2,25·0,7·η3·0,21·fck^(2/3)/γc (20,2 kgf/cm²;
   η3 = 1 para Ø ≤ 32 mm); lb = Nk/(π·Øbarra·fbpd) (1,53 m); **FS = Lr/lb = 1,96**.
3. **Cone de rocha individual** (B47:D53): Nr = 2,1·τbr·Lr² (94 500 kgf); lan = √(Nk/(2,1·τbr)) (1,52 m);
   **FS = Lr/lan = 1,97** (em força: 3,88).
4. **Volume de rocha reagente** (B56:D61): Vr = Ø²·cos a·Lr²·(Ø + Ø·cos a)·tg α + π/3·Lr³·tg α (28,27 m³);
   Pr = Vr·γrocha; **FS = Pr/Nk = 3,02** (a célula D61 aceita > 1).
5. **Cisalhamento do maciço** (B64:D69): Sl = (3,14·Lr/cos α)·(Øfuro + Lr·tg α) (41,3 m²); Fr = Sl·τbr;
   **FS = Fr/Nk = 8,49** (D69 aceita > 1).
6. **Aço da barra** (H5:J12): carga de ruptura estimada CRest = CRproj digitada ou T·1,1·1,75 (33 000); ruptura da barra
   ≥ CRest e escoamento ≥ CEproj = T·1,1 (24 324). Catálogo T5:AD41 (INCO monobarra, autoinjetável, threadbolt, GEWI);
   a planilha escolhe a primeira barra do tipo e da linha ("LT"/"Padrão") que atende (J8 = INCO LT33AI).
7. Quantitativos e tempo de perfuração (L23:Q44): fora das verificações.

## 3. Pontos que pedem decisão (ver 09-pendencias.md §6, TI1–TI7)

- **Carga axial**: a planilha recebe uma só T; pela E2 chegam V, T e L. Proposta: tração no tirante = √(V² + T² + L²).
- **FS em comprimento** (planilha) **ou em força** (como o bloco, decisão de 17/12)? Aderências dão o mesmo número; o
  cone individual muda de 1,97 para 3,88.
- **Barra do cálculo**: I8 = U41 fixa a GEWI 25 (Ø 25) nas verificações 2 e no aço, enquanto a barra escolhida (J8) é a
  INCO LT33AI (Ø 40 / 38,1). Proposta: calcular com a barra escolhida.
- **Volume de rocha**: o cone usa tg α no lugar de tg² α (só coincide com 45°; na VIb, 38°: 22,1 contra 17,3 m³, contra a
  segurança) e o 1º termo tem dimensão de m⁵. Proposta: Vr = π/3·Lr³·tg² α (cone de vértice na ponta do tirante).
- **α do cone**: a planilha do tirante usa o ângulo da tabela de rochas (45/38/30°), a do bloco usa 30° fixo (ver R17).
- **FS mínimo**: 1,5 na aba de parâmetros, mas o volume e o cisalhamento do maciço só pedem > 1.
- **Um tirante por fundação de estai** (a planilha é por tirante).

## 4. Validação

O caso BBEL/VIa da aba TEMPLATE vira o exemplo de validação do motor (todas as células acima, com precisão total),
como foi feito com o bloco e a viga L.
