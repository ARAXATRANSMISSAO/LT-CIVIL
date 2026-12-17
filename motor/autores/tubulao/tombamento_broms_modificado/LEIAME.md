# Tombamento · Broms modificado (argila) — tubulão sem base e com base

Ids `tsb.tombamento.broms_mod` e `tcb.tombamento.broms_mod` · situação: **método novo, validar** · não é o autor padrão.

**Fonte:** planilha ARAXA `09-CCCC-TUBULÃO - RXXg.xlsm`, abas `TEMPLATE-T-*`, seção "3. Verificação de Tombamento (Broms
Modificado)", ramo "a) Solos coesivos" (linhas 156–215). A planilha não cita referência bibliográfica, e nenhum dos livros
em `2.0/referencia/` traz o método (ver `docs/analises/2026-12-17-autores-novos/02-broms-modificado.md`).

## Expressões (unidades kgf, m)

- λ = cu·D; A = 33·λ·D/2 (resistência da faixa de 0 a 3D: rampa de 2λ na superfície a 9λ em 3D); HR = γf·H, com
  H = máx(H compressão, H tração) de cada par de hipóteses; G = afloramento máximo; Lent = comprimento enterrado.
- **1ª hipótese** (A ≤ γf·Hmáx): n = (2·γf·HR − 33·λ·D)/(18λ); f = 3D + n; yp = (13D² + 11D·n + 3n²)/(11D + 6n);
  Lmín = f + 2·√(HR·(G + f − yp)/(9λ)).
- **2ª hipótese** (A > γf·Hmáx e Q·yq + Q²/(18λ) ≤ HR·(G + f − yp) em todas as hipóteses):
  f = 6/(7cu)·(√(λ² + 7·HR·cu/6) − λ); l' = 7cu·f/3 + 2λ; yp = f(4λ + l')/(3(2λ + l')); yq = (3D − f)(2l' + 9λ)/(3(l' + 9λ));
  Q = A − HR; h = √(Q²/(162λ²) + (HR(G + f − yp) − Q·yq)/(9λ)); Lmín = 3D − Q/(9λ) + 2h.
- **4ª hipótese** (nenhuma das anteriores): Lmín = 3D.
- **FS = Lent / Lmín** (razão de comprimentos, como a planilha); atende se FS > 1. Governa o menor FS entre as hipóteses.
- Solo sem coesão: **não se aplica** (o ramo arenoso da mesma seção é o Broms da planilha, autor `tombamento_broms_planilha`).

## Pontos da planilha reproduzidos de propósito (para a engenheira decidir)

- **γf duplo na 1ª hipótese** (célula B173): `n` usa γf·HR com HR já majorado. O detalhe mostra também
  `fs_sem_gamma_f_duplo` (o mesmo cálculo com γf uma vez só).
- **4ª hipótese com Lmín = 3D:** atalho da planilha, contra a segurança frente ao mecanismo exato (ver a análise 02).
- **Resumo da planilha (F19/F25) não usa este ramo:** ele só lê o ramo coesivo quando o material da aba é "Coesivo", mas as
  abas dizem "Argiloso" (ou "Arenoso"), então o resumo da planilha mostra o FS do ramo arenoso. O motor compara com as células
  do ramo coesivo (B178/I178, B199/I199, B215/I215).

## Validação

- `casos_planilha.json`: os 5 solos da planilha RXXg (cu de 2 000 a 400 kgf/m²; solo I cai na 2ª hipótese, II a V na 1ª),
  extraídos por `extrair_planilha.py`. `motor/tests/test_broms_modificado.py` confere λ, A, n, f, yp, l', yq, h, Q, Lmín e
  os FS com e sem base de cada hipótese, além da escolha do caso: **todos batem com tolerância relativa de 1e-9**.
- `validar.py` roda os motores completos com `exemplo_tubulao_*.json` (solos I e II com coesão, III sem) e compara com
  `esperado.json`.
