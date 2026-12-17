# 04 — Fundação VIGA L (ancoragem de estai) — planilha × livros × programa

Análise só de leitura (nada foi alterado no repositório). Data: 17/12/2026.

Fontes usadas:
- Planilha `2.0/referencia/VIGA L.xlsm`, lida com openpyxl (fórmulas e valores gravados). VBA não foi lido.
- Scripts de conferência (pasta `analise/04-viga-l/` do scratchpad): `viga_l.py` (refaz as abas de caso), `livros.py` (refaz os exemplos dos livros), `sens.py` (sensibilidades citadas nas seções 3 e 5). JSON completos: `exercicios_planilha.json` e `exercicios_livros.json`.
- Livros (PDF = página do arquivo, não a página impressa):
  - [LT-DE] *Fundações para Linhas de Transmissão – Dimensionamento e Execução*
  - [LT-2004] *Fundações de Torres de Linhas de Transmissão* (2004)
  - [TRAÇÃO-2005] *Capacidade de Carga de Fundações à Esforços de Tração* (2005)
  - Alonso, *Exercícios de Fundações* (2ª ed.); NBR 6118:2023; Velloso; Pfeil.

Observação sobre as páginas indicadas na tarefa: em [LT-DE] as páginas 139–149 são o ensaio de campo de arrancamento de estai, só com fotos e procedimento; 273 é especificação de acabamento; 308–345 são o relatório fotográfico e os anexos. Nenhuma tem fórmula. As fórmulas estão em PDF p.67–98 (Grenoble), p.104–114 (Meyerhof-Adams) e p.350–363 (tabelas do Anexo X). Em [TRAÇÃO-2005] as páginas 9–17 são índices e introdução. O método está em PDF p.27–34 e no apêndice B, p.115–117. Pfeil p.319 trata de sapata de ponte (escorregamento e punção), não de viga L de estai: não se aplica.

---

## 1. Mapa da planilha

### 1.1 Abas

| Aba | O que é |
|---|---|
| `SOLO` | Tabela de solos I, II, III, IV, V e IV-S (linhas 2–7: NSPT, γ kgf/m³, φ°, cu kgf/m², σadm kgf/cm², τcs kgf/cm²). FS de referência L2:L7: FSarr 1,35; FScomp 1,5; FSest 1,2; FSemb 1; FScp/c 1; FSplaca 1. Custos N2:Q8 (aço 11/kg; concreto 1000/m³; perfuração 280; escavação 170; reaterro 215; solo-cimento 350). Listas X1:AA2 (Coesivo / Não coesivo / Submerso; Sim/Não; Rankine / Tensão admissível). N11:Q14 "Momento máximo aba horizontal" está quebrado (`#REF!`). |
| `TEMPLATE` | Versão **antiga**, uma coluna (um solo: torre "ESEL", solo V submerso). O arrancamento tem 3 opções: coesivo α=−φ/4, não coesivo α=−φ e submerso α=arctg 0,2. Muitas células com `#REF!` (tabelas P34:U36). |
| `M2EL (0Aa)`, `M2EL`, `M2EL (0Ab)` | **Casos preenchidos**, versão nova: torre M2EL, cinco solos por aba (colunas B–F e I–M). As cargas e a geometria da viga são as mesmas nas três abas. Mudam só H e a espessura de solo-cimento por solo. |
| `MACRO` | Mapa de exportação "campo → célula" para documentos (DOC. ATERRAMENTO, DOC. LOCAÇÃO ESTAI, DOC. MEMÓRIA, DOC. TIRANTE). Traz um bloco "PARÂMETROS CRIADOS DEPOIS (LUCAS)": xinf, volume de concreto, volume de solo-cimento, canaleta. Não calcula nada. A macro VBA que lê esse mapa serve à geração de documentos, não ao dimensionamento. |

Diferenças entre os casos (H em m / solo-cimento sc em m, solos I→V):

| Aba | H | sc |
|---|---|---|
| M2EL (0Aa) | 2,5 · 3,0 · 3,0 · 3,5 · 3,5 | 0 · 0 · 0,2 · 0,2 · 0,5 |
| M2EL | 2,0 · 2,5 · 2,3 · 2,5 · 3,0 | 0 · 0 · 0,2 · 0,2 · 0,2 |
| M2EL (0Ab) | 2,4 · 3,0 · 3,0 · 3,5 · 3,5 | 0 · 0 · 0,1 · 0,15 · 0,45 |

### 1.2 Entradas (abas de caso; células da `M2EL (0Aa)`, iguais nas outras)

**Concreto e aço:** B4 fck = 250 kgf/cm²; B5 fyk = 5000; B6 γconc = 2500 kgf/m³; B7 γaço = 7850; B8 γs = 1,15; B9 γc = 1,4; B10 cobrimento = 4 cm; B11 consumo 280; B12 a/c 0,6; B13/B14 slump 100/160.

**Cargas ("Cargas Dir. dos Pés (Local)"), em kgf:**
- E4 V = 9175, E5 HTT = 4700, E6 HLT = 4024: digitados, componentes da força no estai.
- E7 HRT = √(HTT² + HLT²) = 6187,3
- E8 Tr = √(V² + HTT² + HLT²) = 11066,3
- E9 coef. geotécnico = 1,1; E10 coef. estrutural = 1,1
- E11 "CRup" = 16000 (digitado); E12 "CEsc" = ROUND(Tr·1,1/1000; 1)·1000 = 12200.

  Na `MACRO` os rótulos estão trocados: CARGA_ESCOAMENTO_MÍN = 16000 e CARGA_RUPTURA_MÍN = 12200.

**Decomposição da carga:** não usa o ângulo. A planilha recebe V, HTT e HLT prontos e usa:
- V·1,1 no arrancamento;
- HRT·1,1 no empuxo lateral;
- Tr·1,1 na placa, na punção e na fretagem.

**Ângulo real do estai ("Cálculo ângulo real", O5:P12):** P6 A = 20100, P7 B = 10969, P8 C = 9898, P9 X = 2175 (mm, "Dist_MC_MA").
- β = P10 = DEGREES(ASIN(√(C² + (B−X)²) / √(A² + (B−X)² + C²))) = 33,374° (ângulo com a vertical)
- Sec,long = ATAN(C/(B−X)) = 48,38°; Sec,trans = 41,62°

β (I26) só entra na geometria (haste, locação, escavação). Pelas cargas, acos(V/Tr) = 33,99°, não 33,37°.

**Viga L (H5):** I7 a = 0,5 (aba vertical); I8 b = 0,5 (aba horizontal); I9 l = 1,2 (comprimento); I10 c = 0,15 (espessura das abas); I11 d = 0,4 (comprimento da mísula triangular central, onde passa a barra).
- I12:M12 H por solo; I16:M16 solo-cimento sc.
- Dimensões externas: I13 A = a + sc; I14 B = b + sc; I15 L = l + 2·sc.
- I25 G = 0,8 (trecho da haste); I26 β; I27 canaleta = 0,2.

**Placa de ancoragem (O15):** P16 L_placa = 20 cm; P17 e = 1,587 cm; P18 y = 6 cm (locação horizontal da barra); P19 = 100·a/2 − xinf = 15; P20 xinf = 10; P21 xsup = 100·a/2·tanβ; P22 d = 100·a − y; P23 dinc = d/cosβ; B118 altura adotada no concreto = 25 cm (no TEMPLATE, 35).

**Solo (A16:F26):**
- B17:F17 tipo I–V
- B18 categoria Grenoble digitada: I–IV "Categoria 2", V "Categoria 1"
- B19 "Arenoso" em todos; B20 NA = "Não"
- B21 γsc = 1800
- B22:F26 γ, φ, cu, σadm, τcs: XLOOKUP na aba SOLO. Solo I: 1700/34/0/4; II: 1500/31/0/3; III: 1300/28/0/2; IV: 1100/25/0/1; V: 1000/22/0/0,6.

### 1.3 Volumes e pesos (H17:M24)

- Vconc (I17) = (c·a + (b−c)·c)·l + ((a−c)(b−c)/2)·d = 0,1775 m³ (seção L mais a mísula)
- Vsc (I18) = 0 se sc = 0; senão A·B·L − Vconc
- Vsolo (I19) = H·L·B − (Vsc + Vconc)
- Pf (I20) = Vconc·(γconc − 1000 se NA = "sim"); Psc (I21) = Vsc·1800; PS (I22) = Vsolo·γ
- D (I23) = H − c se sc = 0; senão H − A/2
- Dc (I24) = 5·[2(B+L)/8] (categoria 1) ou 5·[2(B+L)/(2π)] (categoria 2)
- Condição (I28) = "D > Dc" / "D = Dc" / "D < Dc"

