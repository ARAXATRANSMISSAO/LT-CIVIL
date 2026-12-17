# Alonso: compressão (tensão admissível pelo SPT) em sapata, tubulão sem base e tubulão com base

Análise apenas. Nada foi alterado no repositório.

**Fonte principal:** U. R. Alonso, *Exercícios de Fundações*, 2ª ed. (Blucher, 2010). Arquivo:
`2.0/referencia/Alonso_Exercicios-de-fundaoes-2ed-alonsopdf-pdf-free.pdf`.
Nas citações, "PDF p.X" é a página do PDF e do txt; "liv. p.Y" é o número impresso no livro. A diferença é de 11 páginas
(PDF = liv. + 11). Conferi as fórmulas nas imagens das páginas, renderizadas com PyMuPDF. A 1ª ed. (1983, `Livro
Exercicios de fundações - Alonso.pdf`, txt p.56–57 e 61–62) traz o mesmo texto. O OCR dela é ruim, mas as fórmulas
SPT/50 e SPT/30, o limite "SPT ≤ 20" e o exercício 7 coincidem.

**Planilhas ARAXA:** o `grep -i alonso` em `scratchpad/xls/*.txt` (BLOCO ANCORADO, VIGA L, sapata, tubulao,
tubulao_base) não achou nada. A única referência é o livro.

---

## 1. O método no livro

### 1.1 O que o livro chama de método

No capítulo 4, "Capacidade de carga", item 4.1 ("Alguns métodos para estimar a capacidade de carga"), o livro lista
métodos numerados para fundações rasas e para tubulões. O método pelo SPT médio é o único que não vem atribuído a outro
autor (Terzaghi, Skempton, NBR 6122, Aoki-Velloso e Décourt-Quaresma aparecem com nome). É este o método que o programa
chama de "Alonso". O livro não usa a expressão "método de Alonso" para ele. Só a Tabela 4.7 (estacas, coeficientes
K e α para São Paulo) diz "proposto por Alonso".

Os outros métodos do mesmo capítulo, em uma linha cada (não são de Alonso):
- prova de carga em placa: σs = σR/2 ou σs ≤ σ25/2 e σs ≤ σ10 (PDF p.106–108, liv. p.95–97);
- Terzaghi, com FS = 3 e N' e 2/3·c na ruptura local (PDF p.108–109, liv. p.97–98);
- Skempton, para φ = 0 (PDF p.110–112, liv. p.99–101);
- pressão de pré-adensamento, σs = pa, para argilas (PDF p.112, liv. p.101);
- estacas: prova de carga (NBR 6122), Aoki-Velloso e Décourt-Quaresma (PDF p.113–117).

### 1.2 Sapatas (fundações rasas): "4º Método", PDF p.112, liv. p.101

Texto, conferido na imagem da página:

> "4.º Método: Com base no valor médio do SPT (na profundidade de ordem de grandeza igual a duas vezes a largura estimada
> para a fundação, contando a partir da cota de apoio), pode-se obter a tensão admissível por
> **σs ≅ SPT(médio) / 50 (MPa)**.
> A fórmula acima vale para valores de SPT ≤ 20."

O capítulo 5 repete a mesma expressão (PDF p.128, liv. p.117, item 5.2.1): "σs = (SPT)médio/50, para solos com SPT ≤ 20".

- **Unidade:** σs em MPa, com o SPT em golpes.
- **Validade:** SPT ≤ 20, o que dá no máximo σs = 0,4 MPa. O livro não fixa limite inferior.
- **Faixa do SPT médio:** da cota de apoio até a cota de apoio + 2·B, sendo B a largura estimada da sapata. A largura é
  incógnita, por isso o exercício 7 itera.
- **Tipo de média:** o livro não define. No exercício 7 é "da ordem de 15", a partir da inspeção dos valores
  (uma média aritmética arredondada).
