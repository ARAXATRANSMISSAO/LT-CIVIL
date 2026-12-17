# 02 · Broms modificado (argila): tombamento de tubulão sem base e com base

Somente análise, sem edição no repositório. Scripts de conferência em
`C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/analise/02-broms-mod/`
(`broms_mod_check.py`: fórmulas da planilha; `mec.py`: mecanismo rígido-plástico exato; `longa.py`: estaca longa;
`val3.py`: comparação; `gera_json.py` → `exercicios.json`).

---

## 0. Onde o "Broms modificado" existe (e onde não existe)

| Fonte | Resultado da busca |
|---|---|
| Velloso e Lopes, *Fundações* (txt e PDF) | Broms só na seção 15.4.2, pp. 382–388 (= Broms original). As ocorrências de "modificad" (pp. 47, 79, 94, 95, 280) não têm relação com Broms (deformação limite, Terzaghi para sapata circular, Nm de Vesic, Aoki-Velloso/Danziger). |
| *Fundações para LT – Dimensionamento e Execução* | Broms só nas pp. 118 (resumo EPRI/Dembicki, sem fórmula), 132–133 (Tab. 4.2 CIGRÉ 1999: capacidade calculada × ensaio, Hansen/Reese/Broms, **sem dados de entrada**). "modificad" nas pp. 106 e 111 refere-se ao arrancamento (Meyer-Adams/Grenoble). |
| *Fundações de Torres de LT (2004)* | Nenhuma ocorrência de Broms. O tubulão sob carga horizontal (pp. 134–135, Fig. 7.7, Eqs. 7.9–7.13) usa outro método (tensões S1, S2), sem Broms. |
| *Capacidade de carga… à tração (2005)* | Nenhuma ocorrência de Broms. |
| Planilhas `tubulao.xlsm` e `tubulao_base.xlsm` (dumps em `xls/`) | Só o Broms de areia: "VERIFICAÇÃO AO TOMBAMENTO", linhas 109–122. Não há ramo coesivo nem a palavra "modificado". |
| **`2.0/referencia/tubulao (2).xlsm`** (não estava nos dumps; extraí para `scratchpad/xls2/tubulao (2).txt`) | **Única fonte encontrada.** Nas abas `M2SP-T-I` a `M2SP-T-V`, a seção "3. Verificação de Tombamento (Broms Modificado)" (linhas 156–224) tem "a) Solos coesivos" e "b) Solos não-coesivos". Depois vem a seção "4. Verificação de Tombamento (Broms)" (linhas 227–234). O resumo fica em `Inputs!F199/F205` "Fstomb (modificado)" e `F200/F206` "Fstomb (broms)". |

Conclusão: **nenhum dos quatro livros traz o "Broms modificado"**. Ele só aparece na planilha `tubulao (2).xlsm`,
que não cita referência bibliográfica. Todos os solos dessa planilha têm `cu = 0` (`Inputs!G161:J161`). Por isso o
ramo coesivo só tem `#DIV/0!` em cache, e **não há resposta numérica publicada para argila**.

Origem provável (de memória, **fora das fontes fornecidas, não confirmado**): Broms (1964a) observou que a
resistência lateral em argila cresce de cerca de 2cu na superfície até 8–12cu a cerca de 3 diâmetros. Para
simplificar, ele adotou zero até 1,5D e 9cu abaixo. O "modificado" da planilha volta à distribuição observada: uma
rampa linear de 2cu·D até 9cu·D entre 0 e 3D. A dedução a seguir confirma que as fórmulas da planilha são
exatamente essa distribuição.

---

## 1. O método, como está na planilha (`tubulao (2).xlsm`, aba `M2SP-T-*`)

### 1.1 Notação da planilha e unidades

- `cu` = `B13` = `Inputs!G161` em **kgf/m²** (rótulo "cu (kgf/m²)"); `D` = `L9` (diâmetro do fuste, m).
- `G` = `L11` = Gmáx (m), ou seja, e = Gmáx, sem excentricidade do stub.
- `Lent` = `L13` (com base) ou `M13` (sem base), em m.
- `HR` = `γf·max(HRC, HRT)` em kgf (`B172`/`B187`, γf = `F14` = `Inputs!C157` = 1,1). Cada coluna B..E é um par
  de hipóteses compressão/tração.