### 1.4 Arrancamento — "Grenoble" (linhas 36–85), por solo

A viga L é tratada como **placa retangular** (modelo de placa de Grenoble), com perímetro pb = 2(B+L) da viga com solo-cimento. Não há fuste: a haste é uma barra fina. As fórmulas comuns (com μ = −45° + φ/2 + α):
- sen n = senφ·senμ
- f/H = tg(45° + φ/2)·(cos n − senφ cos μ)/(cos n + senφ cos μ)
- Mc = [−tgα/tgφ + (f/H)cosφ(1 + tgα/tgφ)]·(1 − ½ tgα·D/R)
- Mq = Mc·tgφ + (1 − ½ tgα·D/R)·tgα
- (Mφ+Mγ) = senφ·cos(φ+2α)/(2cos²α)·(1 − ⅓ tgα·D/R)

| Ramo | Células | Condição | α | R | Qft |
|---|---|---|---|---|---|
| a) Cat. 1, D ≤ Dc | B41:F53 | cat 1 e D ≤ Dc | π/16 = 11,25° | pb/8 | pb·D·(c·Mc + γ·D·(Mφ+Mγ) + q0·Mq) + Pf + Psc + PS |
| a) Cat. 1, D > Dc | I41:M53 | cat 1 e D > Dc | 11,25° | pb/8, **com D/R** | pb·Dc·(c·Mc + γ·Dc·(Mφ+Mγ) + (q0 + γ(D−Dc))·Mq) + Pf + Psc + PS |
| b) Cat. 2, D < Dc, argiloso | B57:F69 | cat 2, D < Dc, "argiloso" | −φ/4 | pb/(2π) | igual ao ramo a) |
| b) Cat. 2, D < Dc, arenoso | B72:F84 | cat 2, D < Dc, "arenoso" | −φ | pb/(2π) | pb·D·γ·D·(Mφ+Mγ)\|α=−φ + Pf + Psc + PS |
| b) Cat. 2, D > Dc | I57:M62 | cat 2 e D > Dc | — | — | (B·L)·Mφ·(γ·D·tgφ + c) + **Pf apenas**, com Mφ = 12π/(1 + 6tgφ(π/4 − 2/π)) − 1,6 (placa circular, Rf/R = 0) |

- Para α = −φ, (Mφ+Mγ) vale ½tgφ·(1 + ⅓tgφ·D/R), igual ao Mγ do livro.
- q0 (B47, B63) = 0 em todos os casos; C38 "Com sobrecarga?" = "Não".
- Td = V·1,1 = 10092,5 kgf (B51 e equivalentes). FS = Qft/Td.
- B30 (fórmula matricial) escolhe o ramo na ordem: cat1 D≤Dc → cat1 D>Dc → cat2 argiloso D<Dc → cat2 arenoso D<Dc → cat2 D>Dc. **Categoria 2 com D = Dc não tem ramo** (o IFS dá #N/D).
- As abas de caso **não comparam o FS com nenhum mínimo**: não há célula nem formatação condicional para isso. O FSarr = 1,35 da aba SOLO só aparece no TEMPLATE (C42).

### 1.5 Empuxo lateral (linhas 88–109)

**Método a) Rankine (B92 = SOLO!AA1), o adotado (B90 = "Rankine"):**
- HRT_d = HRT·1,1 = 6806,0 kgf
- σp1 = γ·D·Kp + 2c√Kp; σp2 = γ·H·Kp + 2c√Kp, com Kp = tg²(45° + φ/2)
- σp = (σp1 + σp2)/2; Fp = σp·L·A (face vertical L × A)
- FS = Fp/HRT_d

**Método b) Tensão admissível:** σ = HRT_d/(A·L) [kgf/cm²]; FS = σadm/σ.

B31 mostra o método b se B90 = B103, senão o a). Nos casos, mostra Rankine.

### 1.6 Estrutural (iguais para os 5 solos, salvo a flexão da aba horizontal)

| Verificação | Células | Fórmula | 0Aa |
|---|---|---|---|
| 3 – Embutimento da chapa (punção) | B113:B119 | Trd = Tr·1,1; τRd2 = (1 − fck[MPa]/250)·(fck/γc)·0,27; u = 4·L_placa; h_nec = Trd/(τRd2·u); FSemb = h_adot/h_nec | h_nec 3,51 cm; FSemb 7,13 |
| 4 – Pressão de contato placa/concreto | B123:B125 | σ = Trd/L_placa²; FS = (fck/γc)/σ | σ 30,4 kgf/cm²; FS 5,87 |
| 5 – Espessura da placa | B130:B134 | M = σ·(L/2)·(L/4); W = L·e²/6; σatu = M/W; σres = 0,9·fyk/γs; FS = σres/σatu | FS 21,59 |
| Flexão longitudinal, aba horizontal (V) | B141:I170 | p = 1,1·V/(l·a) − 0,9·(γconc·c + γ·(H−c)); M = a·((l/2 − d/2)²/2)·p; x = 1,25d(1 − √(1 − M/(0,425·bw·d²·fcd))); As = M/((d − 0,4x)·fyd); As,mín = 0,15%·b·h | As 1,22–1,37 cm²; As,mín 1,125 |
| Flexão longitudinal, aba vertical (HRT) | B176:I196 | p = 1,1·HRT/(l·a); M = b·((l/2 − d/2)²/2)·p; mesmo dimensionamento (bw = a) | As 1,092 |
| Flexão transversal, aba horizontal | B212:H232 | p = 1,1·V/(l·b); M = p·(b − c)²/2; bw = l | As 2,275 |
| Flexão transversal, aba vertical | B251:H271 | p = 1,1·HRT/(l·a); M = p·(a − c)²/2 | As 1,549 |
| As,t mín | B226, B265 | 0,6·(fck/10)^(2/3)·10/(fyk/10) | 0,1026 |
| Fretagem | B287:B293 | Fr = 0,3·Trd·(1 − L_placa/(100·d)); As = Fr/fyd; espiral D 20 cm, n = 10 | As 0,42 cm² |
| Alça de içamento | B300:K309 | Pd = Pf·1,4; F = Pd/4·3; As = F/fyd; ancoragem lb (gancho) | As 0,107 |

O domínio é testado (x23 = 0,259d, x34 = 0,628d). Há colunas de "armadura dupla" (L141 e seguintes) que não governam: dão valores negativos.

### 1.7 Quantitativos

- **Tabela 1** (R5:W15): armaduras N1 a N6 (quantidade, comprimento, peso). Em 0Aa o total é 18 kg.
- **Tabela 2** (R18:V24): A, B, L e sc por solo.
- **Tabelas 3 a 7** (uma por solo), para inclinação do terreno X = 0°, 5°, …, 25°. Com z = Hmín − y/100 − (b/2)·tgX:
  - LHASTE = (z·tgβ + (a/2 − xinf)/100)·senX/sen(90° − β − X) + z/cosβ + G
  - G = (LHASTE − G)·senβ − xinf/100
  - F = (LHASTE − G + y/100/cosβ)·cosβ − A
  - H = Hmín + (G + b/2)·senX
  - Escavação = Hmín·B·L + ((b/2)² + (B − b/2)²)·senX/2·L + canaleta·[triângulo da vala da haste]
  - Reaterro = escavação − Vconc − Vsc
- **O25:P35** (só o solo I): concreto, escavação (prisma B·L·H), ferro, reaterro, solo-cimento, fôrmas, haste = média de LHASTE a 0° e 25°, custo = Σ quantidade × preço da aba SOLO, taxa de aço.

### 1.8 Resultados das abas de caso (todos refeitos em Python, ver 4a)

