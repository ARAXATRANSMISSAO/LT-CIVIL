# Sapata do mastro e viga L (RXX): análise das planilhas de torre estaiada

Análise só de leitura, feita em 17/12/2026. Nenhum arquivo do repositório foi alterado.

**Pasta de trabalho:** `C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/`

- Scripts, em `scripts/`:
  - `dump.py`: lista as fórmulas e os valores, incluindo as fórmulas matriciais.
  - `diffsheets.py` e `diffwb.py`: comparam abas entre si e entre arquivos.
  - `mastro.py`: refaz as 6 abas de caso do mastro.
  - `mastro_template.py`: refaz a aba TEMPLATE-S-I.
  - `compara_programa.py`: compara o Terzaghi da planilha com o do programa.
  - `viga_l_rxx.py`: o `viga_l.py` adaptado ao arquivo novo.
- Exercícios do mastro: `mastro/exercicios/*.json`, 7 arquivos (6 abas de caso e o TEMPLATE-S-I).
- Exercícios da viga L: `vigal/exercicios_viga_l_rxx.json`, com 15 casos.
- Listagens completas: `mastro/dump_mastro.txt`, `mastro/diff_placa.txt` e `vigal/diff_old_new.txt`.

---

## A. `01-CCCC-SAPATA MASTRO - RXX.xlsx`

A torre é estaiada e o mastro central só recebe **compressão com cortante**. Os estais vão para as vigas L. Por isso o arrancamento não tem carga nesta planilha.

Datas, pelos metadados internos do arquivo:
- O arquivo foi salvo em 13/10/2025 (F. Oliveira).
- As 6 abas de caso são **idênticas** às do `00-CCCC-SAPATA MASTRO - RXX.xlsx`, de 2024.
- Em relação ao arquivo de 2024, o único conteúdo novo é a aba TEMPLATE-S-I (o antigo TEMPLATE, com 8 células alteradas) e a aba MACRO.

### A.1 Abas

| Aba | O que é |
|---|---|
| Parâmetros | Tabela de solos I–IV (Nspt, γ, φ, cu, σadm, τcs). Na coluna I, solo I: 1700 / 29 / 2000 / 3 / 0,3. Solo II: 1500 / 24 / 1500 / 2 / 0,2. Solo III: 1300 / 20 / 1000 / 1 / 0,15. Solo IV: 1100 / 16 / 500 / 0,8 / 0,1.<br>FS mínimos em L2:L7: comp. teórico 1, comp. empírico 1, tomb. 1, **desl. 1,5**, punção da sapata 1, punção da placa 1.<br>Também traz custos, bitolas, tabela kc/ks e tabela KMD. Os campos de MACRO (A12:B21: cob, slump, fck…) estão **vazios**, então `cob = 0` no TEMPLATE. |
| TEMPLATE-S-I | Modelo novo: 4 hipóteses, solo escolhido por tipo (fórmula IFS), placa opcional (N6 = espessura, N11 = nº de placas), "submerso" e escolha de método de flexão (Kc/Ks, KMD/Kz, linha neutra). Tem compressão, tombamento, **deslizamento**, fuste (ábaco, VRd2, Vc), base, fretagem, placas, alça e içamento da placa, e punção com τRd1 e τRd2. Muitas tabelas de quantitativos estão com `#REF!`. |
| MACRO | Mapa de exportação "campo → célula" (INDIRECT para a aba TEMPLATE-S-I). Não calcula nada. |
| II-PLACA (2), III-PLACA (2), II-SOLO-CIMENTO (2), III-SOLO-CIMENTO (2) | Formato antigo, 4 hipóteses (6A, 13R, 8E, 1). **As fórmulas das quatro abas são idênticas**: só as entradas mudam (diferenças em `diff_placa.txt`). A única exceção: nas duas abas "III", o momento da placa (B123:E123) tem `*H11`. |
| SAPATA IIIa, SAPATA IIIb | Outro formato antigo: uma carga de compressão para a geotecnia e três hipóteses (1, 10, 8AR) para o fuste e o tombamento. Usa **placa e solo-cimento juntos**. IIIa × IIIb mudam só φ/c/σadm (15/900/1,2 × 19/700/1,0), a placa (3,2 × 3,5 m) e o nº de barras. |

