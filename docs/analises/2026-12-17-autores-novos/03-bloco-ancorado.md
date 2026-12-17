# 03 — Bloco ancorado em rocha: planilha ARAXA × livros

Análise apenas; nada foi alterado no repositório. Arquivos de apoio em
`C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/analise/03-ba/`:
`ba_calc.py` (refaz a aba do caso real e confere 175 células contra os valores gravados no xlsx),
`ba_livro.py` (aplica as fórmulas do livro de 2004 aos dados do caso), `caso_M5AH.json`, `exercicios_livro.json`.

Unidades da planilha: forças em kgf, geometria em m, seções em cm, tensões em kgf/cm²
(τ_ar e τ_br entram em kgf/m² e são multiplicados por 10⁻⁴). "×1,1" = `C14` (FS_carreg) aplicado às cargas da torre.

---

## 1. Mapa da planilha `BLOCO ANCORADO.xlsx`

### 1.1 Abas

| Aba | Conteúdo |
|---|---|
| `Barras` | NBR 7480: φ (mm) → massa (kg/m) e área (cm²); `K4:O4` = quantidades de chumbadores possíveis (4, 8, 12, 16, 20); `S1:S2` = Sim/Não. |
| `PARÂMETROS` | Por classe de rocha VIa / VIb / VIc: RQD, γr, σr, τar, τbr, φ (ver 1.2). FS mínimos (`F2:G7`). Preços unitários (`I2:L8`). |
| `TEMPLATE` | Versão antiga da aba de cálculo (não tem a linha `fck,nata`; linhas deslocadas uma posição). **A referência é a aba do caso real.** |
| `M5AH-VIb (0A)` | Caso real preenchido (torre M5AH, rocha VIb). |
| `Planilha1` | Resumo de quantitativos (puxa `G24:G29`, `H30` do caso). |

### 1.2 `PARÂMETROS` — rochas (puxados por `LOOKUP(C3; B1:D1; …)`)

| Linha | Símbolo | VIa (sã/pouco fraturada) | VIb (medianamente fraturada) | VIc (fraturada) | Usado em |
|---|---|---|---|---|---|
| 2 | RQD (%) | 75 | 50 | 25 | **não usado** |
| 3 | γr (kgf/m³) | 2600 | 2000 | — (vazio) | `C4` "γsolo" → peso de terra sobre o bloco (PS) |
| 4 | σr (kgf/cm²) | 10 | 8 | — | `C13` → compressão |
| 5 | τar (kgf/m²) | 40 000 | 18 000 | — | `C11` → aderência nata × rocha |
| 6 | τbr (kgf/m²) | 5 000 | 3 000 | — | `C12` → cone de rocha (individual e grupo) |
| 7 | φ (°) | 45 | 38 | 38 | **não usado** (o cone é fixo em 30°, constante 2,1) |

VIc só tem φ: escolher VIc dá zero em γr, σr, τar, τbr → divisões por zero.

FS mínimos (`G2:G7`): fchumb 1,00; σmax 1,00; ll,min 1,25; lc,min 1,25; Fru 1,25; σ1 1,25.
**Nenhuma fórmula nem formatação condicional usa essas células.** A formatação condicional existe só nos FS estruturais (limite 1). No caso real, **ll,min da hipótese A5 11HR dá FS = 1,211 < 1,25** e nada acusa.

### 1.3 Entradas da aba do caso (`M5AH-VIb (0A)`)

**Material (B3:C17)**: rocha `C3` = VIb; γsolo `C4` = LOOKUP γr (=2000); γconc `C5` = 2500; fck `C6` = 250; **fck,nata `C7` = 150**;
fyk `C8` = 5000; cob `C9` = 0,05 m; fyd,chumb `C10` = fyk/FSchumb·0,9 = 2571,43; τar `C11`; τbr `C12`; σr `C13`;
FScarreg `C14` = 1,1; FSaço `C15` = 1,15; FSconc `C16` = 1,4; FSchumb `C17` = 1,75.

**Cargas (E3:I12)**, quatro hipóteses de compressão (linhas 3–7) e quatro de tração (linhas 8–12):

| | C3 1I | A4 1 | A4 11I | A4 11II |
|---|---|---|---|---|
| C (kgf) `F4:I4` | 78 156 | 68 776 | 63 246 | 38 807 |
| HCT `F5:I5` | 4 247 | 7 147 | 7 304 | 12 193 |
| HCL `F6:I6` | 2 813 | 5 818 | 10 131 | 10 093 |
| HCR = √(HCT²+HCL²) `F7:I7` | 5 094,1 | 9 215,7 | 12 489,4 | 15 828,4 |

| | C5 1R | A5 1R | A5 11HR | A5 11HRI |
|---|---|---|---|---|
| T (kgf) `F9:I9` | 66 960 | 61 834 | 51 033 | 24 021 |
| HTT `F10:I10` | 3 013 | 5 036 | 7 149 | 9 767 |
| HTL `F11:I11` | 3 583 | 7 335 | 11 517 | 9 749 |
| HTR `F12:I12` | 4 681,5 | 8 897,4 | 13 555,4 | 13 799,9 |

**Geometria (K3:M30)**: A `L3` = 2,4 (lado da base); a `L4` = 0,8 (lado do fuste); Gmin `L5` = 0,3; Gmax `L6` = 1,8 (afloramento);
Lf min `L7` = 1,2; Lf max `L8` = 2,3 (fuste enterrado); La `L9` = 0,8 (altura do bloco); Lb `L12` = 4,55 m (chumbador dentro da rocha);
L1 `L13` = A − 0,30 = 2,10 (lado do quadrado dos furos); φfuro `L14` = 0,10 m; φchumb `L16` = 0,025 m;
nº de furos `B66` = 8; barras por furo `L15` = `C94` (calculado = 2); h `L17` = Gmax+Lfmax = 4,1;
Hmin `L18` = Gmin+Lfmin+La = 2,3; **Hmax `L19` = Gmax+Lfmax+La = 4,9 m (braço de todos os momentos)**.
Verificações geométricas sem semáforo: (La)anc `L10` = (máx 0,7·lb,nec + 5)/100 = 0,605; (La)mín `L11` = (A−a)/3 = 0,533.
Stub: `O7` h = 750, `O8` H = 707, sec β `O11` = 1,061 → inclinação α `O15` = arccos(1/1,061) = 19,52°.

**Pesos**: PP `L28`/`C42` = [a²(Gmin+Lfmin) + A²La]·γc = 13 920 (mínimo, para arrancamento);
PfM `L29`/`C40` = [a²(Gmax+Lfmax) + A²La]·γc = 18 080 (máximo, para compressão);
PS `L30`/`C103` = (A² − a²)·Lfmax·γsolo = 23 552 (**γsolo vem da linha γr da rocha**).