- **Fator de segurança:** a fórmula já dá a tensão admissível. O livro não aplica FS sobre ela.
- **Profundidade de assentamento:** não entra na fórmula. Só num exercício proposto (PDF p.139, ver 4.2) o livro soma
  a pressão efetiva do solo escavado.

### 1.3 Tubulões: "3º Método", PDF p.112–113, liv. p.101–102

> "3.º Método: Com base no valor médio do SPT (na profundidade da ordem de grandeza igual a duas vezes o diâmetro da base,
> a partir da cota de apoio da mesma).
> **σs ≅ SPT(médio) / 30 (MN/m²)**.
> Esta fórmula aplica-se para SPT ≤ 20 e devem ser acertados os valores fora da média."

O capítulo 5 repete (PDF p.131, liv. p.120): "σs = (SPT)médio/30 (MPa) para solos com SPT ≤ 20". Logo antes, a mesma
página recomenda limitar o diâmetro da base a 4 m.

- **Unidade:** MPa (MN/m²).
- **Validade:** SPT ≤ 20, o que dá no máximo σs ≈ 0,667 MPa.
- **Faixa do SPT médio:** da cota de apoio da base até a cota de apoio + 2·Db.
- **Valores fora da média:** a frase "devem ser acertados os valores fora da média" não diz como fazer o acerto.
- **Atrito lateral:** os tubulões "são fundações profundas em que se despreza a carga proveniente do atrito lateral"
  (PDF p.112, liv. p.101).
- **Peso próprio e atrito na área da base:** "tanto o peso próprio do tubulão quanto o atrito lateral entre o fuste e o
  terreno são desprezados. Assim, a área da base será **Ab = P/σs**", com base circular **D = √(4P/(π·σs))**
  (PDF p.53, liv. p.42).

### 1.4 Critério de verificação da sapata com momento: PDF p.23, liv. p.12

Este critério é da própria verificação, não do SPT, e é o que o programa precisa:

- e = M/N, com e ≤ a/6 (dentro do núcleo central);
- σmáx,mín = (N/A)·(1 ± 6e/a);
- **σmáx ≤ 1,3·σs** e **(σmáx + σmín)/2 ≤ σs**.

Nos exercícios o livro despreza o peso próprio da sapata ou do bloco ("Desprezar o peso próprio", PDF p.23 e p.118).

### 1.5 Outras fontes, uma linha cada

- **Velloso & Lopes:** não trazem SPT/50 nem SPT/30. Citam Alonso só para estacas (SPT-T, PDF p.288) e para o
  dimensionamento estrutural de sapatas (p.147).
- **"Fundações para LT – Dimensionamento e Execução":** não traz a correlação. Tem só regras de leitura do NSPT, p.44.
- **"Fundações de Torres de LT" (2004), PDF p.114–115:** traz outra correlação, que não é de Alonso. São qa = N/40 MPa
  para argilas e siltes, N/50 para areias finas (e silte micáceo) e 3N/100 para areias grossas, com 5 ≤ N ≤ 20 (em LT
  aceita-se N ≥ 4 em torres de suspensão). N é a média ponderada num trecho de 2·B abaixo da fundação. Pode virar um
  autor à parte, mas não é Alonso.

---

## 2. Como ficaria a verificação no programa

### 2.1 Conversão para as unidades do programa (kgf/cm²)

1 MPa = 10,197 kgf/cm².
- Sapata: σadm = N/50 MPa = **0,20394·N kgf/cm²** (cerca de N/4,9). Com N = 20, σadm = 4,08 kgf/cm².
- Tubulão: σadm = N/30 MPa = **0,33991·N kgf/cm²** (cerca de N/2,94). Com N = 20, σadm = 6,80 kgf/cm².

### 2.2 Sapata

Proposta: aproveitar as solicitações que o maestro já calcula por hipótese (`sigma_media`, `sigma_borda`) e trocar só o
σadm.
- σadm,Alonso = 0,20394·N̄ (kgf/cm²).
- **FS = mín(σadm/σméd ; 1,3·σadm/σborda)**, o mesmo formato de `sapata_fs_compressao_terzaghi`. Isso bate com o
  critério do livro (σmáx ≤ 1,3σs e média ≤ σs).
