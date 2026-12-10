# Tubulão sem base · compressão · Terzaghi

- **Situação:** validado (planilha de tubulão)
- **Fonte:** Planilha de referência do tubulão
- **Código:** `calculo.py`

## Expressões

- σsol = (γf·C + PfM − Ql) / A ≤ σadm (Ql = atrito lateral no fuste)
- σadm = [ c·Nc·Sc + γ·L·Nq·Sq + ½·γ·D·Nγ·Sγ ] / 3
- FS = σadm / σsol

## Validação

```
python -X utf8 motor/autores/tubulao_sem_base/compressao_terzaghi/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tubulao_sem_base/compressao_terzaghi/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