- `λ` (rótulo "l") = `B161 = cu·D` (kgf/m), a resistência por metro para cada unidade de "cu·D".

### 1.2 Distribuição de resistência (deduzida das fórmulas e conferida numericamente)

```
pu(z) = 2λ + (7cu/3)·z     para 0 ≤ z ≤ 3D      (2cuD na superfície → 9cuD em z = 3D)
pu(z) = 9λ                 para z > 3D
A     = ∫0^3D pu dz = 33·λ·D/2                  (B162)
```

O mecanismo é o de Broms para estaca curta de topo livre: corpo rígido, reação plena à frente acima do ponto de
rotação e atrás abaixo dele. **Saída: comprimento mínimo Lmín; FS = Lent/Lmín (razão de comprimentos).**
A planilha não faz verificação de estaca longa (Mu).

### 1.3 Hipóteses da planilha

**1ª hipótese: A ≤ HR** (a faixa 0–3D não absorve H; o ponto de cortante nula f fica abaixo de 3D). Condição em `B168`.
```
n   = (2·γf·HR − 33λD)/(18λ)          (B173)  ← γf aplicado duas vezes (ver nota)
f   = 3D + n                          (B174)
yp  = (13D² + 11D·n + 3n²)/(11D + 6n)  (B175)  braço, medido a partir de f, da resultante do solo acima de f
Lmín= f + 2·√( HR·(G + f − yp)/(9λ) ) (B176)
FS  = Lent/Lmín                       (B178 com base; I178 sem base)
```
Nota sobre `n`: pelo equilíbrio, n = (HR − A)/(9λ) = (2·HR − 33λD)/(18λ). A planilha usa `2*($F$14*B172)` e
`B172` já é γf·H, então γf entra ao quadrado só em n (em Lmín, HR entra uma vez). O mecanismo exato reproduz a
planilha **somente sem o γf extra** (ver exercícios BM-ARG-*-2kPa). **Provável erro da planilha.**

**2ª hipótese: A > HR e Q·yq + Q²/(18λ) ≤ HR·(G + f − yp)** (f dentro de 0–3D; a rotação fica abaixo de 3D). Condição em `B183`.
```
f   = (6/(7cu))·( √(λ² + 7·HR·cu/6) − λ )      (B190)  raiz de 2λf + (7cu/6)f² = HR
l   = 7cu·f/3 + 2λ                             (B191)  pu(f)
yp  = f·(4λ + l)/(3·(2λ + l))                  (B192)  braço da resultante acima de f, a partir de f
m   = 3D − f                                   (B194)
yq  = m·(2l + 9λ)/(3·(l + 9λ))                 (B193)  centroide do trapézio f..3D, medido a partir de 3D
Q   = A − HR                                   (B196)  resistência entre f e 3D
M   = HR·(G + f − yp)                          (B189)  momento máximo (em f)
h   = √( Q²/(162λ²) + (M − Q·yq)/(9λ) )        (B195)
Lmín= 3D − Q/(9λ) + 2h                         (B197)
FS  = Lent/Lmín                                (B199 / I199)
```
Dedução (minha, conferida): abaixo de f as forças do solo têm resultante nula. O momento delas em torno de 3D é
M = Q·yq + 9λ(r² − q²/2), com q = Q/(9λ) e r = comprimento com reação atrás. Daí sai r = h e
L = 3D + 2r − q. A condição B188 ≤ B189 equivale a t = r − q ≥ 0, isto é, a rotação abaixo de 3D. **Confere
exatamente** com o mecanismo numérico (diferença < 1e-4 m).

**3ª/4ª hipóteses (o resto): rotação acima de 3D.** A planilha faz `Lmín = 3D` (`B213`) e `FS = Lent/(3D)`
(`B215`/`I215`). **Isso não é conservador.** Com a rotação acima de 3D, a reação atrás vale pu(z) < 9λ, e o L
necessário pode passar de 3D. Pelo mecanismo exato: tsb, cu = 15 kPa, Lmín = 2,816 m > 2,4 m; tcb, cu = 10 kPa,
Lmín = 3,411 m > 3,0 m (a planilha dá FS 1,333 onde o exato dá 1,173).

