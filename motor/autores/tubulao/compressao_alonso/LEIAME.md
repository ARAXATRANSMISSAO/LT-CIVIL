# Compressão · Alonso (tubulão sem base e com base)

**Situação:** método novo, validar. Não é o autor padrão (o padrão segue Terzaghi).

## Fórmula

- σadm = N/3 (kgf/cm²), como o critério "semi-empírico" da planilha `09-CCCC-TUBULÃO - RXXg` (`$B$5/3`).
- N = NSPT **inferior** do solo típico (aba Tipificação), como a planilha. Sem limite de N (decisão da usuária em 18/12/2026; o livro limita a 20).
- Livro: U. R. Alonso, *Exercícios de Fundações*, 2ª ed., cap. 4, 3º método dos tubulões (PDF p.112-113):
  σs ≅ SPT médio/30 MPa = 0,3399·N kgf/cm². Aparece no detalhe como `sigma_adm_livro_kgf_cm2` (cerca de 2% acima).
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
- `validar.py` com `exemplo_tubulao_sem_base.json` e `exemplo_tubulao_com_base.json` (NSPT 15, 10 e 5): `esperado.json`.
- A planilha RXXg recebida não traz o semi-empírico calculado (o método dela estava em "D&Q"). Com as entradas da
  réplica da RXXg (docs/analises/2026-12-17-autores-novos/08-tubulao-rxxg.md, N = 20/15/10/5/3), o tubulão sem base dá
  T-III 1,642, T-IV 0,532 e T-V 0,319, contra 1,64, 0,53 e 0,32 da réplica. O com base difere só pela σsol herdada do
  Terzaghi (atrito fora de 1,5·Db no programa, 1,5·D na planilha: pendência T2).
- σsol ≤ 0: o programa mostra FS "—" e atende; a planilha imprime um FS negativo.