- Atende se FS ≥ 1.

Como o σadm já é admissível, o "FS" do programa é na verdade a folga (σadm/σatuante), na mesma convenção do Terzaghi
atual. Também se pode mostrar a utilização = 1/FS.

### 2.3 Tubulão com base

- σadm,Alonso = 0,33991·N̄ (kgf/cm²), com N̄ tomado de −L até −(L + 2·Db).
- **Pelo livro:** FS = σadm·Ab / Catuante. Para Alonso, Catuante = P: sem peso próprio e sem atrito.
- **Programa atual:** σsol = (γf·C + PfM − Ql)/Ab. Se se mantiver a solicitação do maestro, tira-se o −Ql: o livro
  despreza o atrito. O que fazer com o PfM é uma dúvida (ver seção 5).

### 2.4 Tubulão sem base

O mesmo do tubulão com base, com Db = D do fuste e A = π·D²/4. O livro não trata de tubulão sem base nesse item (fala
sempre em "diâmetro da base"). Usar D do fuste é uma extrapolação natural, mas precisa do aval da engenheira.

### 2.5 Dados que o método exige

| Dado | O programa tem? |
|---|---|
| SPT médio no bulbo (2B ou 2Db abaixo da cota de apoio) | **Em parte.** O solo típico tem só a faixa NSPT inf./sup., sem profundidade. A tipificação tem o NSPT metro a metro por sondagem (`torres[].nspt = [{prof_m, golpes}]`, golpes pode ser texto, por exemplo "impenetrável"), mas a sondagem não chega ao pacote do autor. |
| Largura B da sapata e Db do tubulão | Sim (`geometria`). |
| Cota de apoio (L) | Sim. |
| Carga vertical e momentos (σméd e σborda da sapata) | Sim. |
| c, φ, γ, Nc, Nq, Nγ | Não são necessários. |
| Nível d'água ou submerso | Não são necessários (o método não usa). |

### 2.6 Decisão pendente: de onde vem o N̄

1. **Faixa do solo típico (NSPT inf./sup.).**
   - **Inferior:** é o mais conservador, coerente com uma tipificação que cobre várias torres.
   - **Média (inf+sup)/2:** a mais próxima do "SPT médio" do livro, mas pode ser contra a segurança nas torres com o NSPT
     no limite inferior.
   - **Superior:** contra a segurança.
   - Em qualquer caso a faixa não depende da profundidade: o "bulbo de 2B" perde sentido e o resultado é o mesmo para
     qualquer B ou L.
   - Falta definir o que fazer se a faixa não estiver preenchida (null): `nao_aplica`?
2. **NSPT metro a metro da sondagem da torre.** É fiel ao livro (média de cota de apoio até cota + 2B), mas depende de
   várias coisas:
   - o pacote passar a receber a sondagem, mudando o contrato (`solo` ou um campo novo, por exemplo `sondagem`);
   - definir que sondagem se usa por solo típico: o verificado em cada torre, ou a pior sondagem entre as torres desse
     tipo;
   - tratar textos ("impenetrável", "50/15", "P");
   - decidir se a leitura na cota de apoio entra na média.
   - Também falta decidir o que fazer quando a sondagem acaba antes de L + 2B.

Ainda sobre o N̄: falta decidir o tratamento de **SPT > 20**: limitar N a 20, marcar `nao_aplica` ou avisar e calcular
mesmo assim. Também falta decidir **N < 5** (o livro não limita, o livro de LT de 2004 sim).

---

## 3. Diferenças em relação ao Terzaghi já implementado

