# Viga L (ancoragem de estai)

**Situação:** método novo, validar. Ainda não tem tela; o motor é `motor/viga_l.py` (`rodar(entrada_json)`).

Referência: `2.0/referencia/VIGA L.xlsm` (decisão V1, 18/12/2026), abas `M2EL (0Aa)`, `M2EL` e `M2EL (0Ab)`.
Análise completa: `docs/analises/2026-12-17-autores-novos/04-viga-l.md`.

## Pastas

| Pasta | Esforço | Método | Padrão |
|---|---|---|---|
| `arrancamento_grenoble` | arrancamento | Grenoble, placa retangular | sim |
| `lateral_rankine` | lateral | passivo de Rankine na face L × A | sim |
| `lateral_tensao_admissivel` | lateral | tensão média na face × σadm do solo | não |

A estrutura (embutimento da chapa, contato placa/concreto, espessura da placa, flexão das abas, fretagem) fica no motor
do tipo, igual para todos os autores. Flexão: armadura simples como a planilha; x > 0,628·d (domínio 4, onde a planilha
passa à armadura dupla) ou seção insuficiente marcam a estrutura NÃO ATENDE com aviso, sem apagar a geotecnia.

## Exemplos

`exemplo_0Aa.json`, `exemplo_M2EL.json` e `exemplo_0Ab.json`: as três abas de caso, 5 solos cada (bitolas C159/C194/C230/
C269 = 10/10/6,3/6,3 mm). `celulas_planilha.json`: os valores gravados das células, lidos do xlsm em precisão total (o teste
compara a 1e-9). `casos_planilha.json`: os 15 exercícios da análise, com entradas e quantitativos. Teste:
`motor/tests/test_viga_l.py` (também a ≠ b, bitolas diferentes, submerso, argiloso, categoria 1 com D > Dc, cargas nulas).

## Onde difere da planilha (decisões da usuária em 18/12/2026)

- **V4** categoria 2: o menor entre a ruptura generalizada (com D) e a localizada. Muda o solo II de 0Aa e 0Ab:
  3,547 → 2,819. A categoria 2 com D = Dc, que na planilha dá #N/D, passa a ter resultado.
- **V7** placa: W por cm de largura. FS da placa 21,59 → 1,08 (o da planilha fica em `FS_placa_planilha_W_inteiro`).
- **V6** FS mínimos: arrancamento 1,35 e empuxo 1,2, já com o 1,1 na carga (a planilha não compara com mínimo).
  Estrutura: embutimento, contato e placa ≥ 1 (aba SOLO).

## Seguem a planilha, por ora (dúvidas do 04-viga-l.md §5)

D = H − c (sem solo-cimento) ou H − A/2 (com); placa com B e L do bloco de solo-cimento; α = π/16 na categoria 1;
categoria 1 com D > Dc usa D/R; localizada só com o peso do concreto; empuxo pela média de σ(D) e σ(H); submerso só
desconta 1000 kgf/m³ do concreto; As,t mín como a planilha (informativo). Questões V8–V12 em `docs/analises/2026-12-17-autores-novos/09-pendencias.md`. Quantitativos (haste, locação, escavação) e
alça de içamento ainda não entraram.