**Seleção** (`F19`/`F25`): se `B158` (Material) = "Coesivo", vale a 1ª se B168 = OK; senão a 2ª se B183 = OK;
senão `$B$215`/`$I$215`. Se Material = "Arenoso", vale o ramo b (`B224`/`I224`). **O material é escolhido à mão em
cada aba**; não há combinação c–φ.

### 1.4 Ramo "b) Solos não-coesivos" da mesma seção (linhas 219–224)

```
Kp = tan²(45° + φ/2)  (sem arredondar)
Md = max(HRC,HRT)·γf·(Lent + Gmáx)
Mr = 0,5·γ·D·Lent³·Kp
FS = Mr/Md
```
É o Broms de areia da planilha atual (Eq. 15.77 em forma de momento). A diferença é que lá o Kp é arredondado a 3
casas. Com base, usa D do fuste e Lent total.

### 1.5 Seção "4. Verificação de Tombamento (Broms)" da mesma planilha (Broms original, argila)

```
f = H/(9λ);  g = √(4·H·(G + 1,5D + 0,5f)/(9λ));  L = 1,5D + f + g;  FS = Lent/L
```
São as Eqs. 15.83–15.85 de Velloso, resolvidas em L. Diferenças em relação ao livro:

- H **sem γf** (`MAX(F8,F13)`, não multiplicado por F14);
- `B231` usa `$B$230` em todas as colunas (referência absoluta), então C..E pegam o f da coluna B;
- FS em comprimento.

### 1.6 Topo livre/engastado, curta/longa

- Só **topo livre** e só o **mecanismo de estaca curta** (rígida). Não há caso engastado nem verificação com Mu.
- Uma versão "longa" coerente com a mesma distribuição seria Mmáx(H) = H·(G + f) − ∫0^f pu(z)(f − z)dz = Mu. Com a
  cortante nula em f, isso coincide com M = HR·(G + f − yp) das hipóteses 1 e 2. Implementei e conferi
  (`longa.py`): Mmáx sob HR reproduz o "M" da planilha (por exemplo 8382,8 kgf·m para cu = 10 kPa).

---

## 2. Diferenças ponto a ponto

| Item | Broms planilha (`tubulao_sem_base/tombamento_broms_planilha/calculo.py`, `calc_tsb_…`; igual em `tubulao_com_base/…`) | Broms do livro (`tombamento_cap15/broms_livro/calculo.py`, `broms_livro`) | Broms modificado (`tubulao (2).xlsm`, seção 3a) |
|---|---|---|---|
| Solo | só areia (γ, Kp); ignora c | areia se φ > 0 ou c = 0; argila (Su = c) se c > 0; com c e φ, o menor | só argila (cu). Areia vai para o ramo 3b (= planilha) |
| Reação na argila | — | 0 até 1,5D; 9·Su·D abaixo (`hu_argila_curta`, Eqs. 15.83–15.85) | rampa 2cuD → 9cuD de 0 a 3D; 9cuD abaixo |
| Saída | FS = Mr/Md (momentos em torno da ponta) | FS = Hu/(γf·Hmáx) | FS = Lent/Lmín (comprimentos) |
| Carga | γf·Hmáx (`horizontal_kgf` máx) × `altura_max_m` | γf·√(T² + L²) máx (`_h_projeto`) | γf·max(HRC, HRT) por coluna; γf duplo em n (1ª hip.) |
| Braço | L + Gmáx | e = Gmáx | G = Gmáx |
| γ submerso | γ total | γ' (`gamma_efetivo`) | não se aplica (não drenado, sem γ) |
| Estaca longa | não | sim, com `Mu_n1_kgfm` (`hu_argila_longa`); fica o menor | não (só curta) |
| Topo | livre | livre | livre |
| Com base | D do fuste, L enterrado | D do fuste | D do fuste (`L9`), Lent total |
| L curto | — | `hu_argila_curta` devolve 0 se L ≤ 1,5B | funciona para qualquer L (há resistência desde a superfície) |
| Arredondamentos | `arred_excel` (Md, Mr 1 casa; FS 2 casas) | nenhum | nenhum |

