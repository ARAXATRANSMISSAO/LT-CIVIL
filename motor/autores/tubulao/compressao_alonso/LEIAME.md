# Compressão · Alonso (tubulão sem base e com base)

**Situação:** método novo, validar. Não é o autor padrão (o padrão segue Terzaghi).

## Fórmula

- σadm = NSPT inferior / 5 kgf/cm², a fórmula da planilha de tipificação (decisão da usuária em 18/12/2026, A2).
  A coluna σadm editável que chegou a entrar na tabela de solos da tipificação foi retirada a pedido da usuária (18/12).
  Antes (17/12) era N/3, como o semi-empírico da planilha RXXg.
- N sem limite (decisão de 18/12, A4).
- Livro: U. R. Alonso, *Exercícios de Fundações*, 2ª ed., cap. 4, 3º método dos tubulões: σs ≅ SPT/30 MPa
  (no detalhe, `sigma_adm_livro_kgf_cm2`, só para comparação).
- σsol = a mesma do Terzaghi do tipo: (γf·C + PfM − Ql)/A. Sem base: Ql em todo L e A do fuste. Com base: Ql em
  L − 1,5·Db e A da base.
- FS = σadm/σsol; atende se FS ≥ 1. Se σsol ≤ 0 (o atrito vence a carga) não há FS e o autor atende, com aviso.
- Sem NSPT inferior preenchido: não se aplica.

## Diferenças em relação ao livro (decisões em aberto)

O livro despreza peso próprio e atrito (Ab = P/σs) e manda tirar a média do SPT num bulbo de 2·Db abaixo da base.
Aqui se segue a planilha. Lista completa em `docs/analises/2026-12-17-autores-novos/01-alonso.md`, seção 5.

## Validação

- `motor/tests/test_alonso.py`: contas à mão (σsol, FS), limite de 20, não se aplica sem NSPT, mesma σsol do Terzaghi,
  motores completos rodando com NSPT.
- `validar.py` com `exemplo_tubulao_sem_base.json` e `exemplo_tubulao_com_base.json` (NSPT 15, 10 e 5, sem σadm digitada): `esperado.json`.
- A planilha RXXg recebida não traz o semi-empírico calculado (o método dela estava em "D&Q"). Com as entradas da
  réplica da RXXg (docs/analises/2026-12-17-autores-novos/08-tubulao-rxxg.md, N = 20/15/10/5/3), o tubulão sem base dá
  T-III 1,642, T-IV 0,532 e T-V 0,319, contra 1,64, 0,53 e 0,32 da réplica. O com base difere só pela σsol herdada do
  Terzaghi (atrito fora de 1,5·Db no programa, 1,5·D na planilha: pendência T2).
- σsol ≤ 0: o programa mostra FS "—" e atende; a planilha imprime um FS negativo.
