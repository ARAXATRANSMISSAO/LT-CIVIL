# 05 — Fundações do ESTAI (tubulão sem base / com base para estai, tirante) e notas sobre o MASTRO

Análise apenas; nada foi editado no repositório. Viga L e bloco ancorado ficam com outros colegas.
Script de conferência: `C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/analise/val05.py`.

Siglas das fontes (página = página do PDF = página do txt; entre parênteses, a página impressa quando difere):
- **FTLT-2004**: "Fundações de Torres de Linhas de Transmissão (2004)".
- **FLT-DE**: "Fundações para Linhas de Transmissão – Dimensionamento e Execução".
- **TRAÇÃO-2005**: "Capacidade de Carga de Fundações à Esforços de Tração (2005) – ARRANCAMENTO" (dissertação).
- **VL**: Velloso e Lopes, "Fundações". **ALONSO**: Exercícios de Fundações.

---

## 0. O que o programa e as planilhas fazem hoje

### 0.1 Cargas
- `motor/tubulao_sem_base.py` e `motor/tubulao_com_base.py`, classe `Carga`: `vertical_kgf`, `transversal_kgf`,
  `longitudinal_kgf`; `horizontal_kgf = ROUNDUP(hypot(T, L), 1)`. Não há campo de carga axial inclinada nem de ângulo.
- O pacote (`montar_pacote`) leva `cargas_compressao` e `cargas_tracao` separadas; os autores leem:
  - `tubulao_sem_base/arrancamento_biarez/calculo.py` (`calc_tsb_arrancamento_biarez`): `Td = γf · max(vertical_kgf de cargas_tracao)`;
    `Qrt = π·D·L·(c·Mc + γ·L·Mφγ + q0·Mq) + Pp,mín`. Só a componente vertical entra; H é ignorado.
  - `tubulao_com_base/arrancamento_biarez/calculo.py` (`calc_tcb_arrancamento_biarez`): `Qr = Qbase + Qfuste + Pp`, mesma `Td`.
  - `tubulao_sem_base|com_base/tombamento_broms_planilha/calculo.py`: `Md = γf · Hmáx · (L + Gmáx)`, `Mr = ½·D·γ·L³·Kp`,
    `Hmáx` = maior `horizontal_kgf` de compressão **e** tração. A carga axial (V) não entra.
  - `tombamento_cap15/broms_livro` (`broms_livro`): `H = γf·√(T²+L²)`, `e = afloramento_max_m` (topo livre, H no topo do concreto);
    estaca longa usa `Mu` da N1. `tombamento_cap15/winkler`: H no topo do concreto, axial ignorada.
  - `compressao_terzaghi` (os dois tubulões) e `arrancamento_biarez` fazem `max(...)` sobre a lista: **lista vazia dá erro**
    (`ValueError`). Para o estai não há compressão; para o mastro normalmente não há tração (ver §6).
- Tela (`fonte_v1/tela.html`, l. 563–566 e 3971–4004): `T.angulo_estai_graus` é só guardado ("Ângulo do estai °", sem dizer
  se é medido da vertical ou da horizontal); o cálculo de estaiada fica desabilitado; pendentes: "Mastro · Tubulão com base /
  Sapata para mastro / Bloco ancorado", "Estai · Tubulão sem base / Tubulão com base / Viga L / Tirante".
- Fluxograma (`docs/superpowers/specs/2026-12-07-fundacoes-2-0-fluxograma-design.md`, l. 228–248): "tubulão sem base para estai e
  tubulão com base para estai (arrancamento e tombamento com os mesmos autores)"; "P8: tirante sem verificações".

### 0.2 Planilhas ARAXA (tubulao.xlsm, tubulao_base.xlsm)
- Confirmado: não há planilha de tubulão para estai nem de tirante. As duas planilhas têm o mesmo cálculo para autoportante,
  mastro e estai; `tipo_de_torre` (Inputs!B5) só muda o código (T/TM/TE, TB/TBM/TBE) e o texto do memorial (Inputs!AD19/AE19/AD22/AE22).