### 1.4 Verificações (fórmulas reescritas; valores do caso, hipóteses 1/2/3/4)

#### (a) Reação por furo — "DIMENSIONAMENTO DAS REAÇÕES NOS CHUMBADORES" (`B35:W66`)
Furos em quadrado de lado L1, em padrões fixos de 4/8/12/16/20 (`C46:D65`). Com n = 8: cantos e meios de lado, x, y ∈ {−105; 0; +105} cm; Σx² = Σy² = 6,615 m² (`C66`).

- Td = T·1,1 (`C41`); Mlong = HTL·1,1·Hmax (`C38`); Mtrans = HTT·1,1·Hmax (`C39`)
- Ni = (Td − PP)/n + Mtrans·xᵢ/Σx² + Mlong·yᵢ/Σy² (`E:H46..65`, repetido em J–M, O–R, T–W)
- **Nt = máx Ni ≥ 0** (`H66`, `M66`, `R66`, `W66` → `C90:F90`)

| | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Nt (kgf) | 13 110,24 | 17 346,25 | **21 246,84** | 18 259,91 |

Não entra o peso de terra sobre o bloco nem a excentricidade da carga pela inclinação do fuste.

#### (b) Seção de aço do chumbador (`B87:F98`)
As,calc = Nt / fyd,chumb (`C91`), com fyd,chumb = 5000/1,75·0,9 = 2571,4 kgf/cm²; φequi (`C92`);
nº de barras por furo = ⌈máx As,calc / (π φ²/4)⌉ = 2 (`C93:C94`); As,adot = 2·π·2,5²/4 = 9,8175 cm² (`C97`);
**FS = As,adot / As,calc** (`C98`) = 1,926 / 1,455 / **1,188** / 1,383 (mín. 1,00).

#### (c) Compressão — "TENSÃO MÁXIMA NA ROCHA" (`B100:K109`)
- N = C·1,1 + PfM + PS (`C105`); Ml = Hmax·HCL·1,1; Mt = Hmax·HCT·1,1
- **σmax = [N/A² + 6(Mt + Ml)/A³]/10⁴** (kgf/cm², canto do bloco) (`C108`)
- **FS = σr/σmax** (`C109`) = 2,069 / 1,578 / 1,331 / **1,198**
- Coluna paralela `H108:K109` com σ = 6·1,3 = 7,8 kgf/cm² fixo: FS = 2,017 / 1,539 / 1,298 / 1,168 (origem não documentada; não vai para a conferência).
- Não verifica σmin ≥ 0 nem descolamento: os chumbadores absorvem a tração.

#### (d) Arrancamento — aderência nata × rocha ("Aderência Lateral", `B112:F119`)
- Nn = fyd,chumb·π φ²/4 (`C115`, 1 barra; cancela-se)
- **ll,min = φ²·fyd,chumb·Nt / (4·φfuro·τar·Nn) = Nt / (π·φfuro·τar)** (`C117`) = 231,8 / 306,7 / 375,7 / 322,9 cm
- **FS = Lb/ll,min** (`C119`) = 1,963 / 1,483 / **1,211** / 1,409 (mín. 1,25 → **a hipótese 3 não passa**)

#### (e) Arrancamento — cone de rocha por chumbador (`B121:F125`)
- **lc,min = √[Nt / (2,1·τbr)]** (`C124`) = 144,3 / 165,9 / 183,6 / 170,2 cm. A constante 2,1 ≈ π·tan30°/cos30° = 2,094 é a área lateral do cone de semiabertura de 30° (A = 2,094·L²).
- **FS = Lb/lc,min** (`C125`) = 3,154 / 2,742 / **2,478** / 2,673. É FS sobre o **comprimento**: em força equivale a FS² (2,478² = 6,14).
- Não usa o peso do cone de rocha (γr).

#### (f) Arrancamento — cone de rocha do grupo (`B127:F133`)
- **SL = [4·1,15·Lb·(L1 + 0,25·Lb) + 2,1·Lb²]·10⁴** cm² (`C130`) = 1 112 361 cm²
  (1,15 ≈ 1/cos30° = inclinação da face; 2,1·Lb² = cantos cônicos. O termo 0,25·Lb não bate com a geometria de um tronco de pirâmide a 30°, que daria tan30° = 0,577·Lb; a origem não está documentada.)
- Fr = SL·τbr = 333 708 kgf (`C131`); Fru = Fr/n = 41 713,5 (`C132`)
- **FS = Fru/Nt,máx** (`C133`) = 3,182 / 2,405 / **1,963** / 2,284 (mín. 1,25).

#### (g) Tensão combinada no aço (`B135:F141`)
- σ = T·1,1/(n·As,adot) (`C138`): é a tração **média** por furo, não Nt.
- τ = máx(HTR, HCR)·1,1/(n·As,adot) (`C139`): mistura a horizontal da compressão com a tração.
- σ1 = [σ + √(σ² + 4τ²)]/2 (`C140`); **FS = fyd,chumb/σ1** (`C141`) = **2,726** / 2,906 / 3,374 / 5,759.

#### (h) Ancoragem do chumbador (`M86:S99`, `E251:I260`)
- No bloco (fck 250): fctd = 0,7·0,3·fck^(2/3)/1,4; fbd = 2,25·1·1·fctd = 28,86; lb = máx(φ/4·fyd/fbd; 25φ) = 94,17 cm (`N95`);
  lb,nec = ⌈lb·α·As,calc/As,ef⌉₅ = 60 cm (α = 0,7 "com gancho") (`N99`) ≤ La − cob = 75 cm (`I88`) → "OK" (`O99`).
  Repetida em `F255:I260`: FS = 75/(0,7·lb·As,calc/As,ef) = 2,19 / 1,66 / 1,35 / 1,57.
- Na nata (fck,nata 150): fbd = 20,53; lb = 132,38 cm (`R95`); α = 1; lb,nec = 115 cm (`R99`).
  **A conferência `S99 = IF(M88>=R99;…)` compara o rótulo de texto "η1 =" com 115.** No Excel texto ≥ número dá sempre VERDADEIRO, então o "OK" é sempre falso positivo. O provável é comparar com Lb = 455 cm (`I95`).

