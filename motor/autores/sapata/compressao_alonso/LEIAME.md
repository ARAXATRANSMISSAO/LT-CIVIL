# Sapata · compressão · Alonso

**Situação:** método novo, validar. Não é o autor padrão (o padrão segue Terzaghi).

## Fórmula

- σadm = N/5 (kgf/cm²). Livro: U. R. Alonso, *Exercícios de Fundações*, 2ª ed., cap. 4, 4º método (PDF p.112):
  σs ≅ SPT médio/50 MPa (= 0,2039·N kgf/cm², no detalhe como `sigma_adm_livro_kgf_cm2`). A unidade segue a mesma
  convenção do Alonso do tubulão (N/30 MPa → N/3 kgf/cm², como a planilha RXXg).
- N = NSPT inferior do solo típico, sem limite (decisão de 18/12/2026, A4). Provisório: a usuária quer o NSPT das
  sondagens da tipificação (A1), regra ainda a definir.
- Solicitações: σméd e σborda (com o contato parcial pela tabela k) que o motor da sapata já calcula.
- FS = mín(σadm/σméd ; 1,3·σadm/σborda), com **1,3 em todas as hipóteses**, inclusive as sem vento (livro, liv. p.12;
  decisão de 18/12/2026, A7). Atende se FS ≥ 1.
- Sem NSPT: não se aplica.

## Validação

- `motor/tests/test_sapata_autores.py`: conta à mão por hipótese (N = 20, 10, 4), 1,3 também sem vento, não se aplica
  sem NSPT.
- `validar.py` com `exemplo.json` (NSPT 20, 10 e 4): `esperado.json`.