- Bloco "MONOMASTRO" e "ESTAI" (Inputs!L3:M25), **sem uso no cálculo** (só copiados para a lista de variáveis do memorial, Inputs!S140:S155):
  `Hcalota, Dcalota_ext, Dcalota_int, Lpino, Lpino_exposto, e_chapa, Dist_MC_MA` (mastro) e
  `Altura, Longitudinal, Afastamento_l, Transversal, Afastamento_t, C_tgrampo, TC_tgrampo, Largura, T_largura, Ancoragem_grampo, Nc_grampo` (estai).
- Ângulo do estai na planilha (Inputs!M23, nome `alfa`, memorial `ang_estai` = TRUNC(alfa;2)):
  `α = DEGREES(ATAN( √((Transversal−Afast_t)² + (Longitudinal−Afast_l)²) / Altura ))` → **ângulo com a vertical**.
  Direção em planta: `Sec_trans = ATAN((Long−Afast_l)/(Transv−Afast_t))`, `Sec_long = ATAN((Transv−Afast_t)/(Long−Afast_l))` (Inputs!M24:M25).
- Também não há verificação do grampo U (os campos `C_tgrampo`, `Ancoragem_grampo`, `Nc_grampo` existem mas não são calculados).

---

## 1. (a) Tubulão sem base e com base para estai

### 1.1 O que as fontes dizem sobre o estai e a carga inclinada
| Fonte | Página | Conteúdo |
|---|---|---|
| FLT-DE | 368 | "Os cabos de estais transmitem aos tirantes das fundações apenas cargas de tração que atuam na direção dos estais. Desta forma, estas fundações são dimensionadas para esforços de tração inclinados com verificação da possibilidade de ruptura nas direções vertical e horizontal. No caso da direção vertical, o dimensionamento à tração foi efetuado com base no denominado **método do cone**. A componente horizontal da carga foi verificada através de **teorias de empuxo de terra, desprezando-se a coesão do solo e com estabelecimento de uma tensão limite**." Sem fórmulas nem números. |
| FLT-DE | 367, 369 | Fundações de estai ensaiadas (LT 500 kV Norte–Nordeste): bloco cilíndrico Ø80 cm, assentado a 3,20/3,50/4,00 m (solos I/II/III), barra inclinada (Fig. XI.2); critérios de aceitação em ensaio: deslocamento máximo < 50 mm e residual < 25 mm. Parâmetros de projeto dos solos: Tab. XI.1 (argilo-arenosos) e XI.2 (arenosos). |
| FLT-DE | 60 | Fig. 3.8 "Tubulão com grampo U para estais": tubulão **vertical** Ø70, grampo U saindo ~20 cm acima do concreto, estai com ângulo α **desenhado a partir da horizontal**. |
| FLT-DE | 67 | Grenoble: "não leva em consideração o efeito de carregamentos horizontais. O modelo pressupõe apenas a atuação axial de uma carga vertical." |
| FLT-DE | 65–66 | Arrancamento por tronco de cone invertido; tombamento: C.S.T. = ΣMe/ΣMt ≥ 1,5. |
| FLT-DE | 139–149, 316–318 | Ensaio de arrancamento de fundação de estai com tripé, carga aplicada **no eixo da barra (direção do estai)**. Só procedimento. |
| FTLT-2004 | 196 (174) | "Outra opção para ancoragem dos estais no solo são os tubulões, que podem ser dimensionados como já visto" (isto é, §7.3.1: tração pelo tronco de cone, horizontal pelo método do Journal of Power Division). |
| FTLT-2004 | 37 (15) | "Geralmente os estais fazem um ângulo de 30° com a direção vertical." |
| FTLT-2004 | 198 (176) | Única fórmula explícita para carga do estai: **P = Q / cos G3** (eq. 7.64), Q = capacidade vertical, G3 = ângulo do estai com a vertical (para a ancoragem com bloco, ver §2.1). |
| TRAÇÃO-2005 | 17 (4) | Na autoportante, a carga do pé tem a direção do montante (7° a 10° da vertical) e "a análise … à tração é efetuada segundo os modelos de cargas verticais atuantes (DANZIGER, 1985)". |
| TRAÇÃO-2005 | 27 (14), 49 (36) | Grenoble: as teses de TRÂN-VÕ-NHIÊM (1971) e BATMANABANE (1973) "tratam do caso de fundações – sobretudo placas – inclinadas com esforços inclinados". **As fórmulas não estão reproduzidas** em nenhuma fonte disponível. |
| TRAÇÃO-2005 | 36 (23), 46–48 (33–35) | PEREIRA PINTO (1985): provas de carga em grelhas inclinadas para torres estaiadas (comportamento, sem método). DAVISON DIAS (1987): sapatas de fuste inclinado, carga no eixo do fuste, **desempenho pior que as de fuste vertical**. |

