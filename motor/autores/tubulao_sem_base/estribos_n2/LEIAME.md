# Tubulão sem base · estribos (N2) · cisalhamento do fuste

- **Situação:** validado (planilha de tubulão)
- **Fonte:** NBR 6118 (cisalhamento, modelo I); planilha de referência do tubulão
- **Código:** `calculo.py`

## Expressões

- Vd = γe·H,máx
- Vrd2 = 0,27·αv2·fcd·D·(D − c); Vc = 0,6·fctd·D·(D − c)
- Vsw = (Asw/s)·0,9·(D − c)·fyd, com Asw = 2 ramos de Ø
- Adota a combinação bitola × espaçamento de menor consumo com Vsw > Vd; Vrd3 = Vc + Vsw

## Validação

```
python -X utf8 motor/autores/tubulao_sem_base/estribos_n2/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tubulao_sem_base/estribos_n2/validar.py --gravar  # grava os valores atuais como esperado
```

Usa o exemplo da pasta `arrancamento_biarez/`; `esperado.json` guarda o resultado aceito deste autor.