Efeito numérico (mesmo L, mesmo cu): Hu_curta modificado / Hu_curta do livro = 1,25 (tsb D = 0,8, L = 5, G = 1,5)
e 1,64 (tcb D = 1,0, L = 4, G = 1,8). O ganho é maior em fustes curtos, porque a faixa 0–1,5D, desprezada por
Broms, pesa mais. Com a carga e a geometria fixas, Hu é proporcional a cu (o ponto de rotação não depende de cu).

---

## 3. Como entraria no contrato de autor

- Pasta sugerida: `motor/autores/tombamento_cap15/broms_modificado/`, com `calculo.py`, `LEIAME.md`,
  `exemplo_tubulao_*.json`, `pacote_*.json`, `esperado.json` e `validar.py`, como em `broms_livro`. Reaproveita do
  `comum` o `_raiz` e o `_h_projeto`. O nome "cap15" não descreve a origem (planilha); ver dúvidas.
- Registro: `tsb.tombamento.broms_modificado` / `tcb.tombamento.broms_modificado`, `esforco: "tombamento"`,
  `nome: "Broms modificado (argila)"`, `fonte: "planilha tubulao (2).xlsm, seção 3a (sem referência bibliográfica)"`,
  `situacao: "método novo, validar"`, `padrao: False`, `precisa: ["Mu_n1_kgfm"]` (se a estaca longa for adotada).
- Leitura do pacote:
  - `solo.coesao_kgf_m2` → cu (mesma unidade da planilha; o `broms_livro` já usa Su = c);
  - `geometria.diametro_m` (fuste), `comprimento_enterrado_m` e `afloramento_max_m` (e = G máx);
  - `materiais.coef_geotecnico`, com `cargas_compressao + cargas_tracao` via `_h_projeto`;
  - `estrutural.Mu_n1_kgfm` (opcional; sem ele, só a curta, como no `broms_livro`).
- Cálculo proposto, coerente com as decisões do Broms do livro:
  - Hu_curta pelo mecanismo da rampa (fechado: 1ª e 2ª hipóteses invertidas; ou bisseção nas integrais de `mec.py`).
    Corrige o γf duplo e não usa o atalho "Lmín = 3D".
  - Hu_longa: Mmáx(H) = Mu.
  - Hu = menor dos dois; FS = Hu/(γf·Hmáx); atende se FS ≥ 1.
  - No `detalhe`, para conferência com a planilha: λ, A, hipótese (1/2/4), f, yp, M, Lmín, FS_L = L/Lmín.
- `nao_aplica`: quando `coesao_kgf_m2 ≤ 0` ("solo sem coesão: método só para argila"). Resultado:
  `{"fs": None, "atende": "NA", "nao_aplica": …}`. Na planilha esse caso dá `#DIV/0!`.
- Solo c–φ (c > 0 e φ > 0): o `broms_livro` calcula areia e argila e fica com o menor. A planilha exige escolher o
  material. Decisão da engenheira (dúvida 3).
- Submerso: não muda nada no ramo de argila (cu não drenado). Se houver ramo de areia, usar γ'.
- Tubulão de estai: o método é o mesmo. A planilha não tem tratamento próprio (TE/TBE só aparecem na N2); falta
  definir qual H e qual G usar (dúvida 7).

---

## 4. Exercícios de validação

Nenhuma das fontes bibliográficas tem um exemplo resolvido de Broms modificado. A Tab. 4.2 (p. 133 do *Fundações
para LT*) tem valores de "Broms" sem dados de entrada, por isso não pode ser refeita. O exemplo numérico de Velloso
na p. 382 é de Hansen, não de Broms. Abaixo:

- **(a)** o ramo de areia da seção "Broms Modificado" da planilha, que tem valores em cache e foi refeito em Python;
- **(b)** casos de argila montados a partir de `exemplo.json`, **sem resposta publicada**. Cada um foi feito por dois
  caminhos independentes: as fórmulas da planilha, reproduzidas célula a célula, e o mecanismo rígido-plástico exato
  (`mec.py`). O "Broms do livro" foi conferido contra o mesmo mecanismo com a distribuição de Broms e bateu até a
  casa decimal (11070,1 = 11070,1 etc.).

