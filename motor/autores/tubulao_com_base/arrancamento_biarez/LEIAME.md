# Tubulão com base · arrancamento · Biarez (Grenoble)

- **Situação:** validado (planilha de tubulão)
- **Fonte:** Biarez e Barraud; planilha de referência do tubulão (base B143, fuste B152, peso B82)
- **Código:** `calculo.py`

## Expressões

- Qr = Qbase + Qfuste + Pp,mín (modelo TB)
- FS = Qr / (γf·T)

## Validação

```
python -X utf8 motor/autores/tubulao_com_base/arrancamento_biarez/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tubulao_com_base/arrancamento_biarez/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
