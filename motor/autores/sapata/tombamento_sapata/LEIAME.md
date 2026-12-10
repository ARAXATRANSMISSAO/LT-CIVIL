# Sapata · tombamento · método da planilha ("Sapata", P3)

- **Situação:** validado (planilha de sapata); nome do método pendente (P3)
- **Fonte:** Planilha de referência da sapata (linhas 81–94)
- **Código:** `calculo.py`

## Expressões

- Mtomb = (γf·T − PfM)·A/3 + γf·H·(L + Gmáx)
- Meq = Qrt·A/3
- FS = Meq / Mtomb (USBR informativo)

## Validação

```
python -X utf8 motor/autores/sapata/tombamento_sapata/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/sapata/tombamento_sapata/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