#### (i) Estrutural — fuste (`B143:F200`)
- λ = 2·h/i, com i = a/√12 → 35,5 → "Médio" → acrescenta Nd·1,1·máx(a/30; 0,02) (o 1,1 entra de novo sobre Nd, que já é C·1,1).
- Md = H·1,1·h + (peso do fuste)·tan α·h/2 + 2ª ordem (`C150`, `C168`).
- ν = Nd/(0,85 fcd·a²), μ = e·ν/a → ω do **Ábaco 3.8** (flexo-compressão `C309:S336`; flexo-tração `C267:S294`) × **1,15** (`G158`, sem justificativa) → As = ω·0,85fcd/fyd·a²; As,mín = 0,4 % a² = 25,6 cm².
- Governa As = 64,09 cm² (tração, hip. 3) → N1 = 32 φ16 (`K148`).
- **Erro de referência**: `E158 = IFERROR(O344*…)` e `F158 = IFERROR(P344*…)` deveriam apontar `T344` e `Z344` (as linhas de tração `E176`/`F176` estão certas). Resultado: ω de compressão das hipóteses 3 e 4 sai 0. Os valores corretos são ω = 0,1289 e 0,1910, As = 28,81 e 42,67 cm². Aqui não muda a armadura (governa 64,09), mas em outro caso pode mudar.
- **Interpolação no ábaco**: ROUNDUP(x;2) volta como ROUNDDOWN + 0,01 em ponto flutuante (0,06+0,01 = 0,0699999…). Com isso o HLOOKUP cai na mesma coluna e **não interpola em μ** (hip. 2 e 4). A tabela de tração tem passo Δν = 0,02, mas a interpolação divide por 0,01. Sem esse efeito: ω_trac(hip 2) = 0,2078 em vez de 0,2070; ω_comp(hip 2) = 0,0541 em vez de 0,0484.
- Cisalhamento (modelo I, NBR 6118): VRd2 = 0,27·(1−fck/250)·fcd·a·(a−cob) = 260 357; Vc = 0,6·fctd·a·d = 46 169; Vsw (φ8 c/15, 2 ramos) = 19 683; Vd = máx(HTR, HCR)·1,1 → FS VRd2 ≥ 14,95; FS VRd3 = 11,75 / 6,50 / 4,42 / 3,78. ρsw,mín: FS = 0,735 ("aplicar somente por solicitação do cliente").

#### (j) Estrutural — bloco (`B202:F239`)
- **Face superior** (tração): Md = 3·Nt·0,105·100·1,1 (n = 8: três furos de um lado com braço y = 105 cm) (`C205`). **Nt já tem 1,1 e leva mais 1,1.**
  Md,mín = 0,8·(A·La³/6)·1,3·0,3·fck^(2/3) (`C206`) = 55 709 kgf·m. **Usa La³; o W0 da NBR 6118 é b·h²/6** (com La² daria 69 636).
  As = máx(Md; Md,mín)/(0,8·d·fyd), com d = La − (cob + φ + φ/2) = 72,6 cm; As,mín = 0,15 % A·La = 28,8.
  Nº de barras = ⌈máx/As,φ16⌉ + **11 barras extras fixas (`J206`)** = 26 (`K206`).
- **Face inferior** (compressão): Fr = round(σmax; 2)·A²/2 (`C213`); Md = Fr·A/4·1,1 (`C214`) (σmax já tem 1,1 nas cargas); As (`C216`) = 29,1 / 38,2 / 45,2 / 50,3 → 26 φ16 (`K214`).
- Cisalhamento do bloco: Vd = HCR·1,1 (só compressão). VRd2, Vc e Vsw usam **bw = A e d = A − cob = 2,35 m** (o lado da base como altura útil): FS 436 / 241 / 178 / 141. A altura do bloco é 0,8 m.
- Fendilhamento/topo, **"somente aplicável para mastros"** (`E242:M248`): Fd = 0,3·C·1,1; As = Fd/fyd. Ativo só com T = 0 (`K246 = IF($F$9=0,…)`). No caso K246 = 0 e a ancoragem (`L248`) dá #DIV/0!.

#### (k) Quantitativos (`E22:H30`)
Concreto = A²La + a²(Lfmax + média(Gmin, Gmax)) = 6,752 m³; escavação = A²·média(Lfmin+La; Lfmax+La) = 14,688 m³;
reaterro = escavação − [A²La + a²·média(Lfmin, Lfmax)] = 8,96 m³; perfuração = n·Lb = 36,4 m;
fôrmas = 4[A·La + a·média(Gmin+Lfmin; Gmax+Lfmax)] = 16,64 m²; aço = média da tabela `BE7:BE32` = 1 099,6 kg;
comprimento do chumbador = (La − cob) + Lb + 0,20 = 5,50 m (16 φ25 = 339 kg). Custo total `H30` = 33 463,13.

#### (l) Conferência (`E14:I20`, mostra os FS)
| | 1 | 2 | 3 | 4 | mín. (PARÂMETROS, não ligado) |
|---|---|---|---|---|---|
| fchumb | 1,926 | 1,455 | 1,188 | 1,383 | 1,00 |
| σmax | 2,069 | 1,578 | 1,331 | 1,198 | 1,00 |
| ll,min | 1,963 | 1,483 | **1,211** | 1,409 | 1,25 |
| lc,min | 3,154 | 2,742 | 2,478 | 2,673 | 1,25 |
| Fru | 3,182 | 2,405 | 1,963 | 2,284 | 1,25 |
| σ1 | 2,726 | 2,906 | 3,374 | 5,759 | 1,25 |

---

## 2. O método dos livros

**"Fundações de Torres de Linhas de Transmissão" (2004)**, item 7.3.7 "Blocos ancorados em rocha", pp. 178–187 do PDF (156–165 do livro). É a única fonte com método de cálculo:
- p. 178: aplicação em rocha sã ou pouco fraturada; substitui o tubulão em rocha sem explosivo.
- p. 179: chumbadores passivos CA-50 fixados com argamassa de cimento e areia; base de 1,5 a 2,5 m.
- p. 180: na compressão, H resistido por atrito rocha × concreto; na tração, só pelos chumbadores (podem ser inclinados).
- p. 181: encaixe de ~20 cm na rocha, não computado no deslizamento. **Eq. 7.45**: chumbadores tratados como estacas: Nᵢ = P/n + M_y·xᵢ/Σxᵢ² − M_x·yᵢ/Σyᵢ², com P = resultante vertical na base. H dividido igualmente entre os chumbadores; torção desprezível.
- p. 182–183: fuste como sapatas/blocos. Base como bloco sobre estacas rígido (0,5 ≤ tg θ ≤ 1,5): Tx = (1/d)ΣNᵢxᵢ (7.55), Ty idem (7.56); As = γf·T/fyd (7.57/7.58). Chumbadores CA-50 de φ16, 20 ou 25. Todo o comprimento embutido conta, sem trecho livre.
- p. 184: **Nu = As·fyd (7.59); Nk = Nu/γf (7.60)**. Aço × argamassa: **lb1 = (φ/4)·fyd/τbu (7.61)**, τbu pela NBR 6118; reduzido por **lb = lb1·N_atuante/Nk (7.62)**.
- p. 186: argamassa × rocha: **lbB = (φ²fyd/4)·1/(φB·τRA)·N_atuante/Nk (7.63)**, com **τRA = 0,15 MPa (alterada), 0,38 MPa (semi-alterada ou sã fraturada), 0,60 MPa (sã)**. Cone de rocha com geratriz a **~30° do eixo**, τ de ruptura **0,10 a 0,25 MPa**. Sem fórmula explícita; "geralmente é a condição crítica" pela **interferência entre cones** (Fig. 7.36, p. 187). Não dá fórmula de grupo.
- p. 160–164 (blocos comuns): qmax = Nc/a² + 6M_L/a³ + 6M_T/a³ < qadm; qmin > 0 (7.38/7.39), com Nc incluindo o peso do solo e M = N·e1 + PF·e2 − H(h+ℓ) (7.36/7.37). O livro **não** remete o bloco ancorado a essa verificação de compressão.