### A.2 Entradas (abas "(2)"; IIIa/IIIb entre parênteses)

**Solo:** B6 γ, B7 φ, B8 c, B9 σadm, B10 τcs. São digitados, **não** vêm da aba Parâmetros e diferem dela.
- Solo II: 1600 / 27 / 500 / 2 / 0,2.
- Solo III: 1000 / 15 / 0 / 1 / 0,1.
- **τcs não entra em nenhuma fórmula.**

**Materiais:** B11 fck 200 kgf/cm², B12 fyk 5000, B13 γconc 2500, B15 γs 1,15, B16 γc 1,4, B17 cobrimento 5 cm.

**Sapata:**
- E6 La 0,2 (0,3); E7 Lb 0,2; E9 Lf 1,0; E12 Gmáx 0,3; E19 Gmín 0,3.
- E13 = E14: A = B = 1,6.
- E17 = E18: a = b = 0,5 (0,6).
- E11: L = Lf + Lb + La.

**Placa e solo-cimento:**
- E15 = E16: A' = B' = 2,2 (II) / 3,1 (III). Nas abas IIIa/IIIb a placa fica em F13 = 3,2 / 3,5.
- N6 h_placa = 0,2 (PLACA) ou 0 (SOLO-CIMENTO). Nas IIIa/IIIb: K6 = 0,2.
- N7 = A'/2 e N8 = A'. São 2 placas pré-moldadas de A' × A'/2.
- E22 SC = (B' − B)/2 quando N6 = 0, ou seja, espalhamento a 45° (0,30 / 0,75). Nas IIIa/IIIb: E20 = 0,5, digitado.

**Cargas:** H7:K9 = C, HTC, HLC (kgf), com HRC = √(HT² + HL²). H11 coef. geotécnico 1,1; H12 coef. estrutural 1,1.

### A.3 Verificações, fórmulas e células (abas "(2)", coluna B = hipótese 1)

**Pesos**
- E23: Vconc = a·b·Lf + La/6·[(2A+a)B + (2a+A)b] + A·B·Lb + a·b·Gmín.
- B19: PfM = Vconc·γc.
- B21: PS = (L·A·B − Vconc)·γ. É o solo só sobre a sapata (A × B, não A').
- B20: Pplacas = 2·h·A'/2·A'·γc.

**1 – Compressão (B29:B41)**
- Cd = ROUND(1,1·C).
- σc = (PfM + PS + Pplacas + Cd)/(A'·B').
- σMt = 1,1·6·HT·(L + Gmáx)/(A'²·B'); σMl é a mesma expressão com HL.
- σmáx = σc + σMt + σMl.
- σmín = (PfM + PS + Cd)/A'² − 6·1,1·(HT + HL)(L + Gmáx)/A'³. Não inclui as placas.
- O teste é só σmín > 0 (F34).
- **Terzaghi da planilha (B35:B38):**
  - Nq = 2,7^(3,14·tgφ)·tg²(45° + φ/2)
  - Nc = (Nq − 1)/tgφ
  - Nγ = [2(Nq+1)tgφ + (Nq−1)tg(1,4φ) + 1,5(Nq−1)tgφ]/3, a média de Vesic, Meyerhof e Hansen
  - σadm = [c·Nc + γ·L·Nq + ½·γ·**B**·Nγ·0,8]/3/10⁴
- FS teórico (B39) = σadm/σmáx, **sem 1,3**.
- FS empírico (B41) = 1,3·σadm(tabela)/σmáx. Só o empírico tem teste (F41).
- Nas IIIa/IIIb:
  - D29 = σadm/σmáx **sem 1,3**;
  - σ é calculado na placa F13²;
  - σmín (B30) = (PfM + Cd)/**A²** − …, isto é, na sapata, sem PS e sem placas. Resultado: **σmín 2,67 > σmáx 1,19**.

**2 – Arrancamento (Biarez, B44:J55)**
- Calcula Qft em três modelos:
  - (a) submerso, λ = arctg 0,2;
  - (b) coesivo, λ = −φ/4. Nas abas "(2)", **F55 omite o PfM**; nas IIIa/IIIb, F47 inclui;
  - (c) não coesivo, λ = −φ.
- T = `#REF!` nas abas "(2)" e T = 0 nas IIIa/IIIb: **não há FS**. Para o mastro não se aplica.

**3 – Tombamento (B60:B63)**
- Mtomb = 1,1·HR·(L + Gmáx).
- Meq = PfM·A/2 + C·A/2. Não entram o solo nem as placas.
- FS = Meq/Mtomb.
- Nas IIIa/IIIb, só a hipótese 8AR: Meq = PfM·A/2 − V(8AR)·A/2, com V negativo.

**Deslizamento:** **não existe nas abas de caso.** Só existe no TEMPLATE-S-I (ver A.4).

**4 – Fuste (B68:B79)**
- Cd = 1,1·C; Md = 1,1·HR·(Lf + Gmáx); e = Md/Cd; ν = Cd/(fcd·a·b); μ = ν·e/b (fcd = 0,85·fck/1,4).
- ω vem de um ábaco **digitado** (0 em todos os casos), então As = 0. Vale As,mín = 0,4 %·a·b = 10 cm².
- A armadura adotada, 8φ12,5 = 9,82 cm², é menor que As,mín: a planilha mostra "X".
- Estribos: só a contagem, a cada 15 cm.

**5 – Base**
- **Armadura superior (B88:B95):** q é digitado (= 0). Md = 1,1·[q·A/2·B·A/4 + HR·(Lf + Gmáx)/2]. Dimensiona pela linha neutra: x = 1,25d(1 − √(1 − Md/(0,425·fcd·b·d²))) e As = Md/(fyd(d − 0,4x)), com d = h − cob e b = B.
- **Armadura inferior (B102:B111):**
  - Fd = (¾σmáx + ¼σmín)·A/2·B, com σ calculado em A' e aplicado em A;
  - x' = braço do trapézio;
  - Md = x'·Fd; mesma linha neutra;
  - As,mín = 0,15 %·h·A.
- **Nas IIIa/IIIb a base é diferente:**
  - armadura superior com q = (T + PfM)/(A·B) e largura **a** (B79), As/m multiplicado por A/a;
  - armadura inferior com q = (C + PfM + PS)/(A·B), mesma largura a e M com HTC;
  - **método das bielas** (B104): T = [(C + PfM + PS)/2]·(A − b)/(2h), sem o coeficiente 1,1 no T (aplicado no Td); As = 1,1·T/fyd.

**6 – Placas (B117:B133)**
- Modelo: balanço l = (A'/2 − A/2), faixa b = A'/2 e q = σmáx.
- M = l·b·q·l/2, multiplicado por 1,1 só nas abas "III".
- d = h − 5; As = M/(0,8·d·fyd); As,mín = 0,15 %·b·h.
- Também calcula l/h (B122; na TEMPLATE-S-I o critério é l/h ≤ 3) e a alça de içamento: F = 1,1·Pplaca/4·3 e As = F/fyd.

**7 – Punção**
- **Sapata (B138:B142):** só a **1ª hipótese** (H7). Sd = 1,1·C/(4·a·(La + Lb)); Srd = 0,27·(1 − fck/250)·fck/1,4. O fcd é sem o 0,85.
- **Placa (B146:B150):** Sd = 1,1·(C + PS + PfM)/(4·A·h_placa). Nas abas SOLO-CIMENTO, h = 0 e o resultado é `#DIV/0!`.
- Não há FS calculado, só "OK".

### A.4 O que a TEMPLATE-S-I tem de diferente

- Solo vindo da tabela; opção "submerso" (γc sub = 1500 no Pfm); 2 pesos de concreto: PfM com Gmáx e Pfm com Gmín.
- PS da placa: (L·A'·B' − Vconc')·γ, que inclui o solo sobre as placas.
- σM usa Lent = L + h_placa, mas σadm e Mtomb usam L.
- FS comp. teórico = mín(σadm/σc ; 1,3σadm/σmáx); FS empírico = mín(σadm,tab/σc ; 1,3σadm,tab/σmáx). É a mesma forma do programa.
- Tombamento: Meq = Pfm·A/2 + C·A/2.
- **Deslizamento (B64:B66):** Fest = (C + Pfm + Pplacas + PSplaca)·tgφ; Fh = 1,1·HR; FS = Fest/Fh, com mínimo de 1,5 na aba Parâmetros.
- **Punção:** τsd2 = Cd/(4·a·h); τRd2 = 0,27αv·fck/1,4; τsd1 = Cd/(u'·h), com u' = 2πd + 4a; τRd1 = 0,13(1 + √(20/d))(100ρ·**fck**)^(1/3)·10,197. FS = mín das duas razões.
- Fretagem: Fr = 0,3(1 − Acalota/Afuste)·1,1·C e As = Fr/fyd.
- VRd2 do fuste, Vc + Vsw.
- Içamento da placa: diagramas de M e V com 2 pontos de pega.

**Defeitos da TEMPLATE-S-I**
- **C39:E39** somam C27/D27/E27, que estão vazias: nas hipóteses 2–4 o σmín fica **sem nenhum peso** (0,51 em vez de cerca de 2,3).
- **τRd1** usa fck em kgf/cm² (200) em vez de MPa (20): (100ρfck)^(1/3) sai ≈ 2,15 vezes maior.
- **cob = 0**, porque Parâmetros!B16 está vazio.
- B255 compara "d ≤ fcd", um teste sem sentido.
- C125:E125 testam C109/D109/E109 (vazias) em vez de $C$109.
- Quadros de quantitativos com `#REF!`.

### A.5 Defeitos das abas de caso

| Onde | Defeito | Efeito |
|---|---|---|
| E38 (4ª hipótese) | Usa B' (E16) no lugar de B (E14) no termo de Nγ | σadm 1,882 × 1,742 na mesma aba |
| E61, E102 (4ª hipótese) | Usam A'/B' em vez de A/B | Meq e As da base inferior maiores na 4ª hipótese (16,5 × ~9 cm²) |
| C78, K69 (IIIa) | Usam o ω da coluna errada | Hoje ω = 0, sem efeito |
| D125 | Referência $B$108 | Mesmo fyd, sem efeito |
| F34, F41, F63 | MIN(B:D) deixa de fora a 4ª hipótese (E) | O sinal "OK" ignora a hipótese 1 (MAES) |
| B54/F54/J54 | `#REF!` | Sem FS de arrancamento |
| F55 | Sem PfM, só nas abas "(2)" | Inconsistente com a IIIa |
| B30 (IIIa/IIIb) | σmín na sapata A, sem PS e sem placas | σmín > σmáx |
| B79/B92 (IIIa/IIIb) | Largura da base = a (pilar) | As/m multiplicado por A/a |
| B104 (IIIa/IIIb) | Bielas com /(2h)·(A − b)/2; o usual é P(A − a)/(8d) | ≈ 2 vezes conservador |
| B10 | τcs não é usado | Solo-cimento não verificado |
| Abas SOLO-CIMENTO | Peso e espessura da camada de solo-cimento fora do σ e do σadm (L não aumenta) | — |
| Punção | Só a 1ª hipótese; sem 0,85 | — |

### A.6 Resultados (cache do Excel = Python; 0 divergências em 116 / 116 / 111 / 111 / 38 / 38 / 118 células)

| Aba | σmáx (kgf/cm²) | FS teórico | FS empírico | FS tomb. | As base inf. (cm²) | As placa (cm²) | punção sapata Sd/Srd |
|---|---|---|---|---|---|---|---|
| II-PLACA | 2,53 / 1,77 / 1,50 / 2,58 | **0,69** / 0,98 / 1,16 / 0,73 | 1,03 / 1,47 / 1,73 / 1,01 | 52,5 / 3,68 / 2,90 / 6,86 | 9,51 / 5,60 / 4,59 / 16,5 | 2,40 / 1,68 / 1,43 / 2,45 | 13,4 / 35,5 |
| II-SC | 2,47 / 1,72 / 1,46 / 2,53 | 0,70 / 1,01 / 1,20 / 0,75 | 1,05 / 1,51 / 1,79 / 1,03 | idem | 9,36 / 5,45 / 4,45 / 16,2 | — | idem |
| III-PLACA | 1,26 / 0,82 / 0,68 / 1,20 | **0,17** / 0,27 / 0,32 / 0,21 | 1,03 / 1,59 / 1,90 / 1,09 | 52,5 / 3,68 / 2,90 / 9,66 | 4,68 / 2,64 / 2,15 / 15,7 | 11,6 / 7,5 / 6,3 / 11,0 | idem |
| III-SC | 1,21 / 0,77 / 0,63 / 1,15 | 0,18 / 0,28 / 0,34 / 0,22 | 1,07 / 1,70 / 2,05 / 1,13 | idem | 4,53 / 2,49 / 2,00 / 15,1 | — | idem |
| SAPATA IIIa | 1,185 | 0,47 | 1,012 (sem 1,3) | 4,47 | 15,0 (bielas 11,7) | 12,8 | 7,93 / 35,5 |
| SAPATA IIIb | 0,988 | 0,685 | 1,012 | 4,47 | 15,0 | 16,5 | 7,93 / 35,5 |
| TEMPLATE-S-I (solo I) | 2,52 / 2,98 / 3,34 / 3,33 | 1,38 / 1,44 / 1,29 / 1,29 | 1,25 / 1,31 / 1,17 / 1,17 | 73,5 / 5,81 / 6,91 / 7,02 | — | — | FS 4,34 / 5,76 / 4,82 / 4,81; desliz. 118 / 9,5 / 11,2 / 11,3 |

O FS teórico (Terzaghi) **não atende** em nenhuma aba de caso. Só o critério empírico passa: na prática a planilha dimensiona pelo σadm da tabela.

### A.7 Placa × solo-cimento × IIIa/IIIb

| | PLACA | SOLO-CIMENTO | IIIa/IIIb |
|---|---|---|---|
| Alargamento da base | 2 placas pré-moldadas de h = 0,2, A' × A'/2 | camada de solo-cimento de espessura (A' − A)/2 (45°) | placa A' e **também** SC = 0,5 |
| Peso no σ | + placas | nada a mais | + placas |
| Verificações extras | flexão da placa, alça, punção da placa | nenhuma (τcs ignorado) | flexão da placa, alça, punção da placa |
| Quantitativos | escavação até La + h_placa | + volume de solo-cimento | as duas coisas |
| Hipóteses | 4 | 4 | 1 de compressão + 3 para fuste/tombamento |

### A.8 Comparação com o motor de sapata do programa (`motor/sapata.py`, `motor/autores/sapata/*`)

| Item | Programa (sapata autoportante) | Mastro |
|---|---|---|
| Terzaghi | e^{πtgφ}; Nγ = 2(Nq+1)tgφ; Sc = 1 + Nq/Nc; Sq = 1 + tgφ; Sγ = 0,6; largura A | 2,7^{3,14tgφ}; Nγ = média de 3 fórmulas; sem Sc/Sq; 0,8; largura B da sapata. **O programa dá σadm 27–53 % maior** (II: 2,48 × 1,74; III: 0,28 × 0,22; IIIa: 0,74 × 0,56; TEMPLATE: 5,05 × 3,31; ver `compara_programa.py`) |
| σ de cálculo | (1,1V + Pmáx + Ps)/A² e borda + 6(T + H)·alt/A³, **momento sem 1,1**; tabela k de contato parcial | 1,1 também no momento; área A'; sem contato parcial (só σmín > 0) |
| FS de compressão | mín(σadm/σméd ; 1,3σadm/σborda) | Abas de caso: σadm/σmáx sem 1,3. TEMPLATE: igual ao programa |
| Empírico | σadm,tab + L·γ/10⁴, mín(…/méd ; 1,3·…/borda) | σadm,tab sem a sobrecarga; 1,3/σmáx (abas IIIa: sem 1,3) |
| Tombamento | só nas hipóteses de **tração**, com Qrt e USBR | compressão + H: Meq = (C + Pf)·A/2 contra 1,1·HR·(L + G). **É outro método** |
| Deslizamento | [(V + Pmín + Ps)tgφ + A²c]/(1,1·HR) | TEMPLATE: (C + Pfm + Pplacas + PS)tgφ/(1,1·HR), sem coesão; abas de caso: não tem |
| Arrancamento | Biarez categoria 2 | não se aplica (sem T) |
| Solo-cimento | reaterro com γsc em volta do fuste + empuxo passivo | camada **sob** a base que alarga a área de apoio |
| Punção | perímetro da referência e Md do fuste | 1,1C/(4·a·h), ou τRd1/τRd2 no TEMPLATE |
| Base | Kc/Ks, q·A³/8 + h·(Lf + G), Mdmín | linha neutra com trapézio (¾σmáx + ¼σmín) ou Kc/Ks (TEMPLATE) |

### A.9 Proposta: o que vira autor e o que é estrutural

**Autores geotécnicos (um código por autor):**
1. `sapata_mastro/compressao_terzaghi_mastro`: Terzaghi da planilha (2,7/3,14, Nγ médio, 0,8), na área A' (ou A), FS = mín(σadm/σc ; 1,3σadm/σmáx). Fica como autor alternativo ao `sapata/compressao_terzaghi` existente, que pode ser reaproveitado se a engenheira quiser um Terzaghi único.
2. `sapata_mastro/compressao_empirica`: σadm da tabela de solo, mín(σadm/σc ; 1,3σadm/σmáx).
3. `sapata_mastro/tombamento_compressao`: FS = (C + Pf)·A/2 / [1,1·HR·(L + Gmáx)].
4. `sapata_mastro/deslizamento`: Fest/Fh do TEMPLATE. Pode reaproveitar `sapata/deslizamento_sapata` com c = 0 e as placas no peso.
5. Contato: σmín ≥ 0. É um critério da compressão, não um autor separado.

**Estruturais (aba Armaduras):**
- fuste: flexo-compressão por ábaco ou envoltória, As,mín 0,4 %, VRd2 e estribos;
- base: superior, inferior e bielas;
- fretagem (calota);
- placa: flexão em balanço, l/h ≤ 3, alça e içamento;
- punção da sapata (τRd1/τRd2);
- punção da placa;
- verificação do solo-cimento por τcs (hoje inexistente).

---

## B. `01-CCCC-VIGA L - RXX.xlsm` × `VIGA L.xlsm`

**Atenção às datas.** Pelos metadados, o RXX foi salvo em **22/01/2026** (R. C. Amaral) e o `VIGA L.xlsm` em **07/12/2026** (Ana). O "RXX" é portanto o mais antigo dos dois. O conteúdo é quase igual.

| Aba | Diferença |
|---|---|
| SOLO | O RXX **não tem** a coluna G "IV-S" (solo submerso γ 1000, φ 23, σ 1, τ 0,15). Fora isso, igual. |
| TEMPLATE | Idêntica (972 células) |
| M2EL (0Aa) | Idêntica (1987 células) |
| M2EL (POWER RAT42) | É a aba "M2EL" do VIGA L.xlsm com outro nome. Só muda o P33 (autorreferência ao nome). Mesmas cargas e geometria de 0Aa; só H (2,0 / 2,5 / 2,3 / 2,5 / 3,0) e sc do solo V (0,2). É a variante com arrancamento 0,72 no solo V e FS lateral ≈ 1,0. "POWER RAT42" parece o nome do projeto ou cliente; não há nada que o explique dentro do arquivo. |
| M2EL (0Ab) | 79 células diferentes, **só nos quantitativos do solo I** (haste e locação, R30:T36). O RXX usa em S30:S36 a fórmula nova de LHASTE (a mesma dos outros solos), G com xinf (P20) em vez de P19, e P19 = 100·**a**/2 − xinf (antes: b; hoje a = b, então dá o mesmo valor). Foram apagadas as tabelas auxiliares antigas (Q/AA/AB/AE). **A dúvida 19 de 04-viga-l.md não existe no RXX.** |
| MACRO | Idêntica |

**Os defeitos de 04-viga-l.md continuam no RXX, nenhum foi corrigido:**
- **Mφ circular × retangular:** a I59 continua com 12π/(1 + 6tgφ(π/4 − 2/π)) − 1,6 (placa circular, Rf/R = 0).
- **Categoria do solo V:** F18 continua "Categoria 1" digitada, com φ = 22°.
- **Espessura da placa:** B130 = σ·(L/2)(L/4) por cm contra B131 = L·e²/6 da placa inteira. FS continua 21,59.
- **J38 do TEMPLATE:** continua com (E16/E11) = D/L em vez de D/R (J34).
- **As,t mín:** B226 e B265 continuam com 0,6·(fck/10)^(2/3)·10/(fyk/10) = 0,1026, uma taxa comparada com área.

**Conferência com `viga_l_rxx.py`** (o `viga_l.py` original, trocando só o arquivo e o nome da aba):
- 15 casos (3 abas × 5 solos), erro relativo máximo de 4·10⁻¹⁶. Inclui os quantitativos do solo I de 0Ab, que antes não fechavam.
- Os FS são os mesmos da análise anterior: 0Aa 2,375 / 3,547 / 2,300 / 2,430 / 1,545; POWER RAT42 1,385 / 1,808 / 1,265 / 1,159 / **0,716**; 0Ab 2,149 / 3,547 / 2,111 / 2,324 / 1,420.
- O JSON `vigal/exercicios_viga_l_rxx.json` é igual ao `exercicios_planilha.json` antigo, com uma exceção: **0Ab solo I, quantitativos**.
  - G: X = 0, 1,391 → 1,441; X = 25°, 2,008 → 2,080.
  - LHASTE a 25°: 4,724 → 4,764.
  - Escavação a 25°: 1,820 → 1,824.

Não há casos de cálculo realmente novos. Os "novos" são só o renome da aba e a correção dos quantitativos.

---

## Resumo

1. A planilha da sapata do mastro tem 6 abas de caso de 2024, sem mudança, e um modelo novo (TEMPLATE-S-I). As 4 abas "(2)" têm fórmulas idênticas; só mudam o solo, A' e a espessura da placa.
2. Verificações geotécnicas das abas de caso: compressão (Terzaghi próprio e empírico), contato σmín > 0 e tombamento por compressão. Deslizamento só existe no TEMPLATE. O arrancamento de Biarez é calculado sem carga (#REF!).
3. O Terzaghi da planilha não é o do programa: as aproximações 2,7 e 3,14, o Nγ médio de 3 fórmulas, o 0,8 e a ausência de Sc/Sq fazem o programa dar σadm 27–53 % maior.
4. O FS teórico não atende em nenhuma aba de caso (0,17 a 1,20). Os projetos passam só pelo critério empírico (1,3·σadm da tabela/σmáx).
5. "Placa" e "solo-cimento" alargam a área de apoio de A para A'. A placa acrescenta peso e verificações estruturais; o solo-cimento não é verificado (τcs não é usado).
6. As IIIa/IIIb misturam placa e solo-cimento e têm σmín calculado na área errada (2,67 > σmáx 1,19), a base com largura do pilar e as bielas cerca de 2 vezes conservadoras.
7. Há defeitos de referência na 4ª hipótese (E38, E61, E102) e testes de "OK" que ignoram essa coluna (F34, F41, F63).
8. Na TEMPLATE-S-I, o σmín das hipóteses 2–4 sai sem pesos, o τRd1 usa fck em kgf/cm² e o cobrimento é 0.
9. Proposta de autores: compressão Terzaghi-mastro, compressão empírica, tombamento por compressão e deslizamento. Estrutural: fuste, base, fretagem, placa, punção da sapata e punção da placa.
10. Python reproduz todas as abas do mastro: 648 células, 0 divergências. Os 7 JSON estão em `mastro/exercicios/`.
11. O "VIGA L RXX" é mais antigo (01/2026) que o "VIGA L.xlsm" (12/2026) e praticamente igual a ele.
12. Diferenças da viga L: sem o solo IV-S, a aba M2EL renomeada "POWER RAT42" e os quantitativos do solo I de 0Ab com a fórmula nova.
13. Nenhum defeito listado em 04-viga-l.md foi corrigido: Mφ circular, categoria do solo V, W da placa, J38 com D/L e As,t mín.
14. O viga_l.py adaptado fecha os 15 casos com erro de 4·10⁻¹⁶. JSON em `vigal/`.
15. Nenhuma das duas planilhas traz FS mínimo aplicado nas abas de caso. A aba Parâmetros do mastro tem mínimo 1 para todos e 1,5 para o deslizamento.

## Dúvidas que só a engenheira decide

1. Qual Terzaghi vale para o mastro: o da planilha (2,7/3,14, Nγ médio, 0,8, largura B) ou o do programa (com fatores de forma)? A diferença é de 27–53 % no σadm.
2. O FS teórico sem 1,3 (abas de caso) ou mín(σadm/σc ; 1,3σadm/σmáx) (TEMPLATE e programa)? E o empírico com ou sem 1,3 (as IIIa/IIIb não usam) e com ou sem a sobrecarga L·γ (o programa soma)?
3. Hoje os casos só passam no empírico. O FS teórico deve ser exigido ou ficar apenas informativo?
4. Qual tabela de solos vale: os valores digitados nas abas (II: 1600 / 27 / 500; III: 1000 / 15 / 0; IIIa: φ 15, c 900; IIIb: φ 19, c 700) ou a aba Parâmetros (II: 1500 / 24 / 1500; III: 1300 / 20 / 1000)?
5. No solo-cimento: a espessura é (A' − A)/2 (45°)? Incluir o peso da camada e aprofundar L no σadm? Criar a verificação por τcs?
6. As áreas: σ em A' mas σadm com largura B (sapata) e PS só sobre A × B. Qual é a intenção? E o σmín das IIIa em A?
7. O tombamento de compressão sem o peso do solo e das placas, como está, ou com eles (Meq = (C + Pf + PS + Pplacas)·A/2)?
8. O deslizamento entra no mastro, com FS 1,5 como na aba Parâmetros? Com ou sem a coesão (o programa usa A²c)?
9. Punção: verificar só a 1ª hipótese ou todas? Usar o τRd1 da TEMPLATE, depois de corrigir fck para MPa? Usar fcd com ou sem 0,85?
10. Base das IIIa/IIIb (largura a e bielas /4h) × base das abas "(2)" (linha neutra com trapézio): qual método fica?
11. A flexão da placa leva ×1,1 (abas III) ou não (abas II)? E o critério l/h ≤ 3?
12. As abas IIIa/IIIb (placa + solo-cimento juntos) são um caso real a manter?
13. O ω do fuste é hoje digitado como 0: usar a envoltória do programa?
14. Viga L: o arquivo de referência é o `VIGA L.xlsm` (12/2026, com o solo IV-S) ou o RXX (01/2026, com os quantitativos de 0Ab corrigidos)? O que significa "POWER RAT42", e essa variante (FS 0,72) deve entrar nos exercícios?
15. As 19 dúvidas de 04-viga-l.md continuam abertas, exceto a 19 (fórmula da haste do solo I de 0Ab), que o RXX resolve com a fórmula nova.
