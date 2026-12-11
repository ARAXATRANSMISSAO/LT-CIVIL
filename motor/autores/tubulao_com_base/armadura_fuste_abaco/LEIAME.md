# Tubulão com base · armadura do fuste (N1) · ábaco

- **Situação:** informativo (conferência com a planilha; não entra no relatório)
- **Fonte:** ábaco de dimensionamento da planilha de referência do tubulão (aba TB)
- **Código:** `calculo.py`

## Expressões

- ν = Nd/(0,85·fcd·A), μ = ν·e/D; ω por interpolação no ábaco (ábaco 5.4 ou 5.2, conforme o cobrimento)
- e = Md/Nd **sem arredondar** antes do ábaco (planilha TB, célula B212) — por isso este autor é próprio do tubulão com base (o do sem base arredonda e a 3 casas)
- As = ω·0,85·fcd/fyd·A; As,req = máx(As, As,mín); bitola e quantidade pelo critério da planilha
- Não atende com espaçamento fora da faixa (REVER); o ábaco não verifica MRd
- Roda sempre; só governa a linha quando `metodo_n1 = "abaco"`

## Validação

```
python -X utf8 motor/autores/tubulao_com_base/armadura_fuste_abaco/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tubulao_com_base/armadura_fuste_abaco/validar.py --gravar  # grava os valores atuais como esperado
```

Usa o exemplo da pasta `arrancamento_biarez/` (tubulão com base); `esperado.json` guarda o resultado aceito deste autor.