### (a) Ramo arenoso, com valores da planilha: **conferem** (diferença < 1e-6)

```json
{"id": "BM-AREIA-I", "fonte": "2.0/referencia/tubulao (2).xlsm, aba M2SP-T-I, seção 3b", "pagina": "células I221:I224 (cache)", "entrada": {"gamma_kgf_m3": 1700, "phi_graus": 34, "D_m": 0.8, "Lent_m": 4.5, "Gmax_m": 1.8, "HR_kgf": 6704.06}, "esperado": {"Kp": 3.537132, "Md_kgfm": 42235.578, "Mr_kgfm": 219178.387, "FS": 5.189426}, "tolerancia": "1e-6 relativo"}
{"id": "BM-AREIA-II", "fonte": "idem, aba M2SP-T-II", "pagina": "células I221:I224 (cache)", "entrada": {"gamma_kgf_m3": 1500, "phi_graus": 31, "D_m": 0.8, "Lent_m": 5, "Gmax_m": 1.8, "HR_kgf": 6704.06}, "esperado": {"Kp": 3.124035, "Md_kgfm": 45587.608, "Mr_kgfm": 234302.632, "FS": 5.139612}, "tolerancia": "1e-6 relativo"}
{"id": "BM-AREIA-III", "fonte": "idem, aba M2SP-T-III", "pagina": "células I221:I224 (cache)", "entrada": {"gamma_kgf_m3": 1300, "phi_graus": 28, "D_m": 0.8, "Lent_m": 5.5, "Gmax_m": 1.8, "HR_kgf": 6704.06}, "esperado": {"Kp": 2.769826, "Md_kgfm": 48939.638, "Mr_kgfm": 239631.513, "FS": 4.896471}, "tolerancia": "1e-6 relativo"}
{"id": "BM-AREIA-IV", "fonte": "idem, aba M2SP-T-IV", "pagina": "células I221:I224 (cache)", "entrada": {"gamma_kgf_m3": 1100, "phi_graus": 25, "D_m": 0.8, "Lent_m": 6.5, "Gmax_m": 1.8, "HR_kgf": 6704.06}, "esperado": {"Kp": 2.463913, "Md_kgfm": 55643.698, "Mr_kgfm": 297726.905, "FS": 5.350595}, "tolerancia": "1e-6 relativo"}
{"id": "BM-AREIA-V", "fonte": "idem, aba M2SP-T-V", "pagina": "células I221:I224 (cache)", "entrada": {"gamma_kgf_m3": 1000, "phi_graus": 22, "D_m": 0.8, "Lent_m": 8, "Gmax_m": 1.8, "HR_kgf": 6704.06}, "esperado": {"Kp": 2.197987, "Md_kgfm": 65699.788, "Mr_kgfm": 450147.743, "FS": 6.851586}, "tolerancia": "1e-6 relativo"}
```
HR = 1,1 × max(HRC = 6094,6; HRT = 4217,5) = 6704,06 kgf, na coluna I (hipótese "2 (E4)"). γ de `B11` (IFS sobre
`Inputs!G159:J159`).

### (b) Argila: casos montados, **sem resposta publicada**

Base:

- tsb: `motor/autores/tubulao_sem_base/tombamento_broms_planilha/exemplo.json`, solo I (D = 0,8; L = 5; Gmáx = 1,5);
  Mu = 25214,10 kgf·m de `broms_livro/esperado.json`;
- tcb: `tubulao_com_base/…/exemplo.json`, solo I (D fuste = 1,0; L = 4; Gmáx = 1,8); Mu = 48973,45;
- carga: Hmáx = 3448,2 kgf (hip. 2, √(3160² + 1380²)), γf = 1,1, HR = 3793,02 kgf;
- cu: os valores de coesão da Tab. 3.2 de *Fundações para LT* (p. 61; Tipo I 20 kPa, Tipo III 10 kPa), convertidos
  com ÷ 9,80665, mais um caso mole de 2 kPa para cair na 1ª hipótese.