| Item | Terzaghi (programa) | Alonso (livro) |
|---|---|---|
| Dados do solo | c, φ, γ (Nc, Nq, Nγ e fatores de forma) | só SPT médio |
| Profundidade | entra (γ·L·Nq·Sq). É o termo que domina em tubulões profundos | não entra. Só a variante do exercício proposto soma γ·h do solo escavado |
| Largura e diâmetro | entram (½γBNγ·0,6) e aumentam σadm | definem só a faixa de média do SPT |
| FS | /3 explícito | embutido no coeficiente (50 ou 30) |
| Atrito lateral do tubulão | subtraído da carga (Ql = aderência·π·D·L, ou fora de 1,5·Db acima da base no tubulão com base) | desprezado |
| Peso próprio | γf·C + PfM | desprezado nos exercícios (Ab = P/σs) |
| Limite | nenhum | SPT ≤ 20, logo σs ≤ 0,4 MPa (sapata) e ≤ 0,667 MPa (tubulão) |
| Água | γ submerso entra via solo | não usa |
| Borda da sapata | 1,3 nas hipóteses de vento, 1,0 nas sem vento | 1,3·σs sempre que há momento (liv. p.12) |

**Ordem de grandeza, ilustrativa:** com φ = 30° e γ = 1,7 t/m³, o Terzaghi do programa dá σadm ≈ 4,3 kgf/cm² para
sapata com L = 2 m e B = 2,7 m, e ≈ 10,3 kgf/cm² para tubulão com L = 6 m e D = 1 m. Alonso, com N = 10, dá
2,0 kgf/cm² (sapata) e 3,4 kgf/cm² (tubulão). No teto, N = 20, dá 4,1 e 6,8 kgf/cm². Alonso tende a ser bem mais
conservador, sobretudo em tubulões profundos, porque ignora o embutimento e tem teto. Em compensação, também ignora o
atrito, que o Terzaghi do programa desconta da carga.

**Semelhança com o critério "empírico" da sapata:** a variante "σs = q + SPT/50" do exercício proposto 1b
(PDF p.139) tem a mesma estrutura do critério empírico que o programa já tem, σemp = σadm,ref + γ·L
(`sapata_sigma_empirica`). Com σadm,ref = N/50 o empírico reproduziria essa variante.

---

## 4. Exercícios de validação

Recalculei tudo em Python (`scratchpad/analise/alonso_tmp/contas.py`).

Não há exercício resolvido que aplique SPT/30 (tubulão) com conta. Os exercícios que usam o SPT são:
- E1, resolvido (sapata, SPT/50);
- E2 e E3, propostos com resposta (sapata, variante q + SPT/50);
- E4 e E5, só com resposta, sem conta (tubulão e sapata).

E6, E7 e E8 não usam o SPT, mas validam a **verificação** (σmáx e σmédia contra σs, e Ab = P/σs) com σs dado.

### E1: cap. 4, 7º exercício resolvido (PDF p.122–123, liv. p.111–112). **Confere.**

**Enunciado:** edifício de 10 andares com carga média de 12 kPa por andar e área de influência de 4 m × 4 m por pilar.
Fundação rasa na cota −2 m. Argila siltosa pouco arenosa, média a rija.
- **Sondagem** (SPT por metro, lido na imagem): 1 m = 2 (aterro), 2 = 16, 3 = 14, 4 = 13, 5 = 15, 6 = 15, 7 = 14,
  8 = 14, 9 = 18, 10 = 23.
- **NA:** ≈ −1,5 m.

**Resposta do livro:**
- P = 1920 kN;
- SPT médio a partir de −2 m "da ordem de 15", logo σs = 15/50 = 0,3 MPa;
- A = 1920/300 = 6,4 m², B ≅ 2,5 m;
- média vale até (5 + 2) = 7 m, então a resposta é σs = 0,3 MPa.

O livro traz um erro de digitação: escreve "2B ≅ 2,5 m", mas 2B ≅ 5 m, como o próprio "(5 + 2) = 7 m" mostra.