**"Fundações para LT – Dimensionamento e Execução"**: pp. 54, 57, 58 e 308–330 têm só figuras e fotos de bloco ancorado e tirante, sem cálculo. As pp. 244–252 indicadas tratam de gabiões e geossintéticos. **p. 62**: parâmetros de "Solo Tipo V – Rocha":
- Rocha medianamente decomposta: γ = 20 kN/m³; σadm horizontal 0,35 MPa; aderência concreto/rocha 165 kPa; rocha/rocha 50 kPa.
- Rocha sã: γ = 24 kN/m³; σadm horizontal 0,7 MPa; concreto/rocha 400 kPa; rocha/rocha 100 kPa; φ = 45°; espraiamento 30°; σadm compressão 1,0 MPa.
- p. 53: majoração usual 1,10 (suspensão) e 1,20 (ancoragem).

**"Capacidade de carga… Tração (2005)"**: nada específico. p. 23 só observa que o tronco de cone não serve para chumbador preso ao teto.

**Exemplos resolvidos**: nenhum dos livros fornecidos (2004, Dimensionamento e Execução, 2005, Velloso, Alonso ×2) tem exemplo numérico de bloco ancorado, chumbador ou cone de rocha. Busquei por chumbador, ancorado em rocha, tirante, nata/graute, cone de rocha e exemplo.

---

## 3. Planilha × livro

| Item | Planilha | Livro | Situação |
|---|---|---|---|
| Reação por chumbador | Nᵢ = (T·1,1 − PP)/n + Mt·x/Σx² + Ml·y/Σy², M = H·1,1·Hmax | Eq. 7.45 (2004, p. 181), idêntica | **Coincide.** Planilha: P sem peso de terra, M sem N·e (fuste inclinado), padrões fixos de 4–20 furos em L1 = A − 0,30. |
| Aço do chumbador | fyd,chumb = fyk/1,75·0,9 = 2571; FS = As/As,calc ≥ 1,0 com Nt ×1,1 | Nu = As·fyd (fyd = fyk/1,15), Nk = Nu/γf (γf sem valor) | **Diverge no fator.** Planilha ≈ 2,14 sobre fyk; livro 1,15·γf. No caso: FS planilha 1,188; livro (γf = 1) 2,009. |
| Aço × nata | lb NBR 6118 com fck,nata 150; lb,nec = 115 cm; checagem quebrada (S99) | 7.61/7.62: lb1 = φfyd/(4τbu)·Nat/Nk | **Forma coincide.** Redução difere: As,calc/As,ef com fyd,chumb (0,842) contra Nat/Nk (0,498 com γf = 1) → 115 contra 65,9 cm. A planilha não verifica de fato. |
| Nata × rocha | ll = Nt/(π·φfuro·τar); FS_L = Lb/ll ≥ 1,25 | 7.63 = γf·Nat/(π·φB·τRA) | **Fórmula idêntica** com γf = 1 (a planilha põe o FS no comprimento). τ diverge: planilha VIa 0,39 MPa, VIb 0,18 MPa; livro 2004 0,60 / 0,38 / 0,15 MPa; DE p. 62 concreto/rocha 0,40 / 0,165 MPa (**a planilha segue o DE p. 62**). |
| Cone individual | Semiabertura 30°, área 2,1·L², τbr; FS sobre o comprimento ≥ 1,25 | Cone 30°, τ 0,10–0,25 MPa, sem fórmula | **Ângulo coincide.** τbr da planilha (0,049 / 0,029 MPa) é 2 a 8 vezes menor que o livro 2004 e cerca de metade do DE p. 62 "rocha/rocha" (100 / 50 kPa). FS em comprimento ≠ FS em força. Peso da rocha ignorado nos dois. |
| Cone do grupo | SL = 4·1,15Lb(L1 + 0,25Lb) + 2,1Lb²; Fru = SL·τbr/n contra Nt,máx | Só cita a interferência (Fig. 7.36) | **Só a planilha tem.** Origem do 0,25·Lb não documentada. |
| Compressão na rocha | σmax = N/A² + 6(Ml+Mt)/A³ ≤ σr; N com PfM + PS(γr) | Bloco ancorado: Ni como estacas (7.45), sem σ na rocha. Blocos comuns: mesma σmax + exigência σmin > 0 | **Parcial.** A planilha usa a fórmula de bloco comum sem σmin. Valores de σr: VIa 0,98 MPa ≈ DE 1,0 MPa (sã); VIb 0,78 MPa sem equivalente no livro (DE só dá 0,35 MPa horizontal para medianamente decomposta). |
| Deslizamento | — | Atrito rocha × concreto na compressão; chumbadores na tração (p. 180–181) | **Só o livro menciona**, sem fórmula. |
| Cortante/tração no aço | σ1 principal com T médio e máx(HT, HC) | H/n por chumbador, sem verificação combinada | Só a planilha. |
| Base do bloco | Momento de 3 furos × y, z = 0,8d, ×1,1 duplo; Md,mín com La³; +11 barras | Tx = ΣNᵢxᵢ/d; As = γf·Tx/fyd (bloco rígido) | **Diverge na forma.** Ordem de grandeza parecida. |
| Fuste | Ábaco 3.8 (ω×1,15), λ, 2ª ordem | "Como sapatas e blocos" | Igual ao fuste de sapata do programa (mesmo ábaco). Erro E158/F158 só na planilha. |
| Rigidez | (La)mín = (A−a)/3 → tg θ ≥ 0,667 | 0,5 ≤ tg θ ≤ 1,5 (p. 182) | Compatível, sem semáforo. |
| Classes de rocha | VIa/VIb/VIc por RQD (75/50/25) | 2004: alterada / semi-alterada-sã fraturada / sã; DE: Tipo V (2 subclasses) | Nomenclatura diferente; RQD não é usado. |
| FS | Mínimos documentados, não aplicados; cargas ×1,1 | DE p. 53: 1,10 / 1,20 | FS reais não ligados à planilha. |

