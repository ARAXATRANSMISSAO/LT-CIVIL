# Tubulão com base · compressão · Terzaghi

- **Situação:** validado (planilha de tubulão)
- **Fonte:** Planilha de referência do tubulão com base (Inputs!B106:F107)
- **Código:** `calculo.py`

## Expressões

- σsol = (γf·C + PfM − Ql) / Ab (área da base) ≤ σadm (Ql = atrito lateral fora de 1,5·Db acima da base)
- σadm = [ c·Nc·Sc + γ·Lp·Nq·Sq + ½·γ·Db·Nγ·Sγ ] / 3 (Lp: profundidade total ou do fuste)
- FS = σadm / σsol

## Validação

```
python -X utf8 motor/autores/tubulao_com_base/compressao_terzaghi/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tubulao_com_base/compressao_terzaghi/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