**Minha conta:**
- P = 12·10·16 = 1920 kN. Confere.
- σs = 15/50 = 0,300 MPa. Confere.
- A = 6,40 m² e B = 2,53 m. Confere.
- Bulbo até −7,06 m. SPT de 3 a 7 m = 14,2 (σs = 0,284). Incluindo a leitura de 2 m = 14,5 (σs = 0,290). O livro
  arredonda para 15.

```json
{"id":"alonso_sapata_cap4_ex7","fonte":"Alonso, Exercícios de Fundações, 2ª ed., cap. 4, 7º exercício resolvido","pagina":"PDF 122-123 (livro 111-112)",
 "entrada":{"tipo":"sapata","N_medio":15,"P_kN":1920,"cota_apoio_m":2.0,
            "sondagem":[{"prof_m":1,"golpes":2},{"prof_m":2,"golpes":16},{"prof_m":3,"golpes":14},{"prof_m":4,"golpes":13},{"prof_m":5,"golpes":15},{"prof_m":6,"golpes":15},{"prof_m":7,"golpes":14},{"prof_m":8,"golpes":14},{"prof_m":9,"golpes":18},{"prof_m":10,"golpes":23}]},
 "esperado":{"sigma_adm_MPa":0.30,"sigma_adm_kgf_cm2":3.059,"area_m2":6.4,"B_m":2.53,"cota_fundo_bulbo_m":7.06,"N_medio_sondagem":14.5},
 "tolerancia":{"sigma_adm_MPa":0.001,"area_m2":0.01,"B_m":0.01,"N_medio_sondagem":1.0,"nota":"o livro arredonda o N médio para 15; com a sondagem a média é 14,2 a 14,5 conforme se inclua a leitura da cota de apoio"}}
```

### E2: cap. 5, 1º exercício proposto, item b (PDF p.138–139, liv. p.127–128). **Confere, com arredondamento.**

**Enunciado:** edifício com 2 subsolos de 3 m. Escavação de +2,00 até −6,00, ou seja 8 m de solo removido. Pilares de
2000 a 8000 kN e área de influência de 6 m × 6 m.

**Resposta do livro:** "taxa máxima possível = pressão efetiva devida ao solo escavado + SPT médio/50". Com γ = 15 kN/m³
e SPT médio = 5, σs = 8·0,015 + 5/50 ≅ 0,2 MPa, e A = 2000 a 8000/200 = 10 a 40 m².

**Minha conta:** σs = 0,12 + 0,10 = 0,22 MPa. O livro arredonda para 0,2 e usa 200 kPa na área. Com 0,22 a área daria
9,1 a 36,4 m².

```json
{"id":"alonso_sapata_cap5_prop1b","fonte":"Alonso, cap. 5, 1º exercício proposto, item b (variante q + SPT/50)","pagina":"PDF 138-139 (livro 127-128)",
 "entrada":{"tipo":"sapata","variante":"q_mais_spt50","N_medio":5,"gamma_kN_m3":15,"altura_escavada_m":8.0,"P_kN":[2000,8000]},
 "esperado":{"sigma_adm_MPa":0.22,"sigma_adm_livro_MPa":0.2,"area_livro_m2":[10,40]},
 "tolerancia":{"sigma_adm_MPa":0.001,"nota":"o livro arredonda 0,22 para 0,2 MPa (≅); comparar 0,22 exato"}}
```

### E3: cap. 5, 6º exercício proposto, item b (PDF p.143, liv. p.132). **Não confere exatamente.**

**Enunciado:** edifício de 18 pavimentos, 5000 kN por pilar, 3 subsolos de 3 m. Fundação rasa na cota −10 m.
- **Sondagem:** 1 = 2, 2 = 3, 3 = 3, 4 = 4, 5 = 6, 6 = 3, 7 = 4, 8 = 6, 9 = 5, 10 = 13, 11 = 12, 12 = 18, 13 = 16,
  14 = 14, 15 = 15, 16 = 16, 17 = 17.
- Argila siltosa porosa até 9,70 m. Abaixo, argila silto-arenosa rija.