---

## 4. Exercícios de validação

### 4(a) Caso da planilha `M5AH-VIb (0A)`

`ba_calc.py` refaz o caso a partir das entradas e compara com o xlsx (`data_only`):
**175 células conferidas; 171 iguais (erro relativo < 10⁻⁶); 4 diferentes**. As 4 são `E158`, `F158`, `E160`, `F160`, o erro de referência da planilha descrito em 1.4(i). O JSON registra o valor da planilha (0) e o corrigido.
Para bater ω e As do fuste, foi preciso reproduzir o efeito ROUNDUP = ROUNDDOWN + 0,01 do Excel. No modo `corrigido` (sem esse efeito) mudam D158, D160, D176, D178 e F158/F160.

Peso de aço e custo (`G26`, `H30`) dependem da tabela de detalhamento `BE7:BE32` e não foram recalculados (marcados `NAO_RECALCULADO`).

```json
{
 "id": "planilha-BLOCO_ANCORADO-M5AH-VIb-0A",
 "fonte": "2.0/referencia/BLOCO ANCORADO.xlsx, aba 'M5AH-VIb (0A)'",
 "entrada": {
  "rocha": "VIb",
  "gamma_r_kgf_m3": 2000,
  "sigma_r_kgf_cm2": 8,
  "tau_ar_kgf_m2": 18000,
  "tau_br_kgf_m2": 3000,
  "phi_graus_nao_usado": 38,
  "gamma_c_kgf_m3": 2500,
  "fck_kgf_cm2": 250,
  "fck_nata_kgf_cm2": 150,
  "fyk_kgf_cm2": 5000,
  "cob_m": 0.05,
  "FS_carreg": 1.1,
  "gamma_s": 1.15,
  "gamma_c": 1.4,
  "FS_chumb": 1.75,
  "fator_aco_chumb": 0.9,
  "A_m": 2.4,
  "a_m": 0.8,
  "Gmin_m": 0.3,
  "Gmax_m": 1.8,
  "Lf_min_m": 1.2,
  "Lf_max_m": 2.3,
  "La_m": 0.8,
  "Lb_m": 4.55,
  "D_furo_m": 0.1,
  "phi_chumbador_m": 0.025,
  "n_furos": 8,
  "L1_m": "A-0.30 = 2.10",
  "sec_beta_real": 1.061,
  "phi_fuste_mm": 16,
  "phi_estribo_fuste_mm": 8,
  "s_estribo_cm": 15,
  "phi_bloco_mm": 16,
  "barras_extra_face_sup": 11,
  "phi_cis_bloco_mm": 10,
  "compressao": {
   "hip": [
    "C3 1I",
    "A4 1",
    "A4 11I",
    "A4 11II"
   ],
   "C_kgf": [
    78156,
    68776,
    63246,
    38807
   ],
   "HCT_kgf": [
    4247,
    7147,
    7304,
    12193
   ],
   "HCL_kgf": [
    2813,
    5818,
    10131,
    10093
   ]
  },
  "tracao": {
   "hip": [
    "C5 1R",
    "A5 1R",
    "A5 11HR",
    "A5 11HRI"
   ],
   "T_kgf": [
    66960,
    61834,
    51033,
    24021
   ],
   "HTT_kgf": [
    3013,
    5036,
    7149,
    9767
   ],
   "HTL_kgf": [
    3583,
    7335,
    11517,
    9749
   ]
  }
 },
 "esperado": {
  "pesos_kgf": {
   "PfM_peso_max_concreto": 18080.0,
   "PP_peso_min_concreto": 13920.0,
   "PS_peso_terra_sobre_bloco": 23552.0
  },
  "sum_x2_m2": 6.615,
  "arrancamento": {
   "Td_kgf": [
    73656.0,
    68017.4,
    56136.3,
    26423.1
   ],
   "Mlong_kgf_m": [
    19312.37,
    39535.65,
    62076.63,
    52547.11
   ],
   "Mtrans_kgf_m": [
    16240.07,
    27144.04,
    38533.11,
    52644.13
   ],
   "Nt_max_por_furo_kgf": [
    13110.24444,
    17346.25278,
    21246.8375,
    18259.90972
   ]
  },
  "aco_chumbador": {
   "As_calc_cm2": [
    5.098428395,
    6.745764969,
    8.262659028,
    7.101076003
   ],
   "n_barras_por_furo_adot": 2.0,
   "As_adot_cm2": 9.817477042,
   "FS_fchumb": [
    1.925588884,
    1.45535415,
    1.18817405,
    1.382533723
   ]
  },
  "compressao_rocha": {
   "N_kgf": [
    127603.6,
    117285.6,
    111202.6,
    84319.7
   ],
   "sigma_max_kgf_cm2": [
    3.866963542,
    5.069253038,
    6.009361545,
    6.677492188
   ],
   "FS_sigma_r": [
    2.068806678,
    1.578141777,
    1.331256231,
    1.198054565
   ],
   "FS_7p8": [
    2.017086511,
    1.538688233,
    1.297974825,
    1.168103201
   ]
  },
  "aderencia_nata_rocha": {
   "ll_min_cm": [
    231.8400232,
    306.7490971,
    375.7265792,
    322.9060992
   ],
   "FS": [
    1.96256019,
    1.48329695,
    1.210986992,
    1.40907837
   ]
  },
  "cone_individual": {
   "lc_min_cm": [
    144.25641,
    165.9329219,
    183.6440549,
    170.2468316
   ],
   "FS": [
    3.154105943,
    2.742071885,
    2.477619002,
    2.672590119
   ]
  },
  "cone_grupo": {
   "SL_cm2": 1112361.25,
   "Fr_kgf": 333708.375,
   "Fru_kgf": 41713.54687,
   "FS": [
    3.18175203,
    2.404758388,
    1.963282624,
    2.284433358
   ]
  },
  "tensao_combinada_aco": {
   "sigma_kgf_cm2": [
    937.8173191,
    866.0244341,
    714.7495706,
    336.4293581
   ],
   "tau_kgf_cm2": [
    71.34627456,
    129.0714314,
    189.8523053,
    221.6866387
   ],
   "sigma1_kgf_cm2": [
    943.2140695,
    884.8518064,
    762.0482771,
    446.4971687
   ],
   "FS": [
    2.726240686,
    2.906055627,
    3.374364392,
    5.759115067
   ]
  },
  "ancoragem_chumbador": {
   "lb_bloco_cm": 94.17126371,
   "lb_nec_bloco_cm": 60,
   "lb_nata_cm": 132.3785332,
   "lb_nec_nata_cm": 115
  },
  "fuste_cisalhamento": {
   "Vd_kgf": [
    5603.523301,
    10137.24652,
    14910.96519,
    17411.22789
   ],
   "VRd2_kgf": 260357.1429,
   "Vsw_kgf": 19682.6087,
   "Vc_kgf": 46169.35056,
   "FS_VRd2": [
    46.46311417,
    25.68322102,
    17.46078403,
    14.95340504
   ],
   "FS_VRd3": [
    11.75188461,
    6.496040039,
    4.41634451,
    3.782154807
   ]
  },
  "fuste_flexao": {
   "lambda": 35.50704156,
   "Md_comp_kgf_m": [
    30264.55764,
    48550.16149,
    63136.294,
    77406.48538
   ],
   "nu_comp": [
    0.08850017647,
    0.07787870588,
    0.07161679412,
    0.04394322059
   ],
   "mu_comp": [
    0.03894336461,
    0.06247263427,
    0.08124155478,
    0.0996039334
   ],
   "omega_comp_x1.15": [
    0.0118274182,
    0.04843948824,
    0,
    0
   ],
   "As_comp_cm2": [
    2.642583152,
    10.82276566,
    0,
    0
   ],
   "omega_comp_corrigido_E_F": [
    0.1289240507,
    0.1909652963
   ],
   "Md_trac_kgf_m": [
    28042.23442,
    46890.67742,
    67549.90059,
    67780.91328
   ],
   "nu_trac": [
    0.07582235294,
    0.07001791176,
    0.05778736765,
    0.02720025
   ],
   "mu_trac": [
    0.03608375752,
    0.06033726874,
    0.08692082796,
    0.08721808694
   ],
   "omega_trac_x1.15": [
    0.1723803752,
    0.2070411971,
    0.2868288499,
    0.2466016
   ],
   "As_trac_cm2": [
    38.51470098,
    46.25891889,
    64.08576018,
    55.09784319
   ],
   "As_min_cm2": 25.6,
   "n_barras_N1": 32
  },
  "bloco": {
   "d_cm": 72.6,
   "Md_min_kgf_m": 55708.80935,
   "Md_sup_kgf_m": [
    45426.997,
    60104.76588,
    73620.29194,
    63270.58719
   ],
   "As_sup_cm2": [
    22.06099544,
    23.80181844,
    29.15404123,
    25.05550112
   ],
   "n_barras_sup_N3": 26.0,
   "Fr_inf_kgf": [
    111456.0,
    146016.0,
    173088.0,
    192384.0
   ],
   "Md_inf_kgf_m": [
    73560.96,
    96370.56,
    114238.08,
    126973.44
   ],
   "As_inf_cm2": [
    29.13054545,
    38.16327273,
    45.23890909,
    50.28218182
   ],
   "n_barras_inf_N3": 26.0,
   "As_min_cm2": 28.8
  },
  "quantitativos": {
   "concreto_m3": 6.752,
   "escavacao_m3": 14.688,
   "reaterro_m3": 8.96,
   "perfuracao_m": 36.4,
   "formas_m2": 16.64,
   "comprimento_chumbador_cm": 550.0,
   "aco_kg_media_tabela_NAO_RECALCULADO": 1099.615385,
   "custo_total_NAO_RECALCULADO": 33463.12923
  }
 },
 "tolerancia": {
  "relativa": 1e-06,
  "obs": "listas por hipotese na ordem [1,2,3,4]; omega/As de compressao das hipoteses 3 e 4 = 0 na planilha por erro de referencia (E158/F158 apontam O344/P344); valores corretos em omega_comp_corrigido_E_F; interpolacao do abaco reproduz o arredondamento do Excel (ROUNDUP = ROUNDDOWN+0,01)"
 }
}
```

