# Sapata · deslizamento · método da planilha ("Sapata", P3)

- **Situação:** validado (planilha de sapata); nome do método pendente (P3)
- **Fonte:** Planilha de referência da sapata (linha 168)
- **Código:** `calculo.py`

## Expressões

- FS = [ (V + Pfm + Ps)·tanφ + A²·c ] / (γf·HR)

## Validação

```
python -X utf8 motor/autores/sapata/deslizamento_sapata/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/sapata/deslizamento_sapata/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