**Resposta do livro:** "σs = 9·0,015 + 15/50 ≅ 0,5 MPa".

**Minha conta:** 0,135 + 0,300 = **0,435 MPa**. O livro escreve ≅ 0,5, um arredondamento grosseiro (+15%). Serve como
teste da fórmula com o valor exato 0,435, não da resposta 0,5.

```json
{"id":"alonso_sapata_cap5_prop6b","fonte":"Alonso, cap. 5, 6º exercício proposto, item b (variante q + SPT/50)","pagina":"PDF 143 (livro 132)",
 "entrada":{"tipo":"sapata","variante":"q_mais_spt50","N_medio":15,"gamma_kN_m3":15,"altura_escavada_m":9.0},
 "esperado":{"sigma_adm_MPa":0.435,"sigma_adm_livro_MPa":0.5},
 "tolerancia":{"sigma_adm_MPa":0.001,"nota":"livro dá ≅0,5 MPa; a conta exata da expressão do próprio livro é 0,435"}}
```

### E4: cap. 5, 6º exercício proposto, item a (PDF p.143, liv. p.132). **Não reproduzível.**

**Enunciado:** mesmo perfil do E3. Edifício de 14 pavimentos, 3500 kN por pilar, 1 subsolo.

**Resposta do livro:** "Tubulão a céu aberto com a base apoiada na cota −10,00 m, taxa de 0,4 MPa". Não há conta.

**Minha conta:** com σs = 0,4 MPa, Db = 3,34 m e o bulbo vai até −16,7 m. SPT médio de 11 a 16 m = 15,2, o que dá
N/30 = 0,51 MPa. Incluindo a leitura de 10 m, N̄ = 14,9 e 0,50 MPa. O livro adota 0,4 MPa, abaixo do que a fórmula
dá. O livro não diz se usou só a leitura de 11 m (12/30 = 0,4) ou se arbitrou um valor a favor da segurança. Não serve
como teste automático; fica como teste "informativo".

```json
{"id":"alonso_tubulao_cap5_prop6a","fonte":"Alonso, cap. 5, 6º exercício proposto, item a (SPT/30) — INFORMATIVO, não reproduzível","pagina":"PDF 143 (livro 132)",
 "entrada":{"tipo":"tubulao_com_base","P_kN":3500,"cota_apoio_m":10.0,
            "sondagem":[{"prof_m":10,"golpes":13},{"prof_m":11,"golpes":12},{"prof_m":12,"golpes":18},{"prof_m":13,"golpes":16},{"prof_m":14,"golpes":14},{"prof_m":15,"golpes":15},{"prof_m":16,"golpes":16},{"prof_m":17,"golpes":17}]},
 "esperado":{"sigma_adm_livro_MPa":0.4,"sigma_adm_formula_MPa":0.506,"Db_m":3.34,"N_medio":15.17},
 "tolerancia":{"nota":"não usar como teste de aceitação: o livro não mostra a conta e o valor adotado (0,4) fica abaixo do que SPT/30 dá (≈0,5)"}}
```

### E5: cap. 5, 5º exercício resolvido, item a (PDF p.137, liv. p.126). **Coerente, mas sem conta.**

**Enunciado:** edifício de 12 pavimentos, pilares de cerca de 2000 kN, subsolo na cota −3 m.
- **Sondagem:** 1 = 2, 2 = 7, 3 = 12, 4 = 15, 5 = 21, 6 = 30, 7 = 48, depois 50/15...
- Argila arenosa média, depois silte arenoso com pedregulhos.

**Resposta do livro:** fundação direta na cota −4 a −5 m com σs = 0,3 a 0,5 MPa, e A = 2000/300 = 7 m².

**Minha conta:** 15/50 = 0,30 e 21/50 = 0,42 (21 já passa do limite de 20). A = 6,67 m², que o livro arredonda para 7.
O 0,5 não sai da fórmula: o SPT > 20 abaixo de 5 m sugere julgamento do autor. Fica como informativo.