```json
{"id": "BM-ARG-tsb-20kPa", "fonte": "montado (sem resposta publicada)", "pagina": "-", "entrada": {"cu_kgf_m2": 2039.43, "D_m": 0.8, "L_m": 5.0, "G_m": 1.5, "Hmax_kgf": 3448.2, "gamma_f": 1.1, "HR_kgf": 3793.02, "Mu_kgfm": 25214.10274681178}, "esperado": {"hipotese_planilha": 4, "Lmin_planilha_m": 2.4, "FS_L_planilha": 2.0833, "Lmin_mecanismo_exato_m": 2.4205, "FS_L_exato": 2.0657, "Hu_curta_kgf": 13880.1, "z_rotacao_m": 3.439, "FS_H_curta": 3.6594, "Mmax_sob_HR_kgfm": 7282.0, "Hu_longa_kgf": 10519.4, "Hu_kgf": 10519.4, "FS_H": 2.7734, "caso": "longa", "comparacao_Broms_livro_Hu_curta_kgf": 11070.1}, "tolerancia": "1e-3 m em L; 0,5 kgf em Hu; 1e-3 em FS"}
{"id": "BM-ARG-tsb-10kPa", "fonte": "montado (sem resposta publicada)", "pagina": "-", "entrada": {"cu_kgf_m2": 1019.72, "D_m": 0.8, "L_m": 5.0, "G_m": 1.5, "Hmax_kgf": 3448.2, "gamma_f": 1.1, "HR_kgf": 3793.02, "Mu_kgfm": 25214.10274681178}, "esperado": {"hipotese_planilha": 2, "Lmin_planilha_m": 3.5279, "FS_L_planilha": 1.4173, "Lmin_mecanismo_exato_m": 3.5279, "FS_L_exato": 1.4173, "Hu_curta_kgf": 6940.1, "z_rotacao_m": 3.439, "FS_H_curta": 1.8297, "Mmax_sob_HR_kgfm": 8382.8, "Hu_longa_kgf": 9020.9, "Hu_kgf": 6940.1, "FS_H": 1.8297, "caso": "curta", "comparacao_Broms_livro_Hu_curta_kgf": 5535.1}, "tolerancia": "1e-3 m em L; 0,5 kgf em Hu; 1e-3 em FS"}
{"id": "BM-ARG-tsb-2kPa", "fonte": "montado (sem resposta publicada)", "pagina": "-", "entrada": {"cu_kgf_m2": 203.94, "D_m": 0.8, "L_m": 5.0, "G_m": 1.5, "Hmax_kgf": 3448.2, "gamma_f": 1.1, "HR_kgf": 3793.02, "Mu_kgfm": 25214.10274681178}, "esperado": {"hipotese_planilha": 1, "Lmin_planilha_m": 9.995, "FS_L_planilha": 0.5002, "Lmin_planilha_sem_gf_duplo_m": 9.6192, "FS_L_sem_gf_duplo": 0.5198, "Lmin_mecanismo_exato_m": 9.6192, "FS_L_exato": 0.5198, "Hu_curta_kgf": 1388.0, "z_rotacao_m": 3.439, "FS_H_curta": 0.3659, "Mmax_sob_HR_kgfm": 13671.8, "Hu_longa_kgf": 5816.1, "Hu_kgf": 1388.0, "FS_H": 0.3659, "caso": "curta", "comparacao_Broms_livro_Hu_curta_kgf": 1107.0}, "tolerancia": "1e-3 m em L; 0,5 kgf em Hu; 1e-3 em FS"}
{"id": "BM-ARG-tcb-20kPa", "fonte": "montado (sem resposta publicada)", "pagina": "-", "entrada": {"cu_kgf_m2": 2039.43, "D_m": 1.0, "L_m": 4.0, "G_m": 1.8, "Hmax_kgf": 3448.2, "gamma_f": 1.1, "HR_kgf": 3793.02, "Mu_kgfm": 48973.45164052114}, "esperado": {"hipotese_planilha": 4, "Lmin_planilha_m": 3.0, "FS_L_planilha": 1.3333, "Lmin_mecanismo_exato_m": 2.3966, "FS_L_exato": 1.6691, "Hu_curta_kgf": 10120.2, "z_rotacao_m": 2.856, "FS_H_curta": 2.6681, "Mmax_sob_HR_kgfm": 8214.7, "Hu_longa_kgf": 16694.8, "Hu_kgf": 10120.2, "FS_H": 2.6681, "caso": "curta", "comparacao_Broms_livro_Hu_curta_kgf": 6188.5}, "tolerancia": "1e-3 m em L; 0,5 kgf em Hu; 1e-3 em FS"}
{"id": "BM-ARG-tcb-10kPa", "fonte": "montado (sem resposta publicada)", "pagina": "-", "entrada": {"cu_kgf_m2": 1019.72, "D_m": 1.0, "L_m": 4.0, "G_m": 1.8, "Hmax_kgf": 3448.2, "gamma_f": 1.1, "HR_kgf": 3793.02, "Mu_kgfm": 48973.45164052114}, "esperado": {"hipotese_planilha": 4, "Lmin_planilha_m": 3.0, "FS_L_planilha": 1.3333, "Lmin_mecanismo_exato_m": 3.4106, "FS_L_exato": 1.1728, "Hu_curta_kgf": 5060.1, "z_rotacao_m": 2.856, "FS_H_curta": 1.3341, "Mmax_sob_HR_kgfm": 9239.4, "Hu_longa_kgf": 14269.4, "Hu_kgf": 5060.1, "FS_H": 1.3341, "caso": "curta", "comparacao_Broms_livro_Hu_curta_kgf": 3094.3}, "tolerancia": "1e-3 m em L; 0,5 kgf em Hu; 1e-3 em FS"}
{"id": "BM-ARG-tcb-2kPa", "fonte": "montado (sem resposta publicada)", "pagina": "-", "entrada": {"cu_kgf_m2": 203.94, "D_m": 1.0, "L_m": 4.0, "G_m": 1.8, "Hmax_kgf": 3448.2, "gamma_f": 1.1, "HR_kgf": 3793.02, "Mu_kgfm": 48973.45164052114}, "esperado": {"hipotese_planilha": 1, "Lmin_planilha_m": 9.11, "FS_L_planilha": 0.4391, "Lmin_planilha_sem_gf_duplo_m": 8.8117, "FS_L_sem_gf_duplo": 0.4539, "Lmin_mecanismo_exato_m": 8.8117, "FS_L_exato": 0.4539, "Hu_curta_kgf": 1012.0, "z_rotacao_m": 2.856, "FS_H_curta": 0.2668, "Mmax_sob_HR_kgfm": 14279.6, "Hu_longa_kgf": 9139.1, "Hu_kgf": 1012.0, "FS_H": 0.2668, "caso": "curta", "comparacao_Broms_livro_Hu_curta_kgf": 618.8}, "tolerancia": "1e-3 m em L; 0,5 kgf em Hu; 1e-3 em FS"}
```