| Caso / solo | D (m) | Dc (m) | condição | ramo | Qft (kgf) | **FS arr.** | **FS lateral (Rankine)** | FS lat. (σadm) |
|---|---|---|---|---|---|---|---|---|
| 0Aa I | 2,35 | 2,706 | D<Dc | cat2 arenoso | 23968 | **2,375** | **1,285** | 3,53 |
| 0Aa II | 2,85 | 2,706 | D>Dc | cat2 D>Dc | 35796 | **3,547** | **1,208** | 2,64 |
| 0Aa III | 2,65 | 3,661 | D<Dc | cat2 arenoso | 23211 | **2,300** | **1,674** | 3,29 |
| 0Aa IV | 3,15 | 3,661 | D<Dc | cat2 arenoso | 24520 | **2,430** | **1,483** | 1,65 |
| 0Aa V | 3,00 | 4,000 | D<Dc | cat1 D≤Dc | 15595 | **1,545** | **2,309** | 1,94 |
| M2EL I | 1,85 | 2,706 | D<Dc | cat2 arenoso | 13982 | **1,385** | **1,020** | 3,53 |
| M2EL II | 2,35 | 2,706 | D<Dc | cat2 arenoso | 18249 | **1,808** | **1,002** | 2,64 |
| M2EL III | 1,95 | 3,661 | D<Dc | cat2 arenoso | 12764 | **1,265** | **1,259** | 3,29 |
| M2EL IV | 2,15 | 3,661 | D<Dc | cat2 arenoso | 11696 | **1,159** | **1,037** | 1,65 |
| M2EL V | 2,65 | 2,875 | D<Dc | cat1 D≤Dc | 7227 | **0,716** | **1,022** | 0,99 |
| 0Ab I | 2,25 | 2,706 | D<Dc | cat2 arenoso | 21684 | **2,149** | **1,232** | 3,53 |
| 0Ab II | 2,85 | 2,706 | D>Dc | cat2 D>Dc | 35796 | **3,547** | **1,208** | 2,64 |
| 0Ab III | 2,70 | 3,183 | D<Dc | cat2 arenoso | 21306 | **2,111** | **1,267** | 2,47 |
| 0Ab IV | 3,175 | 3,422 | D<Dc | cat2 arenoso | 23455 | **2,324** | **1,296** | 1,43 |
| 0Ab V | 3,025 | 3,812 | D<Dc | cat1 D≤Dc | 14336 | **1,420** | **2,102** | 1,76 |

Estrutural, igual nas três abas: FSemb 7,129; FScp/c 5,868; FSplaca 21,59; As transversais 2,275 e 1,549 cm²; fretagem 0,420 cm².

A aba `M2EL` tem arrancamento 0,72 no solo V e FS lateral ≈ 1,0 em quase todos os solos: parece uma tentativa anterior, não aprovada. A `TEMPLATE` (ESEL, solo V submerso) dá FS arrancamento 1,669, lateral 2,309, embutimento 8,16, contato 4,69 e placa 21,59.

---

## 2. O método dos livros

### 2.1 Arrancamento — Grenoble (Martin 1966; Biarez e Barraud 1968)

**Categorias** ([TRAÇÃO-2005] PDF p.28; [LT-DE] p.73):
- **Categoria 1:** solos fracos, argilosos, saturados, **φ ≤ 15°**.
- **Categoria 2:** arenosos, ou argilosos pouco saturados, **φ > 15°**.

**Coeficientes:** as mesmas expressões da seção 1.4 ([TRAÇÃO-2005] apêndice B, p.115–117, fórmulas B-1; [LT-DE] p.68–70, eq. 3.9–3.20). A Tabela B.1 ([TRAÇÃO-2005] p.117) dá α e Re:
- **Categoria 1, D ≤ Dc:** α = arctg 0,2; Re = B/2.
- **Categoria 1, D > Dc:** base com α = arctg 0,2; fuste com α = −φ/8.
- **Categoria 2, D ≤ Dc:** argila α = −φ/4, areia α = −φ; Re = 2B/π.
- **Categoria 2, D > Dc:** base pela fórmula de Mφ; fuste com α = −φ/8.

**Placas** ([LT-DE] p.72–79), o modelo que corresponde à viga L:
- **Categoria 1:** Dc = 5R. A ruptura nasce na aresta superior da base.
  - D < Dc: Qft = pb·D·(cMc + γD(Mφ+Mγ) + q0Mq) + P + Sb·γ·D (eq. 3.28)
  - D > Dc: Qft = pb·Dc·(cMc + γDc(Mφ+Mγ) + (q0 + γ(D−Dc))Mq) + P + Sb·γ·Dc (eq. 3.31). "Para D > Dc deve-se fazer D = Dc na relação D/R" (p.75).
  - α = tg⁻¹ 0,2 (p.74). No exemplo resolvido o livro usa α = π/16 = 11,25° (p.86).
- **Categoria 2, D < Dc:** eq. 3.33 com α = −φ/4. Para areia (c = 0), α = −φ e Qft = pb·D²·γ·Mγ + P + Sb·γ·D (eq. 3.34).
- **Categoria 2, D > Dc (ruptura localizada):**
  - Placa circular: Qft = Sb·Mφ·(γ·D·tgφ + c) + P, com Mφ = 12π/(1 + 6tgφ(π/4 − 2/π)) − 1,6 e Rf/R = 0 (eq. 3.35–3.36).
  - **Placa retangular ou quadrada: Mb = Mφ = 4π/(1 + (π/2)·tgφ), Sb = 2B·2L (eq. 3.39–3.41; Tab. X.12)**. É a mesma fórmula circular com Rf/R = 1.
- **Re** (p.78): categoria 1, Re = pb/8; categoria 2, Re = pb/(2π). Vale acima e abaixo de Dc.
- **Dc na categoria 2:** é a interseção das curvas dos dois regimes. "Na prática … calcular os valores de carga de ruptura correspondentes aos dois regimes e adotar como capacidade de carga o valor menor" (p.77; também p.84 para sapatas). Nos exemplos o livro usa Dc = 5Re também na categoria 2 (p.89).
- **Grelhas = placa retangular** (p.85 e p.88): "via de regra não atingem a profundidade crítica e, para fins práticos, não se considera o seu peso próprio".
- **Carga horizontal:** o método "não leva em consideração o efeito de carregamentos horizontais … pressupõe apenas a atuação axial de uma carga vertical" (p.67).

**Sapatas** (fuste e espessura da base; [LT-DE] p.79–84; [TRAÇÃO-2005] p.28–33): na categoria 2 com D > Dc, Qbase = (Sb − Sf)·m·Mφ·(γDtgφ + c), com:
- m = 1 − (1/2π)·arcsen(e/(R − Rf)), ou 0,75 se e ≥ R − Rf;
- Mφ circular com Rf/R.

### 2.2 Arrancamento de estai — Meyerhof e Adams ([LT-2004] PDF p.196–199; [LT-DE] p.104–114)

[LT-2004] §7.3.11, "Fundações especiais para estais" (fig. 7.40: bloco no fundo da vala, perfil e tirante inclinado G3, reaterro compactado):
- Q = 2·c·D·(B5 + L5) + γ·D²·(2·S·B5 + L5 − B5)·K1·tgφ + W (eq. 7.65), em que:
  - D é a profundidade da escavação;
  - W é o peso do bloco de concreto com os complementos metálicos;
  - S e K1 vêm da Tab. 7.1, para φ = 5° a 40°: S = 1,00 a 3,45; K1 = 0,70 a 0,96.
- P = Q/cos G3, a carga última na direção do estai (eq. 7.64). G3 é o ângulo do estai com a vertical.
- Pk = P/2,5: FS 2,5 sobre P (eq. 7.66).

A mesma expressão está em [LT-DE] eq. 3.71: Qu = 2cD(B+L) + γD²(2sB + L − B)·Ku·tgφ + W. Para D > H vale a eq. 3.72, com H/B da Tab. 3.4.

Não há exemplo numérico resolvido desse método nos livros consultados.

Construtivamente, [LT-2004] p.197 diz que "o concreto da base não necessita de armadura quando se utilizam os perfis metálicos … se não se utilizam os perfis, esse concreto deverá receber reforço de barras de aço".

### 2.3 Empuxo passivo (lateral)

- **Rankine:** pp = Kp·γ·z + 2c√Kp, com Kp = tg²(45° + φ/2) ([LT-2004] PDF p.99, eq. 6.13–6.14; Alonso PDF p.156).
- Alonso, Tab. 7.1 (PDF p.158): Kp em função de δ (atrito solo-parede, 0 a 2φ/3). Com δ = 0: Kp(25°) = 2,46; Kp(30°) = 3,00; Kp(35°) = 3,70.
- Nenhum dos livros traz uma verificação lateral específica de viga L de estai. Em [LT-DE] p.25–26 e p.108–110, "empuxo passivo" (pp, kp, kpv, ku) é o de Meyerhof-Adams no arrancamento, não um empuxo lateral.

### 2.4 Estrutural

- **NBR 6118:2023, punção** (19.5.3.1, PDF ≈ p.824): τSd ≤ τRd2 = 0,27·αv·fcd, com αv = 1 − fck/250. É a fórmula da planilha, com d = altura embutida.
- **Pressão localizada** (21.2, PDF ≈ p.847–848): a norma limita FRd = Ac0·fcd·√(Ac1/Ac0) ≤ 3,3·fcd·Ac0. A planilha usa σ ≤ fcd, a favor da segurança.
- **Fretagem:** Fr = 0,3·P·(1 − a/b). É a mesma forma usada em blocos sobre uma estaca ([LT-2004] §7.3.6.5.2, PDF p.173–176).