```json
{"id":"alonso_sapata_cap5_ex5a","fonte":"Alonso, cap. 5, 5º exercício resolvido, item a — INFORMATIVO","pagina":"PDF 137 (livro 126)",
 "entrada":{"tipo":"sapata","N_medio":15,"P_kN":2000},
 "esperado":{"sigma_adm_MPa":0.3,"area_m2":6.67,"area_livro_m2":7},
 "tolerancia":{"sigma_adm_MPa":0.001,"area_m2":0.01,"nota":"faixa do livro 0,3–0,5 MPa sem conta; testar só o limite inferior (N=15)"}}
```

### E6: cap. 1, 18º exercício resolvido (PDF p.46–47, liv. p.35–36). Verificação σmáx e σmédia. **Confere.**

**Enunciado:** pilar 20 × 150 cm, N = 1200 kN, M = ±200 kN·m, σs = 0,3 MPa.

**Resposta do livro:**
- 1ª tentativa, b = 1,00 e a = 3,50: e = 0,17 m < a/6 e σmáx ≅ 443 kPa > 1,3σs = 390. Não atende.
- 2ª tentativa, b = 1,00 e a = 4,00: σmáx ≅ 377 < 390, σmín ≅ 224 e média ≅ 300 = σs. Atende.

**Minha conta:**
- Com e = 0,1667 exato: a = 3,5 dá σmáx = 440,8 e média 342,9; a = 4,0 dá σmáx = 375,0, σmín = 225,0 e média 300,0.
- Com e = 0,17, arredondado como no livro: 442,8 e 376,5 / 223,5. Confere.

```json
{"id":"alonso_verif_sapata_cap1_ex18","fonte":"Alonso, cap. 1, 18º exercício resolvido (critério σmáx ≤ 1,3σs e média ≤ σs)","pagina":"PDF 46-47 (livro 35-36)",
 "entrada":{"tipo":"sapata","N_kN":1200,"M_kNm":200,"sigma_adm_kPa":300,"casos":[{"a_m":3.5,"b_m":1.0},{"a_m":4.0,"b_m":1.0}]},
 "esperado":{"casos":[{"sigma_max_kPa":440.8,"sigma_media_kPa":342.9,"atende":false},{"sigma_max_kPa":375.0,"sigma_min_kPa":225.0,"sigma_media_kPa":300.0,"atende":true}]},
 "tolerancia":{"kPa":3.0,"nota":"livro usa e=0,17 arredondado (443 / 377 / 224); com e exato 440,8 / 375,0 / 225,0"}}
```

### E7: cap. 2, 1º exercício resolvido, tubulões a céu aberto (PDF p.65, liv. p.54). Área da base. **Confere.**

**Enunciado:** pilar em L com P1A = 1400 kN/m × 0,5 m = 700 kN e P1B = 1000 kN/m × 1 m = 1000 kN, total 1700 kN.
σs = 0,6 MPa.

**Resposta do livro:** D = √(4·1700/(π·600)) = 1,90 m. Fuste ϕ = √(4·1700/(π·5000)) = 0,66 m, adotado 70 cm.

**Minha conta:** 1,899 m e 0,658 m. Confere.

```json
{"id":"alonso_verif_tubulao_cap2_ex1","fonte":"Alonso, cap. 2, 1º exercício resolvido (Ab = P/σs, sem peso próprio e sem atrito)","pagina":"PDF 65 (livro 54)",
 "entrada":{"tipo":"tubulao_com_base","P_kN":1700,"sigma_adm_kPa":600},
 "esperado":{"Db_m":1.90,"utilizacao_com_Db_1_90":0.9993},
 "tolerancia":{"Db_m":0.005}}
```

### E8: cap. 5, 1º exercício resolvido, item c (PDF p.133, liv. p.122). Área da base. **Confere, com ressalva.**

**Enunciado:** caixa d'água de 6800 kN sobre 4 pilares. Tubulão a céu aberto com σs = pa = 0,4 MPa, na cota −7 m.

