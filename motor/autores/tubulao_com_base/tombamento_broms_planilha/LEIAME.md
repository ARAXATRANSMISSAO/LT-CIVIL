# Tubulão com base · tombamento · Broms (planilha ARAXA)

- **Situação:** validado (planilha de tubulão)
- **Fonte:** Planilha de referência do tubulão
- **Código:** `calculo.py`

## Expressões

- Md = γf·Hmáx·(L + Gmáx)
- Mr = ½·D·γ·L³·Kp
- FS = Mr / Md

## Validação

```
python -X utf8 motor/autores/tubulao_com_base/tombamento_broms_planilha/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tubulao_com_base/tombamento_broms_planilha/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
