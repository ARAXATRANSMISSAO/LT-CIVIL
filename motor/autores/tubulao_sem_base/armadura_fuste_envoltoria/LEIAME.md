# Tubulão sem base · armadura do fuste (N1) · envoltória N×M

- **Situação:** validado (planilha de tubulão)
- **Fonte:** NBR 6118 (compatibilidade de deformações, 17.2; As máx. 8% em 17.3.5.3.2); critério de bitolas da planilha
- **Código:** `calculo.py`

## Expressões

- Casos de compressão e tração: Nd = γ·N, Md do momento no fuste (compressão com momento mínimo e 2ª ordem quando aplicável)
- As de cada caso pela envoltória N×M da seção circular com 48 barras de referência; governa o maior; As,req = máx(As, As,mín)
- Bitola e quantidade pelo critério da planilha; MRd e utilização na pior solicitação; transpasse por lb
- É o método padrão (`metodo_n1 = "envoltoria"`); o ω do ábaco aparece só como referência (`omega_abaco`)

## Validação

```
python -X utf8 motor/autores/tubulao_sem_base/armadura_fuste_envoltoria/validar.py           # mostra os valores e confere com esperado.json
python -X utf8 motor/autores/tubulao_sem_base/armadura_fuste_envoltoria/validar.py --gravar  # grava os valores atuais como esperado
```

Usa o exemplo da pasta `arrancamento_biarez/`; `esperado.json` guarda o resultado aceito deste autor.