**Resposta do livro:** escreve "6400/4 = 1600 kN/pilar" e "ϕbase = 2,35 m".

**Minha conta:**
- Com 1600 kN: D = 2,26 m, o que não bate.
- Com 6800/4 = 1700 kN, como no enunciado: D = 2,33 m, que arredondado a 5 cm dá **2,35 m**. Confere.
- O "6400" da solução é erro de digitação. Aqui σs vem do pré-adensamento, não do SPT: o caso só valida Ab = P/σs.

```json
{"id":"alonso_verif_tubulao_cap5_ex1c","fonte":"Alonso, cap. 5, 1º exercício resolvido, item c (Ab = P/σs)","pagina":"PDF 133 (livro 122)",
 "entrada":{"tipo":"tubulao_com_base","P_kN":1700,"sigma_adm_kPa":400},
 "esperado":{"Db_m":2.33,"Db_adotado_livro_m":2.35},
 "tolerancia":{"Db_m":0.005,"nota":"solução do livro escreve 6400/4=1600 (erro); com 1600 kN daria 2,26 m"}}
```

**Testes sugeridos para aceitação:** E1, E2 e E3 (com o valor exato), E6, E7 e E8. Ficam como informativos o E4 e o E5.
Não há, no livro, um caso de tubulão com SPT/30 que se reproduza com conta.

---

## 5. Dúvidas que só a engenheira pode decidir

1. **Origem do N̄:** faixa do solo típico (inferior, média ou superior?) ou NSPT metro a metro da sondagem? Se for
   sondagem: de qual torre ou de qual sondagem por solo típico (a pior?), e o pacote do autor passa a receber a sondagem.
2. **Bulbo:** de cota de apoio até cota + 2B (sapata: B = lado A) e + 2Db (tubulão). A leitura na própria cota de
   apoio entra? Média aritmética, como no exemplo do livro, ou ponderada pela espessura, como no livro de LT de 2004?
3. **SPT > 20:** limitar N a 20 (teto de 0,4 e 0,667 MPa), declarar `nao_aplica` ou só avisar? E N baixo (< 5): o livro
   não limita.
4. **"Devem ser acertados os valores fora da média" (tubulão):** ignorar, ou definir uma regra (por exemplo descartar
   leituras fora de ±x% da média)?
5. **Peso próprio e γf:** Alonso despreza o peso próprio (Ab = P/σs). O autor Alonso usa P puro, ou γf·C + PfM como o
   maestro já calcula?
6. **Atrito lateral no tubulão:** Alonso despreza. Confirmar que o autor Alonso **não** desconta Ql (diferente do
   Terzaghi atual).
7. **Tubulão sem base:** aplicar SPT/30 com o D do fuste no lugar de Db? O livro só fala em "base".
8. **Borda da sapata:** σborda ≤ 1,3·σadm sempre, como no livro (liv. p.12), ou só nas hipóteses de vento, como no
   Terzaghi atual (1,0 nas sem vento)? E o contato parcial (tabela k) também vale para Alonso?
9. **Variante com sobrecarga:** usar só SPT/50 (o "4º Método" da p.101) ou SPT/50 + pressão efetiva do solo escavado
   (exercícios propostos 1b e 6b do cap. 5)? A segunda tem a mesma forma do critério "empírico" já existente
   (σadm,ref + γ·L). Se Alonso entrar, ele substitui o empírico, convive com ele ou passa a alimentar o σadm,ref?
10. **Água:** o método não considera o NA. Algum ajuste para solo submerso, ou nenhum?
11. **Nome:** o livro não chama o método de "Alonso". O chip pode se chamar "Alonso (SPT)", com a fonte "Alonso,
    Exercícios de Fundações, cap. 4, 4º e 3º métodos".
12. **Rótulo do resultado:** "FS" no sentido do programa (σadm/σatuante, já com segurança embutida) ou "utilização"?
    A mesma questão vale para o Terzaghi.