Conclusão factual: **nenhuma fonte disponível dá fórmula de Biarez/Grenoble para carga inclinada nem para tubulão inclinado**, nem
Broms com tração simultânea. O tratamento publicado é a **decomposição**: componente vertical contra a capacidade à tração (cone ou
Grenoble), componente horizontal contra o empuxo (Broms / Power Division / Rankine), cada uma isolada (FLT-DE 368; FTLT-2004 196 e 198).

### 1.2 Métodos de tubulão nas fontes que valem para o estai
**Arrancamento — tronco de cone invertido** (FTLT-2004 131–133 (109–111); FLT-DE 65):
- `Pu = Gtub + Ps` (7.7); `Ps` = peso do solo no tronco de cone que parte da borda da base com ângulo α com a vertical:
  α = 20° (areias), 30° (argilas) (NAVFAC DM-7).
- `FSA = Pu / Pa ≥ 1,5` (cargas transientes) ou `≥ 2,0` (permanentes) (7.8).
- Não existe hoje como autor no programa (o tubulão só tem Biarez).

**Arrancamento — Grenoble/Biarez**: o que o programa já tem (validação vertical no §4, V-01 e V-02).

**Carga horizontal — método do Journal of Power Division, mar/1969** (FTLT-2004 133–137 (111–115)): tubulão rígido, reação
horizontal linear com a profundidade.
- `N = Δ/L` (7.9), Δ = altura da carga acima do terreno; `K = (1−N²)/(2(2+N))` (7.10); `Y = (L − (N·L + K·L))/2` (7.11)
- `S1 = 6H(1+N)/(L·d·(1+N)²)` (7.12); `S2 = S1·(N+3)²/(8(2+N)(1+N))` (7.13)
- `S1 ≤ (pp1 − pa1)/FS` (7.14), `S2 ≤ (pp2 − pa2)/FS` (7.15), FS mín. 1,5;
  `pp1 = γs·H·tg²(45+φ/2) + 2c·tg(45+φ/2)`, `pa1 = γs·H·tg²(45−φ/2) − 2c·tg(45−φ/2) ≥ 0` (7.16–7.17; aqui "H" é a profundidade);
  `pp2, pa2` iguais com Y (7.18–7.19).
- `Mmáx = H·(Δ + 15/16·Y)` (7.20), `Vmáx = H` (7.21). Combinações críticas: flexo-tração em Y e cortante com tração.
- Para base alargada: "corrigir o valor da tensão horizontal na base, através da relação dos diâmetros adotado e o real" (sem fórmula).
- Também não existe como autor no programa. É o método de empuxo mais próximo do que FLT-DE 368 descreve.

**Tubulão em rocha** (FTLT-2004 139–141 (117–119)): tração resistida por atrito concreto–rocha (τRA, "valores conservadores", sem
número no texto); flexo-tração `N = Ntorre + Gpp`, `M = H·(Δ + hs)`, `V = H`; engaste ~50 cm abaixo do topo da rocha. (Nota: o
livro troca os rótulos Hcompressão/Htração entre 7.22–7.27; conferir antes de usar.)