### 4(b) Exemplos dos livros

**Não há exemplo numérico resolvido de bloco ancorado nos livros fornecidos.**
Os exercícios abaixo são **derivados**: aplicam as fórmulas do livro de 2004 (eq. 7.45, 7.59–7.63 e o cone de 30° da p. 186) aos dados do caso M5AH, hipótese A5 11HR (a crítica). Servem para validar um motor "livro". A identidade com a planilha está conferida em dois pontos: Nmax = 21 246,8375 (eq. 7.45) e lbB com τ = 1,8 kgf/cm² = 375,727 cm (= `E117`). Gerados por `ba_livro.py`; tolerância relativa 10⁻⁶.

```json
[
 {
  "id": "livro2004-7.45-reacao-chumbadores-M5AH-A5_11HR",
  "fonte": "Fund. Torres LT (2004) eq. 7.45, p.181 PDF (159 do livro) - DERIVADO, dados da planilha",
  "entrada": {
   "T_kgf": 51033,
   "HTT_kgf": 7149,
   "HTL_kgf": 11517,
   "coef_carga": 1.1,
   "A_m": 2.4,
   "a_m": 0.8,
   "La_m": 0.8,
   "Gmin_m": 0.3,
   "Lfmin_m": 1.2,
   "Gmax_m": 1.8,
   "Lfmax_m": 2.3,
   "gamma_c_kgf_m3": 2500,
   "n_chumbadores": 8,
   "coord_m": [
    [
     -1.05,
     1.05
    ],
    [
     0,
     1.05
    ],
    [
     1.05,
     1.05
    ],
    [
     1.05,
     0
    ],
    [
     1.05,
     -1.05
    ],
    [
     0,
     -1.05
    ],
    [
     -1.05,
     -1.05
    ],
    [
     -1.05,
     0
    ]
   ]
  },
  "esperado": {
   "P_kgf": 42216.3,
   "Mx_kgf_m": 62076.63,
   "My_kgf_m": 38533.11,
   "sum_x2_m2": 6.615,
   "Ni_kgf": [
    9014.104167,
    15130.47083,
    21246.8375,
    11393.40417,
    1539.970833,
    -4576.395833,
    -10692.7625,
    -839.3291667
   ],
   "Nmax_kgf": 21246.8375
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "Nmax deve coincidir com a planilha R48/E90 = 21246.8375"
 },
 {
  "id": "livro2004-7.59-aco-chumbador",
  "fonte": "eq. 7.59/7.60, p.184 PDF - DERIVADO",
  "entrada": {
   "phi_cm": 2.5,
   "barras_por_furo": 2,
   "fyd_kgf_cm2": 4347.826087,
   "Nat_kgf": 21246.8375
  },
  "esperado": {
   "As_cm2": 9.817477042,
   "Nu_kgf": 42684.68279,
   "gamma_f_disponivel": 2.00898994
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "planilha usa fyd,chumb = fyk/1,75*0,9 = 2571,4 -> FS 1,188; livro (fyd=fyk/1,15) -> 2,009"
 },
 {
  "id": "livro2004-7.61-7.62-aderencia-aco-nata",
  "fonte": "eq. 7.61/7.62, p.184 PDF; tau_bu = fbd NBR 6118 com fck nata 15 MPa - DERIVADO",
  "entrada": {
   "phi_cm": 2.5,
   "fyd_kgf_cm2": 4347.826087,
   "fck_nata_kgf_cm2": 150,
   "eta1": 2.25,
   "eta2": 1,
   "eta3": 1,
   "gamma_c": 1.4,
   "Nat_kgf": 21246.8375,
   "Nk_kgf": 42684.68279
  },
  "esperado": {
   "tau_bu_kgf_cm2": 20.52743174,
   "lb1_cm": 132.3785332,
   "lb_cm": 65.89307921,
   "FS_comprimento_Lb455": 6.90512578
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "planilha R95 = 132,38 (= lb1), R99 = 115 (usa As,calc/As,ef com fyd,chumb e arredonda a 5 cm)"
 },
 {
  "id": "livro2004-7.63-nata-rocha-planilha_VIb_tau_ar_1.8",
  "fonte": "eq. 7.63, p.186 PDF (164 do livro) - DERIVADO, gamma_f = 1",
  "entrada": {
   "phiB_cm": 10.0,
   "tau_RA_kgf_cm2": 1.8,
   "Nat_kgf": 21246.8375,
   "gamma_f": 1.0
  },
  "esperado": {
   "lbB_cm": 375.7265792,
   "FS_comprimento_Lb455": 1.210986992
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "com tau=1,8 deve reproduzir planilha E117 = 375,727 e E119 = 1,2110"
 },
 {
  "id": "livro2004-7.63-nata-rocha-livro_alterada_0.15MPa",
  "fonte": "eq. 7.63, p.186 PDF (164 do livro) - DERIVADO, gamma_f = 1",
  "entrada": {
   "phiB_cm": 10.0,
   "tau_RA_kgf_cm2": 1.5295743,
   "Nat_kgf": 21246.8375,
   "gamma_f": 1.0
  },
  "esperado": {
   "lbB_cm": 442.1542926,
   "FS_comprimento_Lb455": 1.029052545
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "com tau=1,8 deve reproduzir planilha E117 = 375,727 e E119 = 1,2110"
 },
 {
  "id": "livro2004-7.63-nata-rocha-livro_semi_alterada_0.38MPa",
  "fonte": "eq. 7.63, p.186 PDF (164 do livro) - DERIVADO, gamma_f = 1",
  "entrada": {
   "phiB_cm": 10.0,
   "tau_RA_kgf_cm2": 3.87492156,
   "Nat_kgf": 21246.8375,
   "gamma_f": 1.0
  },
  "esperado": {
   "lbB_cm": 174.5345892,
   "FS_comprimento_Lb455": 2.606933113
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "com tau=1,8 deve reproduzir planilha E117 = 375,727 e E119 = 1,2110"
 },
 {
  "id": "livro2004-7.63-nata-rocha-livro_sa_0.60MPa",
  "fonte": "eq. 7.63, p.186 PDF (164 do livro) - DERIVADO, gamma_f = 1",
  "entrada": {
   "phiB_cm": 10.0,
   "tau_RA_kgf_cm2": 6.1182972,
   "Nat_kgf": 21246.8375,
   "gamma_f": 1.0
  },
  "esperado": {
   "lbB_cm": 110.5385732,
   "FS_comprimento_Lb455": 4.116210179
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "com tau=1,8 deve reproduzir planilha E117 = 375,727 e E119 = 1,2110"
 },
 {
  "id": "livro2004-cone30-planilha_VIb_tau_br_0.3",
  "fonte": "texto p.186 PDF: cone com geratriz a ~30 graus do eixo, tau 0,10-0,25 MPa (sem formula explicita) - DERIVADO",
  "entrada": {
   "Lb_cm": 455,
   "tau_kgf_cm2": 0.3,
   "semiangulo_graus": 30,
   "Nat_kgf": 21246.8375
  },
  "esperado": {
   "area_lateral_cm2": 433592.1461,
   "R_cone_kgf": 130077.6438,
   "FS_forca": 6.122212015,
   "lc_min_cm": 183.8896194,
   "FS_comprimento": 2.474310412
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "planilha usa 2,1 no lugar de pi*tan30/cos30 = 2,0944: com tau=0,3 a planilha da lc=183,644 (E124)"
 },
 {
  "id": "livro2004-cone30-livro_min_0.10MPa",
  "fonte": "texto p.186 PDF: cone com geratriz a ~30 graus do eixo, tau 0,10-0,25 MPa (sem formula explicita) - DERIVADO",
  "entrada": {
   "Lb_cm": 455,
   "tau_kgf_cm2": 1.0197162,
   "semiangulo_graus": 30,
   "Nat_kgf": 21246.8375
  },
  "esperado": {
   "area_lateral_cm2": 433592.1461,
   "R_cone_kgf": 442140.9355,
   "FS_forca": 20.80972924,
   "lc_min_cm": 99.74202517,
   "FS_comprimento": 4.561768214
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "planilha usa 2,1 no lugar de pi*tan30/cos30 = 2,0944: com tau=0,3 a planilha da lc=183,644 (E124)"
 },
 {
  "id": "livro2004-cone30-livro_max_0.25MPa",
  "fonte": "texto p.186 PDF: cone com geratriz a ~30 graus do eixo, tau 0,10-0,25 MPa (sem formula explicita) - DERIVADO",
  "entrada": {
   "Lb_cm": 455,
   "tau_kgf_cm2": 2.5492905,
   "semiangulo_graus": 30,
   "Nat_kgf": 21246.8375
  },
  "esperado": {
   "area_lateral_cm2": 433592.1461,
   "R_cone_kgf": 1105352.339,
   "FS_forca": 52.0243231,
   "lc_min_cm": 63.08239559,
   "FS_comprimento": 7.212788857
  },
  "tolerancia": {
   "relativa": 1e-06
  },
  "obs": "planilha usa 2,1 no lugar de pi*tan30/cos30 = 2,0944: com tau=0,3 a planilha da lc=183,644 (E124)"
 }
]
```

