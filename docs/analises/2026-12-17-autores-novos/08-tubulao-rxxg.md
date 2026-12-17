# Validação: planilha "09-CCCC-TUBULÃO - RXXg" × motores do programa (tubulão sem base e com base)

Data: 17/12. Nenhum arquivo do repositório foi alterado. Scripts, entradas e saídas ficam em
`C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/tubulao-rxxg/`.

Fora do escopo, como pedido: Décourt-Quaresma (aba DQ, seção "DQ c/ base"), Winkler e Broms modificado (seção 3a).

## 1. Como foi feito

1. **Valores da planilha**: o script `extrai_planilha.py` lê os valores em cache do .xlsm (openpyxl; as fórmulas array foram lidas pelo `.text`) e grava `rxxg_planilha_valores.json`.
2. **Compressão**: em todas as abas `B43 = "D&Q"`. Por isso as células de Terzaghi (B49:L56) e do semi-empírico (B57:L58) estão vazias (`""`/`"-"`) e o resumo F17/F23 mostra o FS do D&Q. Para comparar, `compara.py` refaz essas fórmulas em Python, termo a termo, com os dados de cada aba.
3. **Entradas do programa**: `monta_entradas.py` gera uma entrada por aba e por tipo (`entrada_rxxg_sem_base_T-*.json` e `entrada_rxxg_com_base_T-*.json`) e uma com os 5 solos (`*_T-I_a_V.json`). Elas usam o mesmo solo (γ, φ, c = cu, aderência = tcs), a mesma geometria (D, Db, Lent, rodapé 0,2 m, ângulo 60°, Gmín/Gmáx), as mesmas cargas (4 hipóteses de compressão e 4 de tração, todas C = T = 33 393 kgf, HT = 14 353 kgf, HL = 13 748 kgf), os mesmos materiais (fck 25, fyk 500, γc 2,2, γs 1,15, cobrimento 5) e γf = 1,1/1,1. O stub tem e_real = 999 mm, H = 669 mm, Hent = 2270 mm e nível 20 mm, o que dá e1 = 1679,93 mm, como P30.
4. **Execução**: `roda_motor.py` chama cada autor separadamente sobre o pacote do solo (modo `"pacotes"`), para que o erro de um autor não derrube os outros. Ele também roda `rodar()` completo e registra os erros. A saída fica em `rxxg_motor_saida.json`.
5. **Comparação**: o resultado está em `rxxg_tabela.md` (tabela completa, grandeza a grandeza) e em `rxxg_compressao_replica.json`.

Dados de cada aba:

| Aba | N | γ | φ | cu (kgf/m²) | tcs | D | Db | Lent c/b | L s/b | Gmín/Gmáx | Material tomb./fuste |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T-I | 20 | 1600 | 30 | 2000 | 0,30 | 1,0 | 2,0 | 7,0 | 5,5 | 0,4/1,54 | Arenoso/Arenoso |
| T-II | 15 | 1400 | 27 | 1600 | 0,25 | 0,6 | **6,7** | 7,5 | 8,0 | 0,3/1,8 | Argiloso/Coesivo |
| T-III | 10 | 1200 | 25 | 1200 | 0,20 | 1,0 | 2,0 | 7,5 | 5,51 | 0,4/1,54 | Argiloso/Coesivo |
| T-IV | 5 | 1000 | 22 | 800 | 0,15 | 1,0 | 2,0 | 7,5 | 5,51 | 0,4/1,54 | Argiloso/Coesivo |
| T-V | 3 | 1000 | 22 | 400 | 0,15 | 1,0 | 2,0 | 7,5 | 5,51 | 0,4/1,54 | Argiloso/Coesivo |

Todas as abas são "Categoria 2", sem água e sem sobrecarga. Na T-II, `L8 = Inputs!G182` aponta para o "Lf" do solo I, o que dá Db = 6,7 m para D = 0,6 m. É um erro de vínculo da planilha. A entrada reproduz esse valor mesmo assim.

## 2. Tabela por aba × verificação (FS; diferença = motor/planilha − 1)

