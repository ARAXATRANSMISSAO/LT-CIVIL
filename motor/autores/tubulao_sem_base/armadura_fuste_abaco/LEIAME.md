# Tubulão sem base · armadura do fuste (N1) · ábaco

- **Situação:** informativo (conferência com a planilha; não entra no relatório)
- **Fonte:** ábaco de dimensionamento da planilha de referência do tubulão
- **Código:** `calculo.py`

## Expressões

- ν = Nd/(0,85·fcd·A), μ = ν·e/D; ω por interpolação no ábaco (ábaco 5.4 ou 5.2, conforme o cobrimento)
- As = ω·0,85·fcd/fyd·A; As,req = máx(As, As,mín); bitola e quantidade pelo critério da planilha
- Roda sempre; só governa a linha quando `metodo_n1 = "abaco"`

## Validação

```
python -X utf8 motor/autores/tubulao_sem_base/armadura_fuste_abaco/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tubulao_sem_base/armadura_fuste_abaco/validar.py --gravar  # grava os valores atuais como esperado
```

Usa o exemplo da pasta `arrancamento_biarez/`; `esperado.json` guarda o resultado aceito deste autor.