### 1.3 Proposta de pacote de cargas do estai (decomposição pelo ângulo)
Notação: `Te` = tração no estai (axial, kgf), `θ` = ângulo do estai **com a vertical**, `β` = direção do estai em planta.

1. **Se a torre vier com componentes** (V, T, L no ponto do estai, como hoje no CSV): nada a decompor. `cargas_tracao` = as
   hipóteses com `vertical_kgf = V`, `transversal_kgf = T`, `longitudinal_kgf = L`; `cargas_compressao = []`. O ângulo serve só
   para conferir (`atan(√(T²+L²)/V)` deve bater com θ) e para o tubulão inclinado.
2. **Se vier só a tração do cabo** `Te`:
   `V = Te·cos θ` (arrancamento), `H = Te·sen θ` (horizontal, sempre simultâneo e no mesmo plano do estai);
   `transversal = H·cos β`, `longitudinal = H·sen β` (β da planilha: `Sec_trans`/`Sec_long`).
   Exemplo de controle C1: Te = 10 000 kgf, θ = 30° → V = 8 660,3 kgf, H = 5 000,0 kgf.
3. Campos novos sugeridos no pacote (sem mudar os autores que já existem):
   `pacote["estai"] = {"tracao_axial_kgf": Te, "angulo_vertical_graus": θ, "angulo_planta_graus": β,
   "tubulao_inclinado": bool, "altura_aplicacao_m": afloramento + h_grampo}`.
   Com V e H já nas cargas, `calc_ts*/tc*_arrancamento_biarez` e os tombamentos (`broms_planilha`, `broms_livro`, `winkler`) rodam
   como estão: Biarez com V, Broms com H — exatamente a decomposição de FLT-DE 368 / FTLT-2004 198.
4. O que muda em relação ao autoportante:
   - `cargas_compressao` vazia → compressão Terzaghi deve sair `nao_aplica` (hoje `max()` de lista vazia dá erro).
   - Ponto de aplicação de H: no estai é o olhal do grampo U (FLT-DE Fig. 3.8: ~0,20 m acima do concreto), não o topo do concreto.
     `broms_planilha` usa `L + Gmáx`; `broms_livro`/`winkler` usam `e = Gmáx`. Seria preciso somar `h_grampo` (ou usar `altura_aplicacao_m`).
   - Simultaneidade: no estai V e H vêm da mesma hipótese; os autores atuais tomam Hmáx e Vmáx de hipóteses possivelmente diferentes
     (conservador; para estai coincidem, pois ambos são proporcionais a Te).
   - Interação V×H: nenhuma fonte reduz a capacidade à tração pela presença de H nem a resistência lateral pela tração. Os autores
     atuais também não. (Na N1 envoltória a tração já reduz o Mu; o `broms_livro` longo usa esse Mu.)
   - FS de referência diferentes por fonte (ver §3).
5. **Tubulão inclinado alinhado ao estai**: em eixos do tubulão a carga é só axial (`Te`), H = 0 → Broms/Winkler não se aplicam
   (ou só ao peso próprio transversal). Não há fórmula de Grenoble/Biarez para fuste inclinado nas fontes; TRAÇÃO-2005 33–35
   (Davison Dias) registra desempenho pior do fuste inclinado. Opções que só a engenheira decide: (i) não oferecer tubulão inclinado;
   (ii) calcular como vertical com `L_vertical = L·cos θ` e `V = Te` (conservador?), peso próprio `W·cos θ` no eixo; (iii) usar
   `P = Q/cos θ` (FTLT-2004 7.64) com Q do tubulão vertical equivalente.

---

## 2. (b) Tirante

O termo nas fontes de LT: o "tirante" é a barra que liga o cabo do estai à peça enterrada (FTLT-2004 Fig. 7.40 "TIRANTE";
FLT-DE 148 "Tirante do estai"; FLT-DE 369 "esforços de tração nos estais transmitidos aos tirantes"), ancorada num bloco/placa
no solo ou em rocha (FLT-DE 316–322: "tirante ancorado em rocha", "armação de tirantes ancorados em rocha", "verificação da
inclinação do tirante"). Tirante injetado com bulbo (NBR 5629) só aparece citado (VL 69 refs.; FLT-DE 252 lista a NBR 5629 em
solo grampeado; VL 240–241 descreve microestaca "semelhante a um bulbo de tirante") — **sem nenhuma fórmula de aderência
bulbo–solo nas fontes disponíveis**.

