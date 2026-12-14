# Tipificação da LT (base) + perfil da linha + radar — projeto

Data: 14/12/2026 · Branch: `fundacoes-1.1` · Programa: tela da v1 (`fonte_v1/tela.html` → `index.html`)

## Intenção

Trazer para o programa a lista de torres da linha que hoje está na planilha de tipificação (Excel), para (1) ter a base
da tipificação dentro do programa — no futuro ela passa a ser feita aqui —, (2) desenhar o **perfil da linha** com a
fundação de cada torre e (3) comparar soluções no **radar** da aba Comparar.

## Decisões da usuária (14/12/2026)

- Gostou das ideias 4 (perfil da linha) e 6 (radar) dos protótipos.
- A planilha de tipificação (aba "Tipif.") tem todas as torres com NSPT, coordenadas e 3 alternativas de fundação
  (principal, alternativa I, alternativa II); serve de base.
- Os **parâmetros já existem no programa** (Série de estruturas e Solos típicos): não importar a aba "Parâmetros" do Excel.
  O código da fundação (ex. `M5AM-TB-IV`) liga a torre ao que o programa já tem: estrutura `M5AM`, tipo `TB`
  (tubulão com base), solo `IV` da tipificação.

## Escopo

1. **Tipificação da LT (base)** — item novo no menu, logo depois de "Dimensionamento" (decisão da usuária, 14/12).
   - Importa a aba "Tipif." de um `.xlsx/.xlsm` (leitura no navegador, com a biblioteca de planilhas que o programa já
     usa para importar cargas, se houver; senão SheetJS por CDN). Colunas usadas: N°, N° da estrutura, E, N, Estrutura,
     Extensão, N° Boletim, distância da sondagem, Solo, Solo característico, NA, Prof., NSPT por metro (1,5 … 20,5),
     fundações Principal / Alternativa I / Alternativa II de Mastro, Estai e Autoportante, com as profundidades.
   - Tabela das torres com busca, filtros (estrutura, solo característico, tipo de fundação principal) e total.
   - Cada código de fundação é decomposto em estrutura · tipo · solo e ligado ao programa: se existe cálculo salvo para
     essa estrutura/tipo/solo, mostra o selo atende/não atende e o FS mínimo; senão "sem cálculo".
   - Os dados ficam no estado do programa (salvos no navegador e no arquivo de projeto), por linha (LT).
2. **Perfil da linha** — aba dentro da Tipificação da LT.
   - Torres na ordem, com a distância acumulada calculada pelas coordenadas E/N (progressiva).
   - Faixa de NSPT por torre; cor da fundação principal; alternativas I e II ao passar o mouse.
   - Cota do terreno: só se a planilha trouxer (aba "Ensaios" tem Zterreno de parte das torres); sem cota, linha reta.
3. **Radar** — na aba Comparar, para os cálculos marcados e o solo escolhido: compressão, arrancamento, tombamento,
   cisalhamento (N2), folga do stub (f) e economia (concreto), com o círculo de FS = 1,0.

## Fora do escopo

- Fazer a tipificação no programa (classificar o solo pelo NSPT e escolher a fundação) — projeto próprio, depois.
- Cálculo das fundações de estaiadas (mastro/estai, ex. M5EL): entram na base e no perfil só com o código.
- Custos, quantitativo da LT, lista de construção (outras abas do Excel).

## Restrições

- Dados do cliente ficam locais (planilha em pasta ignorada pelo git; dados importados só no navegador/projeto).
- Nenhum número de cálculo muda; motores não são tocados.
- Projetos salvos antes continuam abrindo (a base da tipificação é opcional/vazia).
- Visual pelo `docs/DESIGN-SYSTEM.md` (listagem com busca, filtros, selos, estado vazio explicativo).

## Ordem

Base da tipificação → perfil da linha → radar. Cada passo entregue e conferido no navegador antes do seguinte.