Resumo dos derivados (hip. A5 11HR, Nat = 21 246,8 kgf, Lb = 455 cm):

| Verificação | Planilha | Livro |
|---|---|---|
| Aço | FS 1,188 (fyd,chumb 2571) | γf disponível 2,009 (fyd 4348) |
| Aço × nata | lb,nec 115 cm | lb 65,9 cm (FS 6,9) |
| Nata × rocha | τ 0,18 MPa → lbB 375,7 cm, FS 1,211 | 0,15 MPa → 442,2 (FS 1,029); 0,38 → 174,5 (2,607); 0,60 → 110,5 (4,116) |
| Cone 30° | τ 0,029 MPa → FS_L 2,47 / FS_força 6,1 | 0,10 MPa → FS_L 4,56 / FS_força 20,8; 0,25 MPa → 7,21 / 52,0 |

Nota: com a mesma τ, a planilha usa 2,1 no lugar de 2,0944 → lc = 183,644 contra 183,890 cm (0,13 %).

---

## Resumo

- A planilha calcula o bloco como **bloco sobre "estacas" (chumbadores)**: a reação por furo (Ni = P/n ± M·x/Σx²) é idêntica à eq. 7.45 do livro de 2004 (p. 181). Nt,máx do caso = 21 246,8 kgf (A5 11HR).
- **Compressão**: σmax = N/A² + 6(Ml+Mt)/A³ ≤ σr (8 kgf/cm² para VIb). O livro não traz essa verificação para o bloco ancorado; ela vem do bloco comum (que ainda exige σmin > 0).
- **Arrancamento**, quatro verificações:
  - aço do chumbador (fyd,chumb = fyk/1,75·0,9);
  - aderência nata × rocha (ll = Nt/(π·φfuro·τar), igual à eq. 7.63 com γf = 1);
  - cone individual de 30° (área 2,1·L²);
  - cone do grupo (fórmula própria, sem correspondência no livro).
  
  Mais a tensão combinada no aço e a ancoragem do chumbador no bloco e na nata.