| Verificação | T-I | T-II | T-III | T-IV | T-V |
|---|---|---|---|---|---|
| **Arrancamento s/ base** (O116 = F24) | 2,325 / 2,33 (+0,20%) | 2,462 / 2,46 (−0,08%) | 1,593 / 1,59 (−0,20%) | 1,228 / 1,23 (+0,16%) | 1,047 / 1,05 (+0,30%) |
| **Arrancamento c/ base, cat. 2 localizada** (H149 = F18) | 7,361 / 7,36 (−0,02%) | 82,98 / 82,98 (0,00%) | 5,395 / 5,40 (+0,09%) | 4,100 / 4,10 (−0,01%) | 3,615 / 3,62 (+0,14%) |
| Arrancamento c/ base, outros ramos (B116 / H126 / B142 / B154): sem equivalente no motor | 2,46 / 3,56 / 6,95 / 8,51 | 16,3 / 7,17 / 20,1 / 18,0 | 2,03 / 2,95 / 5,15 / 5,85 | 1,72 / 2,40 / 3,85 / 4,18 | 1,64 / 2,20 / 3,34 / 4,18 |
| **Tombamento Broms planilha, não-coesivo, s/ base** (I224) | 2,594 / 2,59 (−0,17%) | 2,673 / 2,67 (−0,10%) | 1,605 / 1,60 (−0,28%) | 1,193 / 1,19 (−0,23%) | 1,193 / 1,19 (−0,23%) |
| **Tombamento Broms planilha, não-coesivo, c/ base** (B224) | 4,409 / 4,41 (+0,02%) | 2,321 / 2,32 (−0,03%) | 3,156 / 3,16 (+0,14%) | 2,346 / 2,35 (+0,18%) | 2,346 / 2,35 (+0,18%) |
| Broms seção 4, Lreq (B232) × motor (mesma equação) | 6,59 / 6,587 | 9,15 / 9,152 | 8,74 / 8,740 | 11,25 / 11,247 | 18,34 / 18,339 |
| Broms seção 4, FS = Lent/Lreq s/b ; c/b (B234 ; B233) | 0,835 ; 1,062 | 0,874 ; 0,820 | 0,630 ; 0,858 | 0,490 ; 0,667 | 0,300 ; 0,409 |
| Motor `broms_livro`, FS = Hu/(γf·H), s/b ; c/b | 0,556 ; 0,556 (estaca longa) | 0,205 ; 0,205 (longa) | 0,379 ; 0,526 | 0,253 ; 0,464 | 0,126 ; 0,232 |
| **Compressão Terzaghi s/ base**, réplica I55/I48 (FS = σadm,adot/σsol) | σsol < 0 (−0,16) nos dois | 2,84 / 4,52 (+59%: teto de 6) | 2,35 / 2,38 (+1,3%) | 0,87 / 0,88 (+1,3%) | 0,76 / 0,77 (+1,3%) |
| σadm s/ base (sem teto) | 11,95 / 12,11 (+1,35%) | 9,43 / 9,54 (+1,17%) | 4,78 / 4,83 (+1,05%) | 2,72 / 2,75 (+1,06%) | 2,40 / 2,42 (+1,04%) |
| **Compressão Terzaghi c/ base**, réplica B55/B48 | 40,2 / 24,7 (−38,6%) | 11,1 / **erro** (L < 1,5 Db) | 9,51 / 6,68 (−29,8%) | 3,78 / 3,06 (−18,9%) | 3,43 / 2,78 (−19,0%) |
| σsol c/ base (kgf/cm²) | 0,149 / 0,60 | 0,541 / — | 0,631 / 0,93 | 0,931 / 1,16 | 0,931 / 1,16 |
| σadm c/ base (sem teto) | 14,59 / 14,79 (+1,34%) | 10,19 / — | 6,14 / 6,21 (+1,14%) | 3,51 / 3,55 (+1,03%) | 3,19 / 3,22 (+1,02%) |
| Compressão semi-empírica s/ b ; c/ b, réplica I57 ; B57: **sem autor no motor** | −41,7 ; 44,6 | 2,36 ; 9,25 | 1,64 ; 5,29 | 0,53 ; 1,79 | 0,32 ; 1,07 |
| **Estribos N2**: VRd2 / Vc / Vsw(Ø6,3 c/15) | −0,32% / −0,03% / 0,00% | planilha 91 417 / 16 159 / 8 945; motor: **erro** | −0,32% / −0,03% / 0,00% | idem T-I | idem T-I |
| N2: estribo e FS | Ø6,3 c/15, FS 2,835 / Ø6,3 c/10, FS 3,19 | Ø6,3 c/15, FS 1,148 / nenhuma combinação | igual T-I | igual T-I | igual T-I |
| N2: Asw/Asw,mín (B293), sem verificação no motor | 0,365 | 0,608 | 0,365 | 0,365 | 0,365 |
| **N1**: Md compressão (B247), kgf·m | −2 610 / 3 794 | 22 001 / 13 281 | 17 036 / 2 853 | 30 797 / 7 790 | 68 900 / 7 790 |
| N1: As calculada (planilha B255 ; B272) / motor | 0 ; 0 / 10,54 | 0 ; 35,40 / 21,98 | 0 ; 19,07 / 10,04 | 0 ; 27,58 / 12,67 | 0 ; 52,22 / 12,67 |
| **N1: armadura adotada** (G246/H247) | 26Ø12,5 = 31,91 / igual | 29Ø12,5 = 35,59 / 18Ø12,5 = 22,09 (−37,9%) | 26Ø12,5 / igual (As,mín) | 26Ø12,5 / igual (As,mín) | 43Ø12,5 = 52,77 / 26Ø12,5 = 31,91 (−39,5%) |

