# Tubulões · tombamento · Winkler (Velloso e Lopes, item 15.2.1)

- **Situação:** método novo, validar
- **Fonte:** Velloso e Lopes, Fundações, cap. 15 (hipótese de Winkler, Tabs. 15.1 e 15.2) e Tab. 6.1
- **Código:** `calculo.py`

## Expressões

- Fuste como viga elástica (EI = Eci·π·D⁴/64, Eci = 5600·√fck) sobre molas a cada metro abaixo do terreno; topo e ponta livres; H no topo do concreto
- Areia: K = nh·z·Δz; argila mole: idem; argila rija a dura: K = kh·B·Δz; coeficientes × 0,30/B
- Calculado como solo arenoso e como argiloso
- Critério: deslocamento máximo do fuste ≤ 25 mm

## Validação

```
python -X utf8 motor/autores/tombamento_cap15/winkler/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tombamento_cap15/winkler/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