Resultado da conferência:

- **2ª hipótese**: planilha = mecanismo exato (3,5279 m; 5,2753 m; 5,0315 m). **Confere.**
- **1ª hipótese**: só confere sem o γf duplo de `B173` (9,6192 contra 9,9950 m; 8,8117 contra 9,1100 m).
- **4ª hipótese**: o atalho Lmín = 3D difere do exato e é contra a segurança quando a rampa ainda não mobilizou 9λ
  atrás (tsb 15 kPa: 2,816 > 2,4; tcb 10 kPa: 3,411 > 3,0).

#### Conta à mão passo a passo: BM-ARG-tsb-10kPa (2ª hipótese)

1. cu = 10 kPa = 1019,72 kgf/m²; D = 0,8 m; λ = cu·D = 815,776 kgf/m.
2. HR = 1,1 × 3448,2 = 3793,02 kgf.
3. A = 33·λ·D/2 = 33 × 815,776 × 0,8/2 = 10768,24 kgf > HR, então não é a 1ª hipótese.
4. f = (6/(7 × 1019,72))·(√(815,776² + 7 × 3793,02 × 1019,72/6) − 815,776) = 1,2270 m.
5. l = 7 × 1019,72 × 1,2270/3 + 2 × 815,776 = 4551,02 kgf/m.
6. yp = 1,2270 × (4 × 815,776 + 4551,02)/(3 × (2 × 815,776 + 4551,02)) = 0,51693 m.
7. M = HR·(G + f − yp) = 3793,02 × (1,5 + 1,2270 − 0,51693) = 8382,84 kgf·m.
8. m = 2,4 − 1,2270 = 1,1730 m; yq = 1,1730 × (2 × 4551,02 + 9 × 815,776)/(3 × (4551,02 + 9 × 815,776)) = 0,54062 m.
9. Q = A − HR = 6975,22 kgf; Q·yq + Q²/(18λ) = 3770,96 + 3313,37 = 7084,33 ≤ M = 8382,84 → 2ª hipótese.
10. h = √(6975,22²/(162 × 815,776²) + (8382,84 − 3770,96)/(9 × 815,776)) = √(0,45129 + 0,62817) = 1,03896 m.
11. Lmín = 2,4 − 6975,22/(9 × 815,776) + 2 × 1,03896 = 2,4 − 0,95004 + 2,07792 = **3,5279 m**; FS_L = 5/3,5279 = **1,417**.
12. Em força (a proposta do contrato), invertendo o mecanismo para L = 5 m:
    - ponto de rotação zr = 3,439 m;
    - **Hu_curta = 6940,1 kgf**;
    - Hu_longa (Mu = 25214,1) = 9020,9 kgf;
    - Hu = 6940,1 kgf e **FS = 6940,1/3793,02 = 1,830**.
    - Comparação: o Broms do livro (`hu_argila_curta`) dá 5535,1 kgf e FS = 1,459.