Em cada célula o formato é "planilha / motor". As duas verificações já validadas (arrancamento e Broms não-coesivo) fecham em até 0,3% nas 5 abas e nos 2 tipos. A sobra é arredondamento.

## 3. Divergências e causas

Em cada item: a fórmula da planilha (com a célula), a fórmula do motor (com o arquivo e a função), o tipo de diferença e a comparação com a planilha validada antiga (dumps `xls/tubulao.txt` e `xls/tubulao_base.txt`).

### Compressão

**C1. Nq com constantes aproximadas.** Arredondamento, causado por um erro (regressão) da RXXg.
- RXXg B49/I49: `(2.7^(3.14*TAN(RADIANS($B$12))))*((TAN(RADIANS(45+($B$12/2))))^2)`.
- Motor (`fatores_solo()` em `motor/tubulao_sem_base.py` e `tubulao_com_base.py`): `exp(π·tanφ)·tan²(45+φ/2)`, com tanφ arredondado a 6 casas (1º solo) ou 4 (os demais).
- A planilha antiga (Inputs!B42) usava `ROUND(EXP(PI()*B48)*…,6)`, igual ao motor. A RXXg trocou e por 2,7 e π por 3,14.
- Efeito: σadm da RXXg fica 1,0 a 1,35% abaixo. O motor está correto.

**C2. Teto de 6 kgf/cm² no σadm.** Critério novo da RXXg.
- RXXg B56/I56: `IF(B55>6,6,B55)`.
- Não existe na planilha antiga (B97/B107) nem no motor (`calc_tsb_compressao_terzaghi`, `calc_tcb_compressao_terzaghi`).
- Efeito: muda o FS sempre que σadm > 6 (T-I, T-II s/ base, T-III c/ base). Para adotar, é preciso decidir e acrescentar ao motor.

**C3. Trecho sem atrito no tubulão com base.** Diferença de método/parâmetro; a fórmula mudou entre versões.
- RXXg B48: `(L23 + γf·C − 3.14·D·(Lent − 1.5·D)·10000·tcs) / (3.14·Db²/4·10000)`, ou seja, desconta **1,5·D do fuste**.
- Motor (`motor/autores/tubulao_com_base/compressao_terzaghi/calculo.py`): `trecho_atrito = L − 1.5·Db`, e lança erro se L < 1,5·Db (é o caso da T-II).
- A planilha antiga (Inputs!B106) usava `(Lb+La+Lf) − Db·1.5`, como o motor.
- Efeito: a RXXg considera mais atrito, por isso o σsol dela é 25% a 300% menor e o FS 19% a 39% maior que o do motor. A versão nova é menos conservadora. É preciso confirmar com o autor da planilha qual trecho vale.

**C4. FS de Terzaghi com #REF!.** Erro da planilha.
- O ramo Terzaghi de F17/F23 é `#REF!`, e não há linha de FS para Terzaghi (B57 só existe para o semi-empírico).
- Com `B43 = "Terzaghi"`, o resumo daria #REF!. Os FS da tabela são σadm,adot/σsol calculados pela réplica.
- B55 também usa `IF($B$28="Não",1,"1,3")`: a majoração é um texto, que só funciona por coerção de locale.