---

## 3. Tabelas comparativas

### 3.1 Planilha (abas de caso) × livro

| Item | Planilha | Livro | Situação |
|---|---|---|---|
| Modelo | placa retangular, pb = 2(B+L) com solo-cimento, sem fuste | placa / grelha ([LT-DE] p.72–79, 85–91) | igual |
| Categoria | digitada por solo; o solo V (φ = 22°) é "Categoria 1" | categoria 1 só com φ ≤ 15° | **diverge (solo V)** |
| Re categoria 1 | pb/8 | pb/8 | igual |
| Re categoria 2 | pb/(2π) | pb/(2π) | igual |
| Dc | 5·Re nas duas categorias; o ramo é escolhido por D × Dc | cat. 1: 5R. Cat. 2: interseção das curvas; na prática, o menor dos dois regimes | **diverge na cat. 2** |
| α categoria 1 | π/16 = 11,25° | arctg 0,2 = 11,31° no texto; π/16 no exemplo (p.86) | ≈ |
| α categoria 2 | −φ/4 (argiloso); −φ (arenoso) | igual | igual |
| D de cálculo | H − c (sem solo-cimento); H − A/2 (com) | profundidade até a aresta superior da base | **a confirmar** |
| Cat. 1, D > Dc | D/R no lugar de Dc/R | Dc/R | **diverge** (nenhum caso usa esse ramo) |
| Cat. 2, D > Dc | Mφ de placa **circular** (Rf/R = 0) = 21,9–26,1; Sb = B·L; sem m | placa **retangular**: Mφ = 4π/(1 + π/2·tgφ) = 6,1–7,7 (Tab. X.12) | **diverge (FS 3,55 → 1,03 no solo II de 0Aa e 0Ab)** |
| Peso no ramo cat. 2, D > Dc | só Pf (sem PS e Psc) | + P | coerente com o livro |
| Peso nos demais ramos | Pf + Psc + PS, com PS = γ·(H·B·L − Vc − Vsc) | P + Sb·γ·D | ≈ (H no lugar de D) |
| Cat. 2 com D = Dc | sem ramo (#N/D) | — | lacuna |
| Solicitação | Td = 1,1·V (componente vertical digitada) | Grenoble: carga axial vertical. M-A: P = Q/cos G3 comparado com a carga no estai | ≈ |
| FS mínimo | nenhum nas abas de caso (SOLO: FSarr 1,35) | M-A: 2,5 sobre P | **a definir** |
| Lateral | Rankine, σp = média de σ(D) e σ(H), × A·L; δ = 0 | Rankine, pp(z) integrado na face (Kp com δ: Alonso) | **diverge**: o correto integrado em z ∈ [H−A, H] dá FS 5–9 % menor (1,285 → 1,193 em 0Aa I) |
| Placa (espessura) | M por cm de largura ÷ W da placa inteira | — (verificação dimensional) | **suspeita**: FS 21,6 → 1,08 com W por cm |

Sensibilidades calculadas (`sens.py`, caso 0Aa):
- **Solo II com Mφ retangular:** FS 3,547 → 1,031.
- **Menor dos dois regimes (livro):** 2,819 no solo II. Nos demais solos de categoria 2 o ramo generalizado já é o menor.
- **Solo V como categoria 2 arenoso:** 1,545 → 2,560.
- **Meyerhof-Adams** ([LT-2004]: B5 = B, L5 = L, D = H, W = Pf + Psc), P/Tr nos solos I–V: 2,12; 2,04; 2,00; 1,83; 2,14. O livro recomenda ≥ 2,5.
- **Lateral integrada**, solos I–V: 1,193; 1,136; 1,570; 1,405; 2,131.

### 3.2 Viga L (planilha) × Biarez já implementado no programa

| Item | Viga L (planilha) | `sapata/arrancamento_biarez` | `tubulao_sem_base/arrancamento_biarez` | `tubulao_com_base/arrancamento_biarez` |
|---|---|---|---|---|
| Modelo | placa, 5 ramos (cat. 1/2, D ≷ Dc, argiloso/arenoso) | só cat. 2, areia, ruptura generalizada; erro se D ≥ Dc ou c ≠ 0 | estaca: α = −φ/8 em todo o comprimento | base localizada (m, Mφ com Rf/R) + fuste α = −φ/8 |
| α | 11,25°; −φ/4; −φ | −φ | −φ/8 | −φ/8 (fuste) |
| Re | pb/8 ou pb/(2π) | 2A/π = pb/(2π) | D/2 | D/2 |
| Dc | 5·Re | 2,5·(A − a) = 5(R − Rf) | — | — |
| Mφ (localizado) | circular, Rf/R = 0, sem m | — | — | circular com Rf/R e m (0,75 a 1) |
| Termos | c, γ, q0 (q0 = 0) | γ apenas | c, γ, q0 | c, γ (q0 = 0) |
| Peso | Pf + Psc + PS (solo sobre a viga e solo-cimento) | Pmín + (Psc ou Ps) | Pp,mín (γc − 1000 se submerso) | Pp,mín |
| Arredondamentos | nenhum | nenhum | arred_excel em D/R, μ, f/H, Mc, Mq, Mφγ e no FS (2 casas) | arred_excel em quase todos os termos |
| FS | Qft/(1,1·V) | Qrt/(γf·T) | Qrt/(γf·T) | Qr/(γf·T) |

O que se aproveita:
- As expressões de μ, f/H, Mc, Mq e (Mφ+Mγ) são as mesmas do tubulão sem base (função `calc_tsb_arrancamento_biarez`). Podem virar uma ajuda comum em `motor/autores/` (o contrato já prevê ajudas comuns).
- O ramo arenoso D < Dc da viga L é idêntico ao da sapata: mesmo Mγ com α = −φ e mesmo Re. Muda o Dc.
- O Mφ do tubulão com base com Rf/R = 0 reproduz o da viga L (12π/(1 + 6tgφ(π/4 − 2/π)) − 1,6). Com Rf/R = 1 reproduz o Mb retangular do livro.

O que falta ao programa:
- Entradas próprias da viga L: a, b, l, c, d, sc, H por solo; categoria e "argiloso/arenoso" por solo; placa da ancoragem.
- Cargas V/HTT/HLT, ou Tr + ângulo. A tela guarda **um** ângulo do estai por torre (`T.angulo_estai_graus`, `fonte_v1/tela.html` l.3973). A planilha usa três componentes digitadas e um β calculado por coordenadas (A, B, C, X).
- A verificação lateral (Rankine e tensão admissível).
- O estrutural próprio (placa, punção, contato, flexão das abas, fretagem, içamento).
- Os quantitativos, com a tabela por inclinação do terreno.

O tipo aparece hoje como pendente "Estai · Viga L" (`fonte_v1/tela.html` l.4001).

---

## 4. Exercícios de validação

### 4a. Casos preenchidos da planilha (15 = 3 abas × 5 solos)

Todos foram refeitos em Python a partir das fórmulas (`viga_l.py`) e conferidos com os valores gravados. Erro relativo máximo ≤ 1e-15 em todas as grandezas: volumes, pesos, D, Dc, condição, os 5 ramos de FS de arrancamento, FS lateral Rankine e por tensão admissível, As das 4 flexões, FSemb, FScp/c, FSplaca, fretagem, As,t mín e β.

Única exceção: **quantitativos do solo I na aba `M2EL (0Ab)`** (até 3,6 %). A tabela desse solo usa uma fórmula antiga de LHASTE, S30 = (Hmín − y/100 − P19/100·tgX)·sen(90°+X)/sen(90° − X − β) + G, e G = … − P19/100 em vez de − xinf/100. Os outros 14 conjuntos de quantitativos usam a fórmula nova. Nesse exercício, "esperado" guarda o valor da planilha.

O TEMPLATE também foi reproduzido: Qft = 16845 kgf, FS = 1,669 (ramo submerso). O J38 usa D/L (E16/E11) no lugar de D/R (J34); corrigido, daria 1,543.

Cada linha abaixo é um JSON completo, também em `exercicios_planilha.json`:

```json
{"id": "VL-M2EL-0Aa-soloI", "fonte": "VIGA L.xlsm, aba 'M2EL (0Aa)', coluna do solo I", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 2.5, "solo_cimento": 0, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1700, "phi_graus": 34, "c_kgf_m2": 0, "sadm_kgf_cm2": 4, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0, "Vsolo_m3": 1.3225, "Pf_kgf": 443.75, "Psc_kgf": 0, "PS_kgf": 2248.25, "D_m": 2.35, "Dc_m": 2.70563, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 23968.46, "FS_arrancamento": 2.37488, "FS_ramos": {"cat1_D<=Dc": 0.5881, "cat1_D>Dc": 0.69273, "cat2_arg_D<Dc": 1.31831, "cat2_are_D<Dc": 2.37488, "cat2_D>Dc": 3.55724}, "FS_lateral_rankine": 1.28549, "FS_lateral_tensao_adm": 3.52629, "As_long_aba_horizontal_cm2": 1.24627, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 3.7218, "G": 1.5073, "F": 2, "H": 2.5, "Escavacao": 1.74, "Reaterro": 1.5625}, "X=25": {"LHASTE": 4.9366, "G": 2.1755, "F": 3.0145, "H": 3.5251, "Escavacao": 1.9217, "Reaterro": 1.7442}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-0Aa-soloII", "fonte": "VIGA L.xlsm, aba 'M2EL (0Aa)', coluna do solo II", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 3, "solo_cimento": 0, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1500, "phi_graus": 31, "c_kgf_m2": 0, "sadm_kgf_cm2": 3, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0, "Vsolo_m3": 1.6225, "Pf_kgf": 443.75, "Psc_kgf": 0, "PS_kgf": 2433.75, "D_m": 2.85, "Dc_m": 2.70563, "condicao": "D > Dc", "ramo_grenoble": "cat2_D>Dc", "Td_kgf": 10092.5, "Qft_kgf": 35795.62, "FS_arrancamento": 3.54675, "FS_ramos": {"cat1_D<=Dc": 0.6481, "cat1_D>Dc": 0.63912, "cat2_arg_D<Dc": 1.57039, "cat2_are_D<Dc": 2.81901, "cat2_D>Dc": 3.54675}, "FS_lateral_rankine": 1.20835, "FS_lateral_tensao_adm": 2.64472, "As_long_aba_horizontal_cm2": 1.22097, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 4.3205, "G": 1.8366, "F": 2.5, "H": 3, "Escavacao": 2.1822, "Reaterro": 2.0047}, "X=25": {"LHASTE": 5.8008, "G": 2.6509, "F": 3.7361, "H": 4.226, "Escavacao": 2.438, "Reaterro": 2.2605}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-0Aa-soloIII", "fonte": "VIGA L.xlsm, aba 'M2EL (0Aa)', coluna do solo III", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 3, "solo_cimento": 0.2, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1300, "phi_graus": 28, "c_kgf_m2": 0, "sadm_kgf_cm2": 2, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0.6065, "Vsolo_m3": 2.576, "Pf_kgf": 443.75, "Psc_kgf": 1091.7, "PS_kgf": 3348.8, "D_m": 2.65, "Dc_m": 3.66056, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 23211.1, "FS_arrancamento": 2.29984, "FS_ramos": {"cat1_D<=Dc": 0.93245, "cat1_D>Dc": 1.33973, "cat2_arg_D<Dc": 1.58847, "cat2_are_D<Dc": 2.29984, "cat2_D>Dc": 4.91543}, "FS_lateral_rankine": 1.67394, "FS_lateral_tensao_adm": 3.2912, "As_long_aba_horizontal_cm2": 1.27251, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 4.3205, "G": 1.8366, "F": 2.3, "H": 3, "Escavacao": 3.6519, "Reaterro": 2.8679}, "X=25": {"LHASTE": 5.8008, "G": 2.6509, "F": 3.5361, "H": 4.226, "Escavacao": 3.9591, "Reaterro": 3.1751}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-0Aa-soloIV", "fonte": "VIGA L.xlsm, aba 'M2EL (0Aa)', coluna do solo IV", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 3.5, "solo_cimento": 0.2, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1100, "phi_graus": 25, "c_kgf_m2": 0, "sadm_kgf_cm2": 1, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0.6065, "Vsolo_m3": 3.136, "Pf_kgf": 443.75, "Psc_kgf": 1091.7, "PS_kgf": 3449.6, "D_m": 3.15, "Dc_m": 3.66056, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 24520.05, "FS_arrancamento": 2.42953, "FS_ramos": {"cat1_D<=Dc": 0.96406, "cat1_D>Dc": 1.1288, "cat2_arg_D<Dc": 1.69568, "cat2_are_D<Dc": 2.42953, "cat2_D>Dc": 4.52999}, "FS_lateral_rankine": 1.48298, "FS_lateral_tensao_adm": 1.6456, "As_long_aba_horizontal_cm2": 1.27432, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 4.9193, "G": 2.166, "F": 2.8, "H": 3.5, "Escavacao": 4.367, "Reaterro": 3.583}, "X=25": {"LHASTE": 6.6649, "G": 3.1263, "F": 4.2578, "H": 4.9269, "Escavacao": 4.7629, "Reaterro": 3.9789}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-0Aa-soloV", "fonte": "VIGA L.xlsm, aba 'M2EL (0Aa)', coluna do solo V", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 3.5, "solo_cimento": 0.5, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 1, "tipo": "arenoso", "gamma_kgf_m3": 1000, "phi_graus": 22, "c_kgf_m2": 0, "sadm_kgf_cm2": 0.6, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 2.0225, "Vsolo_m3": 5.5, "Pf_kgf": 443.75, "Psc_kgf": 3640.5, "PS_kgf": 5500.0, "D_m": 3, "Dc_m": 4, "condicao": "D < Dc", "ramo_grenoble": "cat1_D<=Dc", "Td_kgf": 10092.5, "Qft_kgf": 15594.74, "FS_arrancamento": 1.54518, "FS_ramos": {"cat1_D<=Dc": 1.54518, "cat1_D>Dc": 2.00838, "cat2_arg_D<Dc": 2.10882, "cat2_are_D<Dc": 2.55988, "cat2_D>Dc": 6.94164}, "FS_lateral_rankine": 2.30907, "FS_lateral_tensao_adm": 1.93946, "As_long_aba_horizontal_cm2": 1.30469, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 4.9193, "G": 2.166, "F": 2.5, "H": 3.5, "Escavacao": 8.0044, "Reaterro": 5.8044}, "X=25": {"LHASTE": 6.6649, "G": 3.1263, "F": 3.9578, "H": 4.9269, "Escavacao": 8.5845, "Reaterro": 6.3845}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-soloI", "fonte": "VIGA L.xlsm, aba 'M2EL', coluna do solo I", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 2, "solo_cimento": 0, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1700, "phi_graus": 34, "c_kgf_m2": 0, "sadm_kgf_cm2": 4, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0, "Vsolo_m3": 1.0225, "Pf_kgf": 443.75, "Psc_kgf": 0, "PS_kgf": 1738.25, "D_m": 1.85, "Dc_m": 2.70563, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 13981.81, "FS_arrancamento": 1.38537, "FS_ramos": {"cat1_D<=Dc": 0.43989, "cat1_D>Dc": 0.69466, "cat2_arg_D<Dc": 0.84324, "cat2_are_D<Dc": 1.38537, "cat2_D>Dc": 2.80974}, "FS_lateral_rankine": 1.02044, "FS_lateral_tensao_adm": 3.52629, "As_long_aba_horizontal_cm2": 1.3233, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 3.1231, "G": 1.1779, "F": 1.5, "H": 2, "Escavacao": 1.3307, "Reaterro": 1.1532}, "X=25": {"LHASTE": 4.0724, "G": 1.7001, "F": 2.2928, "H": 2.8242, "Escavacao": 1.4529, "Reaterro": 1.2754}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-soloII", "fonte": "VIGA L.xlsm, aba 'M2EL', coluna do solo II", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 2.5, "solo_cimento": 0, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1500, "phi_graus": 31, "c_kgf_m2": 0, "sadm_kgf_cm2": 3, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0, "Vsolo_m3": 1.3225, "Pf_kgf": 443.75, "Psc_kgf": 0, "PS_kgf": 1983.75, "D_m": 2.35, "Dc_m": 2.70563, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 18248.93, "FS_arrancamento": 1.80817, "FS_ramos": {"cat1_D<=Dc": 0.52199, "cat1_D>Dc": 0.61362, "cat2_arg_D<Dc": 1.08482, "cat2_are_D<Dc": 1.80817, "cat2_D>Dc": 2.93223}, "FS_lateral_rankine": 1.00179, "FS_lateral_tensao_adm": 2.64472, "As_long_aba_horizontal_cm2": 1.28882, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 3.7218, "G": 1.5073, "F": 2, "H": 2.5, "Escavacao": 1.74, "Reaterro": 1.5625}, "X=25": {"LHASTE": 4.9366, "G": 2.1755, "F": 3.0145, "H": 3.5251, "Escavacao": 1.9217, "Reaterro": 1.7442}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-soloIII", "fonte": "VIGA L.xlsm, aba 'M2EL', coluna do solo III", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 2.3, "solo_cimento": 0.2, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1300, "phi_graus": 28, "c_kgf_m2": 0, "sadm_kgf_cm2": 2, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0.6065, "Vsolo_m3": 1.792, "Pf_kgf": 443.75, "Psc_kgf": 1091.7, "PS_kgf": 2329.6, "D_m": 1.95, "Dc_m": 3.66056, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 12764.11, "FS_arrancamento": 1.26471, "FS_ramos": {"cat1_D<=Dc": 0.65404, "cat1_D>Dc": 1.33822, "cat2_arg_D<Dc": 0.96065, "cat2_are_D<Dc": 1.26471, "cat2_D>Dc": 3.62863}, "FS_lateral_rankine": 1.25916, "FS_lateral_tensao_adm": 3.2912, "As_long_aba_horizontal_cm2": 1.35513, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 3.4823, "G": 1.3755, "F": 1.6, "H": 2.3, "Escavacao": 2.706, "Reaterro": 1.922}, "X=25": {"LHASTE": 4.5909, "G": 1.9854, "F": 2.5258, "H": 3.2447, "Escavacao": 2.9135, "Reaterro": 2.1295}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-soloIV", "fonte": "VIGA L.xlsm, aba 'M2EL', coluna do solo IV", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 2.5, "solo_cimento": 0.2, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1100, "phi_graus": 25, "c_kgf_m2": 0, "sadm_kgf_cm2": 1, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0.6065, "Vsolo_m3": 2.016, "Pf_kgf": 443.75, "Psc_kgf": 1091.7, "PS_kgf": 2217.6, "D_m": 2.15, "Dc_m": 3.66056, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 11695.81, "FS_arrancamento": 1.15886, "FS_ramos": {"cat1_D<=Dc": 0.63054, "cat1_D>Dc": 1.1217, "cat2_arg_D<Dc": 0.90758, "cat2_are_D<Dc": 1.15886, "cat2_D>Dc": 3.10586}, "FS_lateral_rankine": 1.03697, "FS_lateral_tensao_adm": 1.6456, "As_long_aba_horizontal_cm2": 1.37426, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 3.7218, "G": 1.5073, "F": 1.8, "H": 2.5, "Escavacao": 2.9697, "Reaterro": 2.1857}, "X=25": {"LHASTE": 4.9366, "G": 2.1755, "F": 2.8145, "H": 3.5251, "Escavacao": 3.2028, "Reaterro": 2.4188}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-soloV", "fonte": "VIGA L.xlsm, aba 'M2EL', coluna do solo V", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 3, "solo_cimento": 0.2, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 1, "tipo": "arenoso", "gamma_kgf_m3": 1000, "phi_graus": 22, "c_kgf_m2": 0, "sadm_kgf_cm2": 0.6, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0.6065, "Vsolo_m3": 2.576, "Pf_kgf": 443.75, "Psc_kgf": 1091.7, "PS_kgf": 2576.0, "D_m": 2.65, "Dc_m": 2.875, "condicao": "D < Dc", "ramo_grenoble": "cat1_D<=Dc", "Td_kgf": 10092.5, "Qft_kgf": 7226.85, "FS_arrancamento": 0.71606, "FS_ramos": {"cat1_D<=Dc": 0.71606, "cat1_D>Dc": 0.77071, "cat2_arg_D<Dc": 1.07033, "cat2_are_D<Dc": 1.36917, "cat2_D>Dc": 3.14583}, "FS_lateral_rankine": 1.02181, "FS_lateral_tensao_adm": 0.98736, "As_long_aba_horizontal_cm2": 1.35013, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 4.3205, "G": 1.8366, "F": 2.3, "H": 3, "Escavacao": 3.6519, "Reaterro": 2.8679}, "X=25": {"LHASTE": 5.8008, "G": 2.6509, "F": 3.5361, "H": 4.226, "Escavacao": 3.9591, "Reaterro": 3.1751}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-0Ab-soloI", "fonte": "VIGA L.xlsm, aba 'M2EL (0Ab)', coluna do solo I", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 2.4, "solo_cimento": 0, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1700, "phi_graus": 34, "c_kgf_m2": 0, "sadm_kgf_cm2": 4, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0, "Vsolo_m3": 1.2625, "Pf_kgf": 443.75, "Psc_kgf": 0, "PS_kgf": 2146.25, "D_m": 2.25, "Dc_m": 2.70563, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 21684.19, "FS_arrancamento": 2.14855, "FS_ramos": {"cat1_D<=Dc": 0.55848, "cat1_D>Dc": 0.69311, "cat2_arg_D<Dc": 1.21332, "cat2_are_D<Dc": 2.14855, "cat2_D>Dc": 3.40774}, "FS_lateral_rankine": 1.23248, "FS_lateral_tensao_adm": 3.52629, "As_long_aba_horizontal_cm2": 1.26164, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 3.6021, "G": 1.3914, "F": 1.9, "H": 2.4, "Escavacao": 1.6555, "Reaterro": 1.478}, "X=25": {"LHASTE": 4.7235, "G": 2.0083, "F": 2.8365, "H": 3.3544, "Escavacao": 1.8198, "Reaterro": 1.6423}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python; confere, EXCETO quantitativos do solo I nesta aba: a tabela usa a fórmula antiga de LHASTE/G (ver relatório), valores esperados = os da planilha"}}
{"id": "VL-M2EL-0Ab-soloII", "fonte": "VIGA L.xlsm, aba 'M2EL (0Ab)', coluna do solo II", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 3, "solo_cimento": 0, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1500, "phi_graus": 31, "c_kgf_m2": 0, "sadm_kgf_cm2": 3, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0, "Vsolo_m3": 1.6225, "Pf_kgf": 443.75, "Psc_kgf": 0, "PS_kgf": 2433.75, "D_m": 2.85, "Dc_m": 2.70563, "condicao": "D > Dc", "ramo_grenoble": "cat2_D>Dc", "Td_kgf": 10092.5, "Qft_kgf": 35795.62, "FS_arrancamento": 3.54675, "FS_ramos": {"cat1_D<=Dc": 0.6481, "cat1_D>Dc": 0.63912, "cat2_arg_D<Dc": 1.57039, "cat2_are_D<Dc": 2.81901, "cat2_D>Dc": 3.54675}, "FS_lateral_rankine": 1.20835, "FS_lateral_tensao_adm": 2.64472, "As_long_aba_horizontal_cm2": 1.22097, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 4.3205, "G": 1.8366, "F": 2.5, "H": 3, "Escavacao": 2.1822, "Reaterro": 2.0047}, "X=25": {"LHASTE": 5.8008, "G": 2.6509, "F": 3.7361, "H": 4.226, "Escavacao": 2.438, "Reaterro": 2.2605}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-0Ab-soloIII", "fonte": "VIGA L.xlsm, aba 'M2EL (0Ab)', coluna do solo III", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 3, "solo_cimento": 0.1, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1300, "phi_graus": 28, "c_kgf_m2": 0, "sadm_kgf_cm2": 2, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0.3265, "Vsolo_m3": 2.016, "Pf_kgf": 443.75, "Psc_kgf": 587.7, "PS_kgf": 2620.8, "D_m": 2.7, "Dc_m": 3.1831, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 21305.78, "FS_arrancamento": 2.11105, "FS_ramos": {"cat1_D<=Dc": 0.73614, "cat1_D>Dc": 0.88206, "cat2_arg_D<Dc": 1.381, "cat2_are_D<Dc": 2.11105, "cat2_D>Dc": 3.7665}, "FS_lateral_rankine": 1.26656, "FS_lateral_tensao_adm": 2.4684, "As_long_aba_horizontal_cm2": 1.27251, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 4.3205, "G": 1.8366, "F": 2.4, "H": 3, "Escavacao": 2.8555, "Reaterro": 2.3515}, "X=25": {"LHASTE": 5.8008, "G": 2.6509, "F": 3.6361, "H": 4.226, "Escavacao": 3.1316, "Reaterro": 2.6276}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-0Ab-soloIV", "fonte": "VIGA L.xlsm, aba 'M2EL (0Ab)', coluna do solo IV", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 3.5, "solo_cimento": 0.15, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 2, "tipo": "arenoso", "gamma_kgf_m3": 1100, "phi_graus": 25, "c_kgf_m2": 0, "sadm_kgf_cm2": 1, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 0.45625, "Vsolo_m3": 2.77875, "Pf_kgf": 443.75, "Psc_kgf": 821.25, "PS_kgf": 3056.625, "D_m": 3.175, "Dc_m": 3.42183, "condicao": "D < Dc", "ramo_grenoble": "cat2_are_D<Dc", "Td_kgf": 10092.5, "Qft_kgf": 23455.45, "FS_arrancamento": 2.32405, "FS_ramos": {"cat1_D<=Dc": 0.85473, "cat1_D>Dc": 0.92363, "cat2_arg_D<Dc": 1.58159, "cat2_are_D<Dc": 2.32405, "cat2_D>Dc": 3.98021}, "FS_lateral_rankine": 1.29584, "FS_lateral_tensao_adm": 1.43256, "As_long_aba_horizontal_cm2": 1.27432, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 4.9193, "G": 2.166, "F": 2.85, "H": 3.5, "Escavacao": 3.886, "Reaterro": 3.2522}, "X=25": {"LHASTE": 6.6649, "G": 3.1263, "F": 4.3078, "H": 4.9269, "Escavacao": 4.2648, "Reaterro": 3.631}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
{"id": "VL-M2EL-0Ab-soloV", "fonte": "VIGA L.xlsm, aba 'M2EL (0Ab)', coluna do solo V", "entrada": {"geometria_m": {"a": 0.5, "b": 0.5, "l": 1.2, "c": 0.15, "d": 0.4, "H": 3.5, "solo_cimento": 0.45, "G_haste": 0.8, "canaleta": 0.2, "beta_graus": 33.3737}, "solo": {"categoria": 1, "tipo": "arenoso", "gamma_kgf_m3": 1000, "phi_graus": 22, "c_kgf_m2": 0, "sadm_kgf_cm2": 0.6, "NA": "nao"}, "cargas_kgf": {"V": 9175, "HTT": 4700, "HLT": 4024}, "coef_geotecnico": 1.1, "coef_estrutural": 1.1, "materiais": {"gamma_concreto": 2500, "gamma_solo_cimento": 1800, "fck_kgf_cm2": 250, "fyk_kgf_cm2": 5000, "gamma_c": 1.4, "gamma_s": 1.15, "cobrimento_cm": 4}, "placa_cm": {"L": 20, "e": 1.587, "y": 6, "xinf": 10, "h_adotada": 25}}, "esperado": {"Vconc_m3": 0.1775, "Vsc_m3": 1.71775, "Vsolo_m3": 5.08725, "Pf_kgf": 443.75, "Psc_kgf": 3091.95, "PS_kgf": 5087.25, "D_m": 3.025, "Dc_m": 3.8125, "condicao": "D < Dc", "ramo_grenoble": "cat1_D<=Dc", "Td_kgf": 10092.5, "Qft_kgf": 14335.93, "FS_arrancamento": 1.42045, "FS_ramos": {"cat1_D<=Dc": 1.42045, "cat1_D>Dc": 1.75354, "cat2_arg_D<Dc": 1.98335, "cat2_are_D<Dc": 2.44051, "cat2_D>Dc": 6.35103}, "FS_lateral_rankine": 2.10196, "FS_lateral_tensao_adm": 1.75874, "As_long_aba_horizontal_cm2": 1.30469, "As_long_aba_vertical_cm2": 1.09185, "quantitativos": {"X=0": {"LHASTE": 4.9193, "G": 2.166, "F": 2.55, "H": 3.5, "Escavacao": 7.3088, "Reaterro": 5.4135}, "X=25": {"LHASTE": 6.6649, "G": 3.1263, "F": 4.0078, "H": 4.9269, "Escavacao": 7.8468, "Reaterro": 5.9516}}, "estrutural_por_aba": {"FSemb": 7.1294, "FScp_c": 5.86782, "FSplaca": 21.58946, "As_transv_aba_h_cm2": 2.27542, "As_transv_aba_v_cm2": 1.54911, "As_fretagem_cm2": 0.41997}}, "tolerancia": {"relativa": 1e-06, "observacao": "refeito em Python (viga_l.py); confere com a planilha em todas as grandezas"}}
```

### 4b. Exemplos resolvidos dos livros

Refeitos em `livros.py`, também em `exercicios_livros.json`. Todos conferem dentro da tolerância indicada. As diferenças vêm de arredondamento ou de leitura de tabela no livro, explicados no campo `tolerancia.obs`:
- **Grelha categoria 1** ([LT-DE] p.85–88): f/H = 0,876 contra 0,87 do livro → Mc 0,579 contra 0,56 → Qft 500,3 contra 492,6 kN (−1,5 %).
- **Grelha categoria 2** (p.88–91): 706,1 contra 706,4 kN. Confirma Re = pb/(2π). O livro imprime "pb/8", mas o número 1,59 é 10/(2π).
- **Sapata categoria 1, D > Dc** (p.92–95): 177,4 contra 180,0 kN. O livro lê os coeficientes nas tabelas e usa D/R = Dc/Re na base.
- **Tubulão com base, ruptura localizada** (p.95–98): M = 11,64 contra 11,7; Qbase 1133,8 contra 1139,6; Qft generalizada 1669,6 contra 1685,5 (tabelas).
- **Tabelas X.11 e X.12** (p.362–363): Mφ circular Rf/R = 0 = 26,9 / 25,0 / 23,3 e retangular = 8,0 / 7,3 / 6,6 (φ = 20°, 25°, 30°). A planilha usa a X.11.
- **Kp de Rankine** (Alonso Tab. 7.1, δ = 0).

Meyerhof-Adams ([LT-2004]) não tem exemplo resolvido: os valores da seção 3.1 são só aplicação aos casos da planilha.

```json
{"id": "LIVRO-LT-p85-grelha-cat1", "fonte": "Fundações para LT – Dimensionamento e Execução, PDF p.85–88 (grelha 2,40×2,40, solo cat. 1)", "entrada": {"B_m": 2.4, "D_m": 2.2, "gamma_kN_m3": 16, "c_kN_m2": 20, "phi_graus": 10, "P_kN": 3.5, "q0": 0, "alfa_graus": 11.25, "Re": "pb/8"}, "esperado": {"Re_m": 1.2, "Dc_m": 6.0, "D_R": 1.83, "f_H": 0.87, "Mc": 0.56, "Mphi_gamma": 0.067, "Mq": 0.26, "Qft_kN": 492.6}, "tolerancia": {"abs_padrao": 0.011, "rel": 0.035, "obs": "o livro arredonda f/H=0,876 para 0,87 e Mco para 0,69; com isso Mc cai de 0,579 para 0,56 e Qft de 500,3 para 492,6 kN (−1,5 %)"}, "calculado_python": {"Re_m": 1.2, "Dc_m": 6.0, "D_R": 1.8333, "f_H": 0.8759, "Mc": 0.5785, "Mphi_gamma": 0.0669, "Mq": 0.2647, "Qft_kN": 500.3308}, "confere": true}
{"id": "LIVRO-LT-p88-grelha-cat2", "fonte": "Fundações para LT – Dimensionamento e Execução, PDF p.88–91 (grelha 2,50×2,50, solo cat. 2, α=−φ/4)", "entrada": {"B_m": 2.5, "D_m": 2.3, "gamma_kN_m3": 16, "c_kN_m2": 15, "phi_graus": 25, "P_kN": 3.8, "q0": 0, "alfa_graus": -6.25, "Re": "pb/(2π) (o livro escreve pb/8, mas o número 1,59 é pb/2π)"}, "esperado": {"Re_m": 1.59, "Dc_m": 7.95, "D_R": 1.45, "f_H": 0.77, "Mc": 0.83, "Mphi_gamma": 0.22, "Mq": 0.27, "Qft_kN": 706.4}, "tolerancia": {"abs_padrao": 0.011, "Qft_kN": 3.0, "Dc_m": 0.02}, "calculado_python": {"Re_m": 1.5915, "Dc_m": 7.9577, "D_R": 1.4451, "f_H": 0.77, "Mc": 0.8297, "Mphi_gamma": 0.2198, "Mq": 0.2687, "Qft_kN": 706.0722}, "confere": true}
{"id": "LIVRO-LT-p92-sapata-cat1-D>Dc", "fonte": "Fundações para LT – Dimensionamento e Execução, PDF p.92–95 (sapata 1,30 / fuste 0,50, submersa, q0=20)", "entrada": {"B_m": 1.3, "b_fuste_m": 0.5, "D_m": 2.3, "gamma_kN_m3": 16, "gamma_sub": 6, "c_kN_m2": 15, "phi_graus": 10, "q0_kN_m2": 20, "alfa_base": 11.25, "alfa_fuste": -1.25, "D/R da base": "Dc/Re", "Re_fuste": "pf/(2π)"}, "esperado": {"Dc_m": 2.0, "P_kN": 15.0, "Dc_Re": 3.08, "Mc1": 0.5, "Mphi_gamma1": 0.06, "Mq1": 0.23, "Qbase_kN": 154.9, "Mc2": 0.92, "Mphi_gamma2": 0.09, "Mq2": 0.14, "Qfuste_kN": 10.1, "Qft_kN": 180.0}, "tolerancia": {"abs_padrao": 0.015, "rel": 0.02, "obs": "coeficientes do livro lidos das tabelas X.1–X.6; pelas fórmulas Mc1=0,491 (tab. 0,50)"}, "calculado_python": {"Dc_m": 2.0, "P_kN": 14.9625, "Dc_Re": 3.0769, "Mc1": 0.491, "Mphi_gamma1": 0.0606, "Mq1": 0.2246, "Qbase_kN": 152.3651, "Mc2": 0.9226, "Mphi_gamma2": 0.0867, "Mq2": 0.1406, "Qfuste_kN": 10.0851, "Qft_kN": 177.4128}, "confere": true}
{"id": "LIVRO-LT-p95-tubulao-base", "fonte": "Fundações para LT – Dimensionamento e Execução, PDF p.95–98 (tubulão Db=1,80, Df=0,80, D=5,50, cat. 2)", "entrada": {"R_m": 0.9, "Rf_m": 0.4, "D_m": 5.5, "gamma_kN_m3": 17, "c_kN_m2": 20, "phi_graus": 25, "P_kN": 97.8}, "esperado": {"Mphi_loc": 11.7, "m": 0.75, "Qbase_loc_kN": 1139.6, "Mc_ger": 1.03, "Mphi_gamma_ger": 0.26, "Qft_generalizada_kN": 1685.5, "Qfuste_kN": 596.8, "Qft_localizada_kN": 1834.2}, "tolerancia": {"abs_padrao": 0.02, "rel": 0.012, "obs": "o livro usa coeficientes de tabela (Mc=1,03, Mφγ=0,26, M=11,7); pelas fórmulas, 1,026, 0,255 e 11,64"}, "calculado_python": {"Mphi_loc": 11.6403, "m": 0.75, "Qbase_loc_kN": 1133.8231, "Mc_ger": 1.0261, "Mphi_gamma_ger": 0.2554, "Qft_generalizada_kN": 1669.585, "Qfuste_kN": 596.4424, "Qft_localizada_kN": 1828.0655}, "confere": true}
{"id": "LIVRO-LT-p362-tabelas-X11-X12", "fonte": "Fundações para LT – Dimensionamento e Execução, PDF p.362–363 (Tab. X.11 Rf/R=0 e Tab. X.12)", "entrada": {"phi_graus": [20, 25, 30]}, "esperado": {"X11_phi20": 26.9, "X11_phi25": 25.0, "X11_phi30": 23.3, "X12_phi20": 8.0, "X12_phi25": 7.3, "X12_phi30": 6.6}, "tolerancia": {"abs_padrao": 0.06}, "calculado_python": {"X11_phi20": 26.8542, "X11_phi25": 25.0188, "X11_phi30": 23.2776, "X12_phi20": 7.9953, "X12_phi25": 7.2534, "X12_phi30": 6.5899}, "confere": true}
{"id": "LIVRO-Alonso-p158-Kp", "fonte": "Alonso, Exercícios de Fundações (2ª ed.) PDF p.158, Tab. 7.1 (δ=0); Fundações de Torres de LT (2004) PDF p.99, eq. 6.13–6.14", "entrada": {"phi_graus": [25, 30, 35]}, "esperado": {"Kp_25": 2.46, "Kp_30": 3.0, "Kp_35": 3.7}, "tolerancia": {"abs_padrao": 0.01}, "calculado_python": {"Kp_25": 2.4639, "Kp_30": 3.0, "Kp_35": 3.6902}, "confere": true}
```

---

## 5. Dúvidas que só a engenheira decide

1. **Categoria do solo V.** A planilha marca "Categoria 1" com φ = 22° e "Arenoso"; os livros dizem categoria 1 só com φ ≤ 15°. Manter a categoria digitada ou derivar de φ? Em 0Aa, o solo V passa de FS 1,545 (cat. 1) para 2,560 (cat. 2 arenoso).
2. **Ruptura localizada na categoria 2 (D > Dc).** A planilha usa Mφ de placa circular (Rf/R = 0); o livro, para placa retangular, usa Mb = 4π/(1 + π/2·tgφ), cerca de 3,5× menor. No solo II de 0Aa e 0Ab o FS cai de 3,55 para 1,03. Qual adotar?
3. **Escolha do regime na categoria 2.** Escolher por D × Dc com Dc = 5·Re (planilha) ou calcular os dois regimes e adotar o menor (livro)? No solo II de 0Aa/0Ab o menor é 2,82. E o que fazer quando D = Dc na categoria 2, que a planilha não cobre?
4. **Profundidade D.** A planilha usa H − c sem solo-cimento e H − A/2 com solo-cimento. É essa a referência desejada, ou a aresta superior da viga ou do bloco de solo-cimento?
5. **Perímetro e área com solo-cimento.** pb = 2(B+L) e Sb = B·L com B = b + sc e L = l + 2sc. Considerar o solo-cimento parte da "placa" está correto?
6. **α da categoria 1:** π/16 (11,25°, abas de caso e exemplo do livro) ou arctg 0,2 (11,31°, texto do livro e TEMPLATE)?
7. **Categoria 1 com D > Dc.** A planilha calcula os coeficientes com D/R; o livro manda usar Dc/R. Corrigir? Nenhum caso atual passa por esse ramo.
8. **Carga do arrancamento.** A planilha usa 1,1·V com V digitado. O programa só tem Tr e o ângulo do estai por torre. Usar V = Tr·cosβ (com qual β: o geométrico, 33,37°, ou o das cargas, acos(V/Tr) = 33,99°), ou continuar pedindo V, HTT e HLT? E o β das coordenadas (A, B, C, X) deve ser calculado pelo programa ou digitado?
9. **FS mínimos.** As abas de caso não comparam com nenhum limite. Valem FSarr = 1,35 e FSest = 1,2 da aba SOLO, já com o coeficiente 1,1 na carga? A aba `M2EL` (FS 0,72 e lateral ≈ 1,0) é uma versão descartada?
10. **Empuxo lateral.** Manter σp como média de σ(D) e σ(H) vezes A·L, ou integrar Rankine na face de altura A (FS 5–9 % menor)? Considerar δ (atrito solo-concreto) no Kp? E o método de tensão admissível fica como alternativa?
11. **Peso no ramo localizado.** Só Pf, sem solo nem solo-cimento. É intencional?
12. **Espessura da placa.** M = σ·(L/2)·(L/4) é por cm de largura, mas W = L·e²/6 é da placa inteira. Com W por cm o FS cai de 21,6 para 1,08. Confirmar o modelo antes de levar para o programa.
13. **Flexão longitudinal.** p e M usam a e b trocados: a aba horizontal divide por l·a e multiplica por a; a vertical multiplica por b. Hoje não faz diferença porque a = b = 0,5. Qual é o correto?
14. **As,t mín** = 0,6·fck^(2/3)·10/fyk resulta numa taxa (%), mas é comparada com área (cm²). Qual é a regra pretendida?
15. **Segundo autor de arrancamento.** Incluir Meyerhof-Adams ([LT-2004] §7.3.11, FS 2,5 sobre P = Q/cosβ), que é o método do livro especificamente para estais? Nos casos 0Aa ele dá P/Tr ≈ 1,8 a 2,1.
16. **Qual versão é a referência para validar:** as abas M2EL (0Aa/0Ab) ou o TEMPLATE? O TEMPLATE tem as opções coesivo/não coesivo/submerso e o erro D/L em J38.
17. **Nível d'água.** A planilha desconta 1000 kgf/m³ só do concreto; o γ do solo vem da tabela (há um solo "IV-S" com γ = 1000). O solo-cimento e o solo de reaterro também devem ser submersos?
18. **Rótulos CRup (16000) e CEsc (12200)** estão trocados entre a aba de caso e a `MACRO`. Qual é qual, e o programa deve gerar esses campos para o documento do tirante?
19. **Quantitativos do solo I em `M2EL (0Ab)`** usam a fórmula antiga de LHASTE/G. Qual fórmula de haste e locação vale?
