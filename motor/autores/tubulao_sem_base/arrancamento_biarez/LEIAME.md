# Tubulão sem base · arrancamento · Biarez (Grenoble)

- **Situação:** validado (planilha de tubulão)
- **Fonte:** Biarez e Barraud; planilha de referência do tubulão
- **Código:** `calculo.py`

## Expressões

- Qrt = π·D·L·(c·Mc + γ·L·Mφγ + q0·Mq) + Pp,mín
- FS = Qrt / (γf·T)

## Validação

```
python -X utf8 motor/autores/tubulao_sem_base/arrancamento_biarez/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tubulao_sem_base/arrancamento_biarez/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