### 2.1 Tirante com bloco enterrado em solo — Meyerhof e Adams (FTLT-2004 196–199 (174–177))
- Execução: vala, perfil (ou par de perfis) metálico no fundo com a âncora na inclinação do estai, base concretada, **reaterro
  compactado** ("o sucesso desta fundação depende, principalmente, da boa execução desta fase").
- `P = Q / cos G3` (7.64) — P = carga última na direção do estai; G3 = ângulo do estai com a vertical.
- `Q = 2·c·D·(B5 + L5) + G1·D²·(2·S·B5 + L5 − B5)·K1·tg φ + W` (7.65) — Q = carga última vertical; c = coesão; D = profundidade
  da escavação; B5, L5 = largura e comprimento do bloco; W = peso do bloco com os complementos metálicos. **G1 não é definido no
  texto** (pela forma, é o peso específico do solo γ). A5 (altura do bloco) e L4 (comprimento do perfil C) são definidos mas não
  entram na fórmula.
- Tabela 7.1 (p. 199): φ = 5°,10°,15°,20°,25°,30°,35°,40° → S = 1,00; 1,02; 1,05; 1,12; 1,30; 1,60; 2,25; 3,45 e
  K1 = 0,70; 0,76; 0,80; 0,87; 0,90; 0,93; 0,95; 0,96.
- FS: `Pk = P / 2,5` (7.66), recomendação dos autores.
- Unidades: as do usuário (fórmula homogênea). Sem exemplo numérico publicado. Caso de controle C2 (dados fictícios,
  c = 10 kPa, D = 2,5 m, B5 = 0,8 m, L5 = 1,5 m, γ = 16 kN/m³, φ = 25°, W = 30 kN, θ = 30°): Q = 261,67 kN; P = 302,15 kN; Pk = 120,86 kN.
- Observação: esta peça (bloco + barra) pode coincidir com o que os colegas tratam em "viga L"/"bloco"; confirmar a fronteira.