**C5. Peso próprio com 3,14.** Arredondamento.
- RXXg L19:L24 usa 3,14 no lugar de π; M22/M23 já usam PI().
- Efeito: o peso do tubulão com base fica 0,05% menor que o do motor (`Geometria.volume_concreto_m3`).
- Na T-I a altura do alargamento sai igual: RXXg L5 `ROUNDUP(…,1)` e motor/planilha antiga `CEILING.MATH(…,0.05)` dão 0,7. Podem divergir com outros diâmetros.

**C6. Semi-empírico.** É uma fórmula nova na RXXg e o motor não tem autor para ela.
- A fórmula é B58/I58 `=$B$5/3` (kgf/cm²) e o FS é B57/I57 `σadm/σsol`.
- Ela equivale a σadm = N/30 MPa (≈ N/3 kgf/cm²; o valor exato seria N/2,94). É a regra semi-empírica para tubulões apresentada por Alonso, que define N como o NSPT médio no bulbo abaixo da base. Na tela, o chip "Alonso" do tubulão com base está "aguardando".
- **O N não vem da aba SPT.** B5 é um IFS sobre a classe do solo (`Inputs!G158:K158`): o limite inferior da faixa NSPT da tipificação. I: ≥ 20 → 20; II: 15–19 → 15; III: 10–14 → 10; IV: 5–9 → 5; V: 3–4 → 3.
- A aba SPT só alimenta o D&Q (DQ/Inputs DC:EA). Nenhum template referencia `SPT!`.
- O σsol é o mesmo do Terzaghi (B48/I48), então herda a diferença C3.
- A planilha aplica a regra também ao tubulão sem base ("Semi-empírico2"), onde não há base para o bulbo.

### Arrancamento (Grenoble/Biarez)

**A1. Sem base (O116) e com base, cat. 2 localizada (H149).** O método é o mesmo; as diferenças são de arredondamento.
- Sem base: O115 `π·D·L·(c·Mc + γ·L·Mφγ + q0·Mq) + M22`. É igual a `calc_tsb_arrancamento_biarez`.
- Com base: H148 `H137 (base: (Db²−D²)π/4·m·M·(γ·L'f·tanφ + c)) + H146 (fuste, comprimento L'f = Lf + La/2) + L22`. É igual a `calc_tcb_arrancamento_biarez` (modelo TB) e igual à planilha antiga (B143 + B152 + B82).
- O que resta: a RXXg tirou os ROUND(…,4) dos coeficientes que a planilha antiga e o motor mantêm; o motor arredonda o FS a 2 casas; e há o 3,14 do L22 (+0,05% no Pp).
- Diferença máxima de 0,3%. **Fecha.**

**A2. Categorias.** Erro da planilha; a categoria 1 não tem equivalente no motor.
- O teste de profundidade crítica L26 é `IF(AND($B$5=Inputs!$BT$83, …` e compara o **Nspt (B5)** com o texto "Categoria 1/2". Deveria comparar B6.
- Por isso L26 sempre dá "D > Dc", e os ramos generalizados (E104 cat. 1, E130 cat. 2 argila, E145 cat. 2 areia, J151 D = Dc) nunca entram. O F18 só pode ser H126 (cat. 1) ou H149 (cat. 2).
- Na "Categoria 2" usada nas 5 abas, F18 = H149, que é o modelo do motor.
- A categoria 1 (H126: base de Biarez rasa com Mq/Mc/Mf+Mg até Dc, mais fuste, mais Pp, mais PS do L24) e os ramos generalizados não existem no motor. Os valores ficam na tabela como informação.
- No tubulão sem base a categoria não muda nada.

**A3. Outros defeitos da RXXg nesta seção.** Nenhum afeta o FS adotado.
- H143 (Mqf) usa `TAN(RADIANS(H138))`, ou seja, D/Rf tratado como ângulo. O defeito já existia na planilha antiga (B149) e é inócuo enquanto q0 = 0 (B99 = "Não").
- O bloco O118:O142, rotulado "TUBULÃO SEM BASE", é um resumo do tubulão **com** base. Com K130 = "OK", O141/O142 pegam B153/B154 (areia generalizada) no lugar de H148/H149: mostram 8,51 na T-I quando o F18 é 7,36.
- Em compensação, B153 (areia generalizada) agora soma pesos (L22 + L24). A planilha antiga (B163) somava B74, que é um comprimento. A RXXg corrigiu isso.