- **Estrutural**: fuste pelo mesmo Ábaco 3.8 da sapata (ω×1,15); base pelas faces superior e inferior com z = 0,8d; cisalhamento pelo modelo I da NBR 6118.
- **Reprodução**: refiz o caso em Python (175 células); bate em tudo, exceto o erro de referência E158/F158 da planilha. Foi preciso imitar o arredondamento do Excel no ábaco.
- **Problemas encontrados na planilha**:
  - FS mínimos de `PARÂMETROS` não são aplicados; o caso real tem ll,min = 1,211 < 1,25;
  - `S99` compara texto com número (sempre OK);
  - E158/F158 apontam células vazias;
  - Md,mín usa La³;
  - 1,1 aplicado duas vezes na base do bloco;
  - cisalhamento do bloco usa d = A − cob;
  - γ da rocha usado como γ do solo no PS;
  - VIc sem parâmetros; RQD e φ não usados.
- **Parâmetros de rocha**: τar segue o livro "Dimensionamento e Execução" (p. 62). τbr é 2 a 8 vezes menor que os valores do livro de 2004.
- **FS sobre comprimento**: em ll e lc o FS é calculado sobre o comprimento, não sobre a força.
- **Exemplos**: os livros não têm exemplo numérico de bloco ancorado. Os exercícios de 4(b) são derivados (fórmulas do livro aplicadas ao caso real).
- **Mapeamento para o programa**: os campos de rocha da tipificação (γt, σr, τar, τbr, Φ) já correspondem 1:1 a `PARÂMETROS`.

## 5. Dúvidas que só a engenheira decide

1. **FS mínimos**: os valores de `PARÂMETROS!G2:G7` (1,0 / 1,0 / 1,25 / 1,25 / 1,25 / 1,25) devem virar critério de aprovação? No caso real a aderência nata × rocha da A5 11HR dá **1,211 < 1,25**. O caso está reprovado ou o limite não vale?
2. **FS sobre comprimento × sobre força** (ll,min e lc,min): para o cone, FS_L = 2,48 equivale a FS_força = 6,1. Qual usar?
3. **Fator do aço do chumbador**: manter fyd,chumb = fyk/1,75·0,9 (com Nt já ×1,1), ou seguir o livro (fyd = fyk/1,15 e γf)? Qual γf?
4. **τar e τbr**: a planilha segue o DE p. 62 para τar (≈ 0,40 / 0,18 MPa). Para τbr usa 0,049 / 0,029 MPa, contra 0,10–0,25 MPa no livro 2004 e 0,10 / 0,05 MPa (rocha/rocha) no DE. Os valores da planilha são de projeto (já minorados)?
5. **Classe VIc** não tem γr, σr, τar, τbr. Quais valores? Ou o bloco ancorado não se aplica a rocha fraturada (o livro 2004 diz "rochas sãs, pouco fraturadas")?
6. **φ da rocha** (45/38/38), que o programa já pede como "ângulo de arrancamento", não é usado: o cone é fixo em 30°. Deve definir a abertura do cone?
7. **Cone do grupo**: confirmar a fórmula SL = 4·1,15·Lb·(L1 + 0,25·Lb) + 2,1·Lb² (o 0,25 não sai da geometria a 30°, que dá 0,577). Comparar Fr/n com Nt,máx ou Fr com ΣNᵢ (ou T·1,1 − PP)?
8. **Peso de terra na compressão**: PS usa γ da rocha (`PARÂMETROS` linha γr) como "γsolo". O certo é o γ do solo que cobre o bloco?
9. **Compressão**: manter σmax ≤ σr de bloco comum (sem σmin) ou seguir o livro (chumbadores como estacas, Ni de compressão)? E a coluna 7,8 = 6·1,3 kgf/cm², o que é e deve ser verificada?
10. **Excentricidades**: incluir N·e e PF·e do fuste inclinado nos momentos (livro 7.36/7.37), como o fuste já faz no Md?
11. **Deslizamento**: o livro manda verificar (atrito na compressão, chumbadores na tração); a planilha não verifica. Incluir? Com qual coeficiente de atrito?
12. **Tensão combinada no aço**: usar Nt do furo mais carregado em vez de T/n médio? Combinar H da tração com T, em vez de máx(HT, HC)?
13. **Aço × nata**: a checagem `S99` compara texto com número (sempre "OK"). Confirmar que é lb,nec (115 cm) ≤ Lb (455 cm). Qual redução vale: As,calc/As,ef ou Nat/Nk do livro?
14. **Bloco, face superior**: o 1,1 aplicado duas vezes (Nt já majorado) é intencional? Md,mín com La³ (em vez de La²) é intencional? E as **11 barras extras fixas** (`J206`)?
15. **Cisalhamento do bloco** com d = A − cob (2,35 m) e Vd só da compressão: é o desejado?
16. **Fuste**: corrigir `E158`/`F158` (→ T344/Z344)? O programa deve repetir a interpolação "sem μ" do Excel ou interpolar corretamente? O fator 1,15 sobre ω (`G158`) é intencional? (Pergunta já pode estar resolvida no fuste da sapata, que usa o mesmo ábaco.)
17. **Mastro de estaiada** (T = 0): além do "fendilhamento/topo" (0,3·C), há outra verificação específica? Hoje com T = 0 o arrancamento roda com −PP/n e a ancoragem do topo dá #DIV/0!.
18. **Padrões de furação** fixos (4/8/12/16/20 em L1 = A − 0,30): o programa deve permitir furação livre?
