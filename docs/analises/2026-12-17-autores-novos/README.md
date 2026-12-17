# Autores novos — análise comparativa planilhas ARAXA × livros (17/12/2026)

Escopo: autores do fluxograma no Miro, sem Winkler, Curva P-y, Aoki-Velloso e Décourt-Quaresma.
Referências em `2.0/referencia/` (fora do git). Cada relatório traz fórmulas com página, a comparação e os
exercícios de validação em JSON; os scripts que refazem as contas estão em `validacao/`.

| # | Relatório | Fonte do método | Validação |
|---|---|---|---|
| 1 | [Alonso — compressão](01-alonso.md) | Alonso, *Exercícios de Fundações* (σ = N/50 sapata, N/30 tubulão); nenhuma planilha | 4 exercícios do livro conferem; 2 só por arredondamento; 2 informativos; nenhum resolvido de tubulão |
| 2 | [Broms modificado (argila)](02-broms-modificado.md) | **só** a planilha `tubulao (2).xlsm` (seção 3), sem referência bibliográfica | ramo de areia confere com a planilha (5 casos); argila: 6 casos montados, sem resposta publicada |
| 3 | [Bloco ancorado](03-bloco-ancorado.md) | planilha `BLOCO ANCORADO.xlsx`; livro de LT 2004 pp. 178–187 | caso M5AH-VIb: 171/175 células batem (4 = erro de referência da planilha) |
| 4 | [Viga L](04-viga-l.md) | planilha `VIGA L.xlsm` (Grenoble placa + Rankine); FLT-DE pp. 67–98 | 15 casos da planilha e 6 exemplos dos livros conferem |
| 5 | [Estai: tubulões e tirante](05-estai-tubuloes-tirante.md) | decomposição da carga do estai (FTLT-2004 p. 198); chumbadores (pp. 183–187) | nenhum exemplo publicado de estai/tirante; 2 exemplos de tubulão com base conferem |

## Erros encontrados nas planilhas

- `tubulao (2).xlsm` (Broms modificado): γf aplicado duas vezes na 1ª hipótese (B173); atalho Lmín = 3D contra a segurança na 4ª.
- `BLOCO ANCORADO.xlsx`: FS mínimos de PARÂMETROS não usados (caso real 1,211 < 1,25 sem alerta); S99 compara texto com número
  (sempre OK); E158/F158 apontam células vazias; base do bloco com 1,1 duplo, Md,mín com La³ e d = 2,35 m num bloco de 0,8 m;
  VIc vazia; peso de terra com γ da rocha.
- `VIGA L.xlsm`: Mφ de placa circular onde o livro usa retangular (FS 3,55 → 1,03 no solo II); solo V (φ 22°) como categoria 1;
  espessura da placa mistura "por cm" com placa inteira (FS 21,6 → 1,08); J38 do TEMPLATE com D/L.

## Decisões pendentes (da engenheira)

Ver a lista na conversa de 17/12 e a seção "Dúvidas" de cada relatório. As respostas serão registradas aqui.
