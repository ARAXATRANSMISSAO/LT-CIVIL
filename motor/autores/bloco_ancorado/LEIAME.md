# Bloco ancorado em rocha

**Situação:** método novo, validar. Ainda não tem tela; o motor é `motor/bloco_ancorado.py` (`rodar(entrada_json)`).

Referência: `2.0/referencia/BLOCO ANCORADO.xlsx`, aba `M5AH-VIb (0A)`; livro *Fundações de Torres de LT* (2004), 7.3.7.
Análise: `docs/analises/2026-12-17-autores-novos/03-bloco-ancorado.md` e `03b-defeitos-planilha-bloco-ancorado.md`.
Decisões: `09-pendencias.md` §5 (R1–R13).

| Pasta | Esforço | Método |
|---|---|---|
| `compressao_rocha` | compressão | σmáx na rocha ≤ σr |
| `arrancamento_chumbadores` | arrancamento | aderência nata × rocha, cone individual e cone do grupo (o menor) |
| `deslizamento_atrito` | deslizamento | atrito rocha × concreto (μ digitado na rocha do bloco, na tela) |

No motor do tipo: pesos, reação por furo (padrões de 4 a 20 furos), aço do chumbador (fyk/1,75 × 0,9, R13), tensão
combinada (R1), ancoragem no bloco e na nata (a nata comparada com Lb: a planilha comparava com um texto), base do bloco
(sem o 1,1 duplo, W0 com La², d do cisalhamento = La − cob − φ) e cisalhamento do fuste (H de cada hipótese).

**Entradas por rocha** (tabela "Rochas da tipificação", R7): γt (kgf/m³), σr (kgf/cm²), τar e τbr (kgf/m²), Φ (°, ângulo
do cone) e, para o deslizamento, μ.

**Ainda não entrou:** armadura longitudinal do fuste (N1 pela envoltória resistente, R5), quantitativos e custo.
A excentricidade do fuste inclinado (R9) só entra com `tan_alfa_long` e `tan_alfa_trans` na geometria; sem elas sai um aviso.

`exemplo_M5AH.json`: o caso da planilha (rocha VIb, cone a 30°). `celulas_planilha.json`: valores gravados das células.
Teste: `motor/tests/test_bloco_ancorado.py`.
