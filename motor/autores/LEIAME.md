# Motores de autor

Cada pasta é um método de cálculo (autor) com código separado, como pede o fluxograma ("cada autor um código"):

| Pasta | Método | Situação |
|---|---|---|
| `sapata/compressao_terzaghi` | Compressão da sapata · Terzaghi e critério empírico | validado (planilha) |
| `sapata/arrancamento_biarez` | Arrancamento da sapata · Biarez (Grenoble) | validado (planilha) |
| `sapata/tombamento_sapata` | Tombamento da sapata · método da planilha (P3) | validado (planilha) |
| `sapata/deslizamento_sapata` | Deslizamento da sapata · método da planilha (P3) | validado (planilha) |
| `tubulao_sem_base/compressao_terzaghi` | Compressão do tubulão sem base · Terzaghi | validado (planilha) |
| `tubulao_sem_base/arrancamento_biarez` | Arrancamento do tubulão sem base · Biarez | validado (planilha) |
| `tubulao_sem_base/tombamento_broms_planilha` | Tombamento do tubulão sem base · Broms (planilha ARAXA) | validado (planilha) |
| `tubulao_com_base/compressao_terzaghi` | Compressão do tubulão com base · Terzaghi | validado (planilha) |
| `tubulao_com_base/arrancamento_biarez` | Arrancamento do tubulão com base · Biarez (modelo TB) | validado (planilha) |
| `tubulao_com_base/tombamento_broms_planilha` | Tombamento do tubulão com base · Broms (planilha ARAXA) | validado (planilha) |
| `tombamento_cap15/broms_livro` | Tombamento dos tubulões · Broms (Velloso e Lopes) | método novo, validar |
| `tombamento_cap15/winkler` | Tombamento dos tubulões · Winkler (≤ 25 mm) | método novo, validar |
| `tombamento_cap15/comum` | Tabelas de solo e auxiliares do cap. 15 | — |

Em cada pasta: `calculo.py` (o código do método), `LEIAME.md` (expressões e fonte), `exemplo*.json` (entrada),
`esperado.json` (resultado aceito) e `validar.py`:

```
python -X utf8 motor/autores/<pasta>/validar.py           # mostra os valores do autor e confere com esperado.json
python -X utf8 motor/autores/<pasta>/validar.py --gravar  # grava os valores atuais como esperado
```

Depois de alterar um `calculo.py`, rode `python -X utf8 motor/embutir.py` para atualizar a cópia dentro do index.html.