**A4. φ e cu juntos.** Mesmo critério nos dois lados.
- A planilha usa cu (B13) como c em Terzaghi, em Biarez e na base. O motor usa `coesao_kgf_m2` nos mesmos termos.

### Tombamento

**T1. Broms da planilha, ramo "Solos não-coesivos" (B220:B224 / H220:I224).** Mesmo método, diferença de arredondamento.
- Md = γf·máx(HRC, HRT)·(Lent + Gmáx) e Mr = ½·γ·D·L³·Kp, iguais a `calc_tsb/tcb_tombamento_broms_planilha` e à planilha antiga (B114/B115, B120/B121).
- O Kp é exato na RXXg (B221 = 2,99999…) e arredondado a 3 casas no motor e na planilha antiga. O motor ainda arredonda Md, Mr e FS.
- Diferença ≤ 0,3%. **Fecha.** O cu é ignorado dos dois lados.
- Fora do escopo, mas afeta o resumo: B158 = "Argiloso" não bate com a lista "Coesivo"/"Arenoso" (Inputs!BU58/BU59). Então F19/F25 caem no B224 (areia) mesmo nas abas II a V.

**T2. Seção 4 "Broms" (B229:B234).** O equilíbrio é o mesmo do motor; a definição de FS é diferente. Seção nova (não existe na planilha antiga).
- Planilha: f = H/(9·cu·D), g = √(4H(G + 1,5D + 0,5f)/(9·cu·D)), Lreq = ROUND(1,5D + f + g; 2) e FS = Lent/Lreq.
- É a mesma equação de `hu_argila_curta` (eqs. 15.83–15.85) em `motor/autores/tombamento_cap15/broms_livro/calculo.py`. O Lreq resolvido com a equação do motor bate com B232 em todas as abas (6,587 contra 6,59; a diferença é o ROUND).
- Diferenças de **método**:
  - (a) a planilha define o FS por comprimento (Lent/Lreq); o motor, por força (Hu/(γf·H));
  - (b) a planilha usa H **sem γf** (`MAX(F8,F13)`);
  - (c) a planilha usa só cu; com φ > 0 e cu > 0, o motor toma o menor entre areia e argila;
  - (d) o motor verifica a estaca longa com o Mu da N1, que governa nas T-I e T-II;
  - (e) a planilha usa o mesmo Lreq para com e sem base e só troca o Lent (L13 ou M13).
- Exemplo, T-I com base: a planilha dá 1,06 (passa) e o motor 0,56 (não passa).

### Estribos N2

**E1. VRd2 −0,32% e Vc −0,03%.** Arredondamento.
- RXXg B281 `ROUND(fck/γc,0)` = 114 kgf/cm². O motor (`Materiais.fcd_mpa`, ROUND de 3 casas) usa 113,64.
- O Vc difere pelo arredondamento do fctk no motor.
- O Vsw é idêntico. A planilha antiga usava o fcd nomeado, com o mesmo resultado do motor.

**E2. Critério de escolha.** Diferença de método.
- A planilha fixa Ø6,3 c/15 (entradas H280/J280, como a planilha antiga em B287/B288) e aceita VRd3 = Vc + Vsw ≥ Vd (B287).
- `calc_tub_estribos_n2` exige **Vsw > Vd sozinho** e escolhe a combinação mais leve.
- Resultado:
  - T-I e III a V: o motor adota Ø6,3 c/10 (FS 3,19), contra 2,835 da planilha.
  - T-II (D = 0,6): o motor falha com "Nenhuma combinação…" e derruba o solo inteiro no `rodar()`, enquanto a planilha dá FS 1,148.
  - Se a entrada travar Ø6,3 c/15 como a planilha, o motor falha em todas as abas.

**E3. Armadura mínima de estribo.** Verificação nova na RXXg; o motor não a faz.
- RXXg B290:B293: ρw,mín = 0,2·fctm/fywk com bw = D, e Asw/Asw,mín = 0,36 (T-II: 0,61). **Não atende.**
- A planilha antiga calculava o As,mínima (B293), mas não comparava. O motor não verifica.
- Com Ø6,3 c/10 (6,23 cm²/m contra 10,26 cm²/m) o motor também não atenderia. É uma lacuna do motor em relação à NBR 6118 (17.4.1.1.1).