### 2.2 Tirante (chumbador) ancorado em rocha — FTLT-2004 183–187 (161–165)
Escrito para os chumbadores do bloco ancorado, mas é o único método de barra grauteada em rocha nas fontes:
1. Aço: `Nu = As·fyd` (7.59); `Nk = Nu/γf` (7.60). Bitolas usuais CA-50 16, 20, 25 mm.
2. Barra × argamassa: `lb1 = (φ/4)·(fyd/τbu)` (7.61), τbu "dado pela NBR 6118" (no programa já existe `fbd_mpa`);
   reduzido pela carga: `lb = (φ/4)·(fyd/τbu)·(Natuante/Nk)` (7.62). Todo o comprimento embutido conta ("não se utilizando trechos
   sem aderência como é comum no caso de alguns tirantes").
3. Argamassa × rocha: `lbB = (φ²·fyd/4)·(1/(φB·τRA))·(Natuante/Nk)` (7.63), φB = diâmetro do furo;
   τRA (último): 0,15 MPa rocha alterada; 0,38 MPa semi-alterada ou sã fraturada; 0,60 MPa sã.
4. Cone de rocha: geratriz a ~30° com o eixo da barra; tensão de cisalhamento na ruptura 0,10 a 0,25 MPa (mesmas três categorias).
   **A fórmula do cone não é dada** (posição do vértice, uso de peso da rocha e redução por interferência entre cones, Fig. 7.36, ficam em aberto).
- Caso de controle C3 (fictício: φ = 25 mm, fyd = 435 MPa, γf = 1,4, Natuante = 100 kN, fbd NBR 6118 com η1 = 2,25 e γc = 1,4
  → 2,886 MPa, φB = 75 mm, τRA = 0,38 MPa): Nu = 213,5 kN; Nk = 152,5 kN; lb1 = 942 mm; lb = 618 mm; lbB = 1 564 mm;
  cone com vértice na ponta, l = 1,564 m, τ = 0,10 MPa: R = τ·π·(l·tg30°)·(l/cos30°) = 512,1 kN (fórmula assumida, não publicada).

### 2.3 Barra do estai dentro do tubulão (grampo U / barra com placa)
FLT-DE 146 e Fig. 3.8: barra com placa de ancoragem e contraporcas; grampo U no tubulão. Nenhuma fonte dá a verificação; o que
se aplicaria é 2.2 itens 1–2 (aço e aderência/ancoragem no concreto, NBR 6118). A planilha tem os campos `C_tgrampo`,
`Ancoragem_grampo`, `Nc_grampo` sem cálculo.

### 2.4 Bulbo em solo (tirante injetado)
Não há método nas fontes (nem NBR 5629, nem Ostermayer/Bustamante). Seria preciso trazer outra referência.

---

## 3. Comparação entre fontes (onde divergem)
| Tema | Divergência |
|---|---|
| Arrancamento do estai | FLT-DE 368: cone; FTLT-2004 131: cone (α 20°/30°); FTLT-2004 198: Meyerhof–Adams com `Q/cos θ` (bloco); programa: Biarez/Grenoble. TRAÇÃO-2005 27 (14) diz que Grenoble é o mais usado no Brasil, "embora o Método do Cone seja ainda utilizado". |
| Horizontal do estai | FLT-DE 368: empuxo sem coesão e com tensão limite; FTLT-2004 133–137: Power Division (com coesão em pp/pa, FS 1,5); programa: Broms (planilha `½DγL³Kp`, só φ) e cap. 15 (Broms livro, Winkler). |
| Ângulo do estai | FTLT-2004 (G3) e planilha (α, Inputs!M23): com a **vertical**; FLT-DE Fig. 3.8: α desenhado com a **horizontal**; tela: sem referência. |
| FS | Biarez/Broms do programa: γf = 1,1 na carga e FS ≥ 1; cone FTLT-2004: FSA ≥ 1,5 (transiente) / 2,0 (permanente); Meyerhof–Adams estai: 2,5 sobre P; Power Division: 1,5; FLT-DE tombamento: C.S.T. ≥ 1,5; ensaio (FLT-DE 369): 50 mm / 25 mm. |
| Inclinação pequena | TRAÇÃO-2005 17: 7–10° (montante) tratada como vertical; estai ≈ 30° (FTLT-2004 37) não é pequena. |
| Tubulão com base (vertical) | FLT-DE 96–98 calcula ruptura generalizada **e** localizada e adota a **menor** (1 685,5 kN); o autor `tcb.arrancamento.biarez` calcula só o modelo da base localizada (m·M) + fuste — ver V-02 (tema do tubulão autoportante, registrado aqui porque o estai usa o mesmo autor). |

---

## 4. Exercícios de validação

**Não há nas fontes nenhum exemplo numérico resolvido de estai (carga inclinada), tubulão inclinado, Broms com estai, tirante,
chumbador ou Meyerhof–Adams.** Busca: "estai", "tirante", "inclinad", "ancoragem", "bulbo", "grampo", "Exemplo/Exercício" em
todos os txt; os exemplos existentes são de Grenoble vertical (FLT-DE 85–104: grelhas, sapata, tubulão com base, estaca
estratificada) e não são de estai. Os dois abaixo são os únicos que validam a parcela vertical do **tubulão com base para estai**
(Biarez); os de grelha/sapata/estaca ficam com os colegas desses tipos.

```json
[
 {"id": "V-01-flt-tubulao-base-ruptura-generalizada",
  "fonte": "FLT-DE (Fundações para LT – Dimensionamento e Execução), Fig. 3.19/3.20, Danziger e Pinto (1979)",
  "pagina": "96-97",
  "entrada": {"gamma_kN_m3": 17, "c_kPa": 20, "phi_graus": 25, "D_m": 5.50, "R_base_m": 0.90, "R_fuste_m": 0.40,
              "P_tubulao_kN": 97.8, "q0_kPa": 0, "lambda_graus": -6.25,
              "formula": "Qft = 2π·R·D·[c·Mc + γ·D·(Mφ+Mγ) + q0·Mq] + P + π(R²−Rf²)·γ·D"},
  "esperado": {"D_sobre_R": 6.11, "Mc": 1.03, "Mphi_gamma": 0.26, "Mq": 0.33, "Qft_kN": 1685.5},
  "tolerancia": "Qft ±0,1 kN com os coeficientes publicados; ±1% com os coeficientes analíticos do programa"},
 {"id": "V-02-flt-tubulao-base-ruptura-localizada",
  "fonte": "FLT-DE, mesmo exemplo",
  "pagina": "97-98",
  "entrada": {"gamma_kN_m3": 17, "c_kPa": 20, "phi_graus": 25, "D_m": 5.50, "R_base_m": 0.90, "R_fuste_m": 0.40,
              "P_tubulao_kN": 97.8, "e_m": 0.50, "lambda_fuste_graus": -3.125,
              "formula_base": "Qbase = π(R²−Rf²)·m·M·(γ·D·tgφ + c)",
              "formula_fuste": "Qfuste = 2π·Rf·D·[c·Mc + γ·D·(Mφ+Mγ) + q0·Mq]"},
  "esperado": {"m": 0.75, "M": 11.7, "Qbase_kN": 1139.6, "D_sobre_Rf": 13.75, "Mc": 0.99, "Mphi_gamma": 0.25, "Mq": 0.39,
               "Qfuste_kN": 596.8, "Qft_kN": 1834.2, "adotado_pela_fonte": "min(V-01, V-02) = 1685.5 kN (generalizada)"},
  "tolerancia": "±0,1 kN com os coeficientes publicados; ±1% com os do programa"}
]
```

Refeito em Python (`val05.py`):
| Item | Publicado | Recalculado (coef. publicados) | Com as expressões do programa (`arrancamento_biarez`) |
|---|---|---|---|
| V-01 Mc / Mφγ / Mq | 1,03 / 0,26 / 0,33 | — | 1,026 / 0,255 / 0,332 |
| V-01 Qft | 1 685,5 kN | **1 685,5 kN — confere** | 1 669,6 kN (−0,9%; diferença dos coeficientes tabelados arredondados) |
| V-02 M (base) | 11,7 | — | 11,64 (`coef_base` do `calc_tcb_arrancamento_biarez`) |
| V-02 Qbase | 1 139,6 kN | **1 139,6 — confere** | 1 133,8 kN |
| V-02 Mc / Mφγ / Mq fuste | 0,99 / 0,25 / 0,39 | — | 0,984 / 0,251 / 0,384 |
| V-02 Qfuste | 596,8 kN | **596,8 — confere** | 596,4 kN |
| V-02 Qft | 1 834,2 kN | **1 834,2 — confere** | 1 828,1 kN (−0,3%) |

Observação: o exemplo usa o perímetro 2πR (o texto extraído mostra "π·b·D", que dá 987 kN e não confere; com `pb` = perímetro
da base confere). `m = 0,75` corresponde ao `fator_base = 0,75 se z ≥ raio` do programa.

Casos de controle **sem resposta publicada** (calculados aqui, servem só para teste de implementação; não são validação):
C1 decomposição (§1.3), C2 Meyerhof–Adams (§2.1), C3 chumbador em rocha (§2.2).

---

## 5. Mastro da estaiada
- FTLT-2004 196 (174): os mastros "têm a particularidade de sempre estarem comprimidas. Normalmente recebem apenas cargas
  horizontais e verticais de compressão, pois os mastros são articulados no topo das fundações, não introduzindo nelas momentos fletores."
- Tipos nas fontes: sapata pré-moldada para mastro central (FLT-DE 59 Fig. 3.7, 313, 323, 327), tubulão "tipo A/B" para mastro
  central (FLT-DE 342), microestacas Ischbeck para mastro central (FLT-DE 326). Nenhum método de cálculo específico do mastro.
- Planilha: mesmo cálculo do tubulão; campos do apoio articulado (`Hcalota`, `Dcalota_ext/int`, `Lpino`, `Lpino_exposto`,
  `e_chapa`, `Dist_MC_MA`) existem mas não são calculados.
- O que muda em relação ao que o programa já faz: (1) sem tração → arrancamento `nao_aplica` (hoje `max()` de lista vazia
  dá erro em `arrancamento_biarez`); (2) M = 0 no topo, H aplicado no pino/calota → altura de aplicação = afloramento + altura
  da calota/pino, não só Gmáx; (3) compressão Terzaghi e tombamento (H pequeno) iguais aos atuais; (4) verificações do apoio
  (pino, calota, chapa, compressão localizada) não existem em nenhuma fonte disponível; (5) "sapata para mastro" está como
  pendência P5 do fluxograma.

---

## 6. Dúvidas que só a engenheira decide
1. `angulo_estai_graus` da tela é medido da **vertical** (FTLT-2004 G3, planilha `alfa`) ou da **horizontal** (FLT-DE Fig. 3.8)?
2. As cargas do estai chegam como componentes (V, T, L) ou como tração no cabo `Te` (e então decompor por θ e β)?
3. Arrancamento do tubulão de estai: só Biarez (como o fluxograma diz) ou também o tronco de cone (FTLT-2004 7.7–7.8; FLT-DE 368) como 2º autor? Com qual α (20°/30°) e FS (1,5/2,0)?
4. Horizontal do estai: basta Broms planilha/Broms livro/Winkler ou incluir o método do Journal of Power Division (FTLT-2004 7.9–7.21) ou o "empuxo sem coesão com tensão limite" (FLT-DE 368, sem fórmula)?
5. Ponto de aplicação de H no estai: topo do concreto (como hoje) ou olhal do grampo U (~0,20 m acima, FLT-DE Fig. 3.8)? Mesmo para o mastro (pino/calota).
6. Considerar alguma interação entre tração e horizontal (redução de capacidade)? Nenhuma fonte quantifica.
7. Tubulão inclinado alinhado ao estai: oferecer? Se sim, com que modelo (vertical equivalente L·cosθ, `Q/cosθ`, ou outro)?
8. FS/coeficientes do estai: manter γf = 1,1 e FS ≥ 1 das planilhas, ou adotar 2,5 (Meyerhof–Adams), 1,5/2,0 (cone)?
9. "Estai · Tirante" do programa é: (a) a barra + bloco enterrado (Meyerhof–Adams, FTLT-2004 7.64–7.66); (b) a barra ancorada em rocha (chumbador, FTLT-2004 7.59–7.63 + cone 30°); (c) tirante injetado com bulbo em solo (NBR 5629, sem fonte disponível); ou mais de um?
10. Meyerhof–Adams: confirmar que G1 = γ do solo (não definido no texto) e que D é a profundidade da escavação até a base do bloco; fronteira com "viga L"/"bloco" dos colegas.
11. Cone de rocha do tirante: vértice na ponta da barra? incluir peso da rocha? redução por interferência entre tirantes vizinhos? qual τ (0,10–0,25 MPa) por categoria de rocha?
12. τbu barra–argamassa: usar o `fbd` da NBR 6118 do programa (γc = 2,2 da planilha → 1,836 MPa) ou outro valor para graute?
13. Verificar o grampo U / barra do estai dentro do tubulão (campos `C_tgrampo`, `Ancoragem_grampo`, `Nc_grampo` da planilha) — com qual método?
14. Mastro: verificar pino/calota/chapa? Com qual referência? Arrancamento do mastro sempre `nao_aplica`?
15. Tubulão com base (vale também para o estai): adotar o menor entre ruptura generalizada e localizada, como FLT-DE 96–98, em vez de só o modelo localizado do `tcb.arrancamento.biarez`?
