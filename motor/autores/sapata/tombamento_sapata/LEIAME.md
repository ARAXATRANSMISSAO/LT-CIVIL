# Sapata · tombamento · método da planilha ("Sapata", P3)

- **Situação:** validado (planilha de sapata); nome do método pendente (P3)
- **Fonte:** Planilha de referência da sapata (linhas 81–94)
- **Código:** `calculo.py`

## Expressões

- Mtomb = (γf·T − PfM)·A/3 + γf·HR·(L + Gmáx), com **HR = √(T² + L²)** (resultante horizontal; decisão da usuária em
  17/12/2026, como a planilha `01b-CCCC-SAPATA - RXX`, célula B82). Antes usava a maior componente.
- Meq = Qrt·A/3
- FS = Meq / Mtomb
- USBR (informativo): continua com a maior componente, como a planilha (célula B88).

## Validação

- `motor/tests/test_sapata_tombamento.py`: Mt, Mtomb, FS e FS USBR iguais à planilha RXX nos 5 solos × 4 hipóteses
  (`casos_rxx.json`). No solo I o FS mínimo passa de 1,113 para 0,946 (NÃO ATENDE), como na planilha.
- `esperado.json` regravado em 17/12/2026 com a resultante (FS caiu 0,3 a 7%; USBR inalterado).

```
python -X utf8 motor/autores/sapata/tombamento_sapata/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/sapata/tombamento_sapata/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