### Armadura do fuste N1

**N1a. γf dentro da raiz.** A fórmula mudou entre versões.
- RXXg B247: `B246·(Gmáx + 0.545·√(B246/(γ·D·Kp))) − B245·e1`, com B246 = γf·HRC **dentro da raiz**.
- Planilha antiga (Inputs!B203) e motor (`momento_no_fuste()` em `motor/autores/tubulao/estrutura_comum/calculo.py`): `γf·H·(G + 0,545·√(H/(γ·D·Kp))) − γf·V·e`, com H **sem γf** dentro da raiz.
- T-I: −2 610 contra −3 794 kgf·m. Conferido: com γf dentro da raiz o motor também daria −2 611.
- A RXXg é coerente com majorar a ação antes do modelo não linear. É preciso decidir qual adotar.

**N1b. Material "Coesivo" (abas II a V).** Diferença de método.
- B247 usa o braço de Broms modificado (B174−B175 / B190−B192). O motor sempre usa o braço de areia (0,545·√ com Kp) e ignora o cu.
- Efeito: o Md da planilha sai 1,7× a 8,8× maior, e a armadura adotada também (T-II: 35,59 contra 22,09 cm²; T-V: 52,77 contra 31,91 cm²).
- Depende da integração do Broms modificado na N1.

**N1c. Erros da RXXg no As calculado.**
- B253 (ω da compressão) tem 0 digitado, então B255 = 0 sempre.
- B270 (ω da tração) lê o ábaco em G334/G376, que dá `#REF!` na T-I; o IFERROR devolve 0. Com Td = 36,7 tf de tração pura, o mínimo seria 8,45 cm².
- O resultado coincide com o do motor (I, III, IV) só porque o As,mín de 0,4% (B256, igual ao motor) governa.
- F253/F270 = 1,1 multiplicam o ω da planilha. O motor não tem esse fator.

**N1d. Envoltória do motor.**
- `calc_tub_armadura_fuste_envoltoria` usa a envoltória N×M, M1d,mín e 2ª ordem (T-II: λ = 45,7 > λ1, M2d = 1 436). A planilha usa ábaco e não faz 2ª ordem.
- O autor informativo `armadura_fuste_abaco` do motor falha com μ < 0 na T-I ("Ponto fora do ábaco"), porque não usa |μ|. É um defeito menor do motor.

**N1e. e1.** Diferença desprezível.
- RXXg P30 = Inputs!C122 sem truncar (149,3273%); o motor trunca a inclinação em 3 casas (149,327%). Dá 1679,933 contra 1679,929 mm.

### A RXXg é mais nova que a planilha validada?

Sim. Em relação a `tubulao.xlsm`/`tubulao_base.xlsm`, a RXXg:
- **Acrescenta**: as abas por tipo de solo (TEMPLATE), D&Q, categoria 1 e os ramos generalizados do arrancamento, Broms seção 4 (argila), Broms modificado, o semi-empírico, o teto de σadm em 6, o ramo coesivo no Md da N1 e a verificação Asw,mín.
- **Muda fórmulas**: γf dentro da raiz no Md (N1a), atrito com 1,5·D em vez de 1,5·Db (C3), tira os ROUND(…,4) do Biarez e corrige o B163 → B153.
- **Regride**: 2,7/3,14 no Nq (C1), 3,14 nos volumes, #REF! no FS de Terzaghi e no ábaco 5.2/5.4, ω da compressão travado em 0, L26 testando B5 e o vínculo L8 da T-II.

## 4. Entradas JSON (exercícios de validação)

Todas ficam em `C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/tubulao-rxxg/`:
- `entrada_rxxg_sem_base_T-I_a_V.json` e `entrada_rxxg_com_base_T-I_a_V.json`: os 5 solos (ordem 0 a 4), para o `rodar()` de `motor/tubulao_sem_base.py` e `motor/tubulao_com_base.py`.
- `entrada_rxxg_sem_base_T-{I..V}.json` e `entrada_rxxg_com_base_T-{I..V}.json`: um solo por arquivo.

