# Sapata · arrancamento · Biarez (Grenoble)

- **Situação:** validado (planilha de sapata)
- **Fonte:** Biarez e Barraud; planilha de referência (B147:B154), categoria 2, ruptura generalizada
- **Código:** `calculo.py`

## Expressões

- Qrt = 4·A·D²·γ·Mγ + Pfm + Ps ;  D = La + Lf < Dc = 2,5·(A − a)
- FS = Qrt / (γf·T)

## Validação

```
python -X utf8 motor/autores/sapata/arrancamento_biarez/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/sapata/arrancamento_biarez/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
