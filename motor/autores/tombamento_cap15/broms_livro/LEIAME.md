# Tubulões · tombamento · Broms (Velloso e Lopes, item 15.4.2)

- **Situação:** método novo, validar
- **Fonte:** Velloso e Lopes, Fundações, cap. 15, Eqs. 15.77 a 15.86
- **Código:** `calculo.py`

## Expressões

- Areia, estaca curta: Hu = 0,5·γ′·B·L³·Kp / (e + L)
- Areia, estaca longa: Hu·(e + 0,55·√(Hu/(γ′·B·Kp))) = Mu (Mu da armadura N1)
- Argila (Su = c): Hu·(e + 1,5B + 0,5·z0) = 2,25·B·Su·(L − 1,5B − z0)², z0 = Hu/(9·Su·B); longa: Hu·(e + 1,5B + 0,5·z0) = Mu
- Vale o menor Hu; com c e φ, o menor entre areia e argila. FS = Hu / H, H = γf·√(T² + L²); topo livre; e = G máx

## Validação

```
python -X utf8 motor/autores/tombamento_cap15/broms_livro/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tombamento_cap15/broms_livro/validar.py --gravar  # grava os valores atuais como esperado
```

O exemplo (`exemplo*.json`) é a entrada completa do motor; `esperado.json` guarda o resultado aceito deste autor.
Confira os valores mostrados com a planilha ou com um cálculo à mão antes de gravar um novo esperado.
