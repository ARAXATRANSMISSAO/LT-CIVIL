# Viga L · arrancamento · Grenoble

**Situação:** método novo, validar. Autor padrão.

## Fórmula

- Carga: Td = V × 1,1 (V digitado, V5).
- Placa retangular com pb = 2(B + L) e Sb = B·L do bloco de solo-cimento.
- Coeficientes (μ = −45° + φ/2 + α): f/H, Mc, Mq e (Mφ+Mγ) das expressões de Grenoble (planilha linhas 41–84).
- **Categoria 1** (digitada, V2): R = pb/8, α = π/16. D ≤ Dc: Qft = pb·D·(c·Mc + γ·D·(Mφ+Mγ) + q0·Mq) + Pf + Psc + PS.
  D > Dc: profundidade Dc e sobrecarga γ(D − Dc), coeficientes com D/R, como a planilha.
- **Categoria 2**: R = pb/(2π). Calcula os dois regimes e fica com o menor (V4):
  - generalizada com D: argiloso α = −φ/4 (com c e q0); arenoso α = −φ, Qft = pb·D·γ·D·(Mφ+Mγ) + pesos;
  - localizada: Qft = Sb·Mφ·(γ·D·tgφ + c) + Pf, Mφ = 12π/(1 + 6·tgφ·(π/4 − 2/π)) − 1,6 (placa circular, V3).
- FS = Qft/Td ≥ 1,35 (V6).

## Validação

`validar.py` roda as três abas de caso. Confere com a planilha em todos os solos, salvo o solo II de 0Aa e 0Ab (V4:
2,819 em vez de 3,547). Livro: coeficientes da grelha de categoria 2 (PDF p.88–91) e Tab. X.11, em `test_viga_l.py`.