Premissas das entradas:
- Barra longitudinal só Ø12,5 (igual a I246).
- Estribos Ø6,3/Ø8 com espaçamento de 10 ou 15 cm (com só Ø6,3 c/15, como a planilha, o motor falha; ver E2).
- `profundidade_tensao_admissivel = "total"` (a planilha usa Lent, L13).
- Rodapé 0,2 m e ângulo de 60°.
- Valores esperados da planilha em `rxxg_planilha_valores.json`; réplica da compressão em `rxxg_compressao_replica.json`.
- Para virar exercício: com a T-II o `rodar()` falha (com base: L < 1,5·Db; sem base: N2). Use a T-II só com os autores isolados, ou corrija o Db da planilha.

Scripts: `extrai_planilha.py`, `monta_entradas.py`, `roda_motor.py`, `compara.py` e `cel.py` (inspeção de células; mostra fórmula e valor).

## 5. Resumo

1. O arrancamento sem base (O116) e com base, categoria 2 localizada (H149 = F18), fecha em ≤ 0,3% nas 5 abas. O Broms da planilha, ramo não-coesivo (B224/I224), também fecha em ≤ 0,3%. A sobra vem do Kp exato contra 3 casas, do 3,14 e dos ROUND do motor.
2. Na RXXg, L26 testa o Nspt (B5) no lugar da categoria (B6). Por isso os ramos generalizados nunca entram, e o F18 cai no modelo TB do motor. A categoria 1 (H126) não existe no motor.
3. A compressão está desligada nas 5 abas (B43 = "D&Q"); o FS de Terzaghi no resumo é #REF!. Pela réplica, o σadm da RXXg fica 1,0 a 1,35% abaixo do motor porque ela usa 2,7^(3,14·tanφ); a planilha antiga usava EXP(PI()), como o motor. A RXXg também limita o σadm a 6 kgf/cm².
4. No tubulão com base, a RXXg desconta o atrito em 1,5·D (fuste), onde a planilha antiga e o motor usam 1,5·Db. O FS da RXXg sai 19% a 39% maior, e o motor recusa a T-II (L < 1,5·Db).
5. O semi-empírico é σadm = N/3 kgf/cm² (≈ N/30 MPa, regra para tubulões de Alonso). O N vem da faixa NSPT da classe do solo (Inputs!G158:K158: 20, 15, 10, 5, 3), não da aba SPT. O motor não tem esse autor.
6. A seção 4 da planilha (Broms, argila) resolve o mesmo equilíbrio que o `hu_argila_curta` do motor: o Lreq é idêntico. Mas o FS da planilha é Lent/Lreq, sem γf, só com cu e sem verificar a estaca longa. O motor usa Hu/(γf·H) e o menor entre areia e argila, por isso dá FS bem menores.
7. Nos estribos, VRd2, Vc e Vsw batem (−0,32%, −0,03% e 0%). O critério é diferente: a planilha aceita Vc + Vsw com Ø6,3 c/15 fixo; o motor exige Vsw > Vd e adota c/10 (na T-II não acha solução).
8. A RXXg passou a verificar Asw,mín, e ele não atende (0,36). O motor não faz essa verificação.
9. Na N1, a RXXg põe γf dentro da raiz do braço (Md −2 610 contra −3 794 na T-I). Com material coesivo, ela usa o braço do Broms modificado, e o As fica 1,6× maior nas T-II e T-V.
10. Ainda na N1, a RXXg tem ω da compressão travado em 0 e o ábaco da tração em #REF! (T-I). O As adotado só coincide (26Ø12,5) porque o As,mín governa.
11. Erros de vínculo da RXXg: Db da T-II = Inputs!G182 (6,7 m); B158 "Argiloso" fora da lista; o resumo O141/O142 aponta para a célula errada; e o Mqf (H143) usa D/Rf como ângulo, defeito herdado e inócuo enquanto q0 = 0.
12. Decisões para a usuária: teto de 6 kgf/cm²; 1,5·D ou 1,5·Db; γf dentro ou fora da raiz; critério do N2 (Vsw > Vd ou VRd3); incluir Asw,mín no motor; FS de Broms (comprimento ou força).
13. As entradas JSON equivalentes (10 individuais e 2 com os 5 solos) e os scripts estão na pasta `validacao/tubulao-rxxg/`.
