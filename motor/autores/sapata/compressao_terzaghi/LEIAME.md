# Sapata · compressão · Terzaghi (e critério empírico)

- **Situação:** validado (planilha de sapata)
- **Fonte:** Planilha de referência da sapata (linhas 34–46 e 69)
- **Código:** `calculo.py`

## Expressões

- σméd = (γf·V + PfM + Ps) / A²
- σborda = (γf·V + PfM + Ps) / A² + 6·(T + L)·(L + Gmáx) / A³ (contato parcial: tabela de coeficientes k)
- σadm = [ c·Nc·Sc + γ·L·Nq·Sq + ½·γ·A·Nγ·0,6 ] / 3
- FS = mín(σadm/σméd ; fator·σadm/σborda); fator 1,3 nas hipóteses de vento e 1,0 nas sem vento
- Empírico: σemp = σadm,ref + γ·L; FS emp = mín(σemp/σméd ; 1,3·σemp/σborda)

## Validação

```
python -X utf8 motor/autores/sapata/compressao_terzaghi/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/sapata/compressao_terzaghi/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