---

## 5. Dúvidas que só a engenheira decide

1. **Fonte.** O "Broms modificado" só existe na planilha `tubulao (2).xlsm`, sem referência. Aceita a planilha como
   fonte ("validado (planilha)") ou exige referência bibliográfica (por exemplo Broms 1964a, Poulos e Davis) antes
   de usar?
2. **Saída.** Manter FS = Lent/Lmín, como a planilha, ou FS = Hu/(γf·Hmáx), como o Broms do livro, com Lmín no
   detalhe? Os números são bem diferentes (tsb 10 kPa: 1,417 contra 1,830).
3. **Solo c–φ.** A planilha escolhe o material à mão em cada aba. Fazer como o `broms_livro` (argila se c > 0, areia
   se φ > 0, fica o menor), só argila quando c > 0, ou só quando φ = 0?
4. **γf duplo** em `B173` (1ª hipótese): corrigir (n = (HR − A)/(9λ)) ou reproduzir a planilha?
5. **Atalho Lmín = 3D** (3ª/4ª hipóteses): substituir pelo mecanismo exato? O atalho chega a ser contra a segurança
   (tcb 10 kPa: FS 1,333 na planilha contra 1,173 no exato).
6. **Estaca longa.** A planilha não verifica Mu. Incluir Hu_longa com `Mu_n1_kgfm` e ficar com o menor, como
   decidido para o Broms do livro? No tsb com 20 kPa a longa governa (FS 2,77 contra 3,66 da curta).
7. **Tubulão de estai.** Qual H e qual e (G) usar? A planilha não tem caso próprio.
8. **cu a partir de c.** Usar a coesão da tipificação diretamente como cu (como faz o `broms_livro`)? Aplicar a
   redução de Broms (cu de projeto = 0,75c; Velloso p. 384) ou só γf = 1,10?
9. **Seção 4 "Broms" da mesma planilha** (H sem γf, referência `$B$230` travada): é só uma curiosidade ou deve ser
   comparada com o `broms_livro` como outra versão "planilha"?
10. **Pasta e nome.** Colocar em `tombamento_cap15/broms_modificado` (reusa `comum`) mesmo sem vir do cap. 15, ou
    criar uma pasta própria?
11. **Ramo arenoso da seção "modificado".** É o Broms planilha com Kp sem arredondar. O autor modificado deve
    devolver `nao_aplica` em areia (sugestão) ou repetir esse ramo?
