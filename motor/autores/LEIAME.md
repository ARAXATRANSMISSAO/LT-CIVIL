# Motores de autor

Cada pasta é um método de cálculo (autor) com código separado, como pede o fluxograma ("cada autor um código"):

| Pasta | Esforço | Método | Serve a | Situação |
|---|---|---|---|---|
| `sapata/compressao_terzaghi` | compressão | Compressão da sapata · Terzaghi e critério empírico | sapata | validado (planilha) |
| `sapata/arrancamento_biarez` | arrancamento | Arrancamento da sapata · Biarez (Grenoble) | sapata | validado (planilha) |
| `sapata/tombamento_sapata` | tombamento | Tombamento da sapata · método da planilha (P3) | sapata | validado (planilha) |
| `sapata/deslizamento_sapata` | deslizamento | Deslizamento da sapata · método da planilha (P3) | sapata | validado (planilha) |
| `tubulao_sem_base/compressao_terzaghi` | compressão | Compressão · Terzaghi | tubulão sem base | validado (planilha) |
| `tubulao_sem_base/arrancamento_biarez` | arrancamento | Arrancamento · Biarez | tubulão sem base | validado (planilha) |
| `tubulao_sem_base/tombamento_broms_planilha` | tombamento | Tombamento · Broms (planilha ARAXA) | tubulão sem base | validado (planilha) |
| `tubulao_sem_base/armadura_fuste_abaco` | armadura do fuste | Armadura do fuste (N1) · ábaco | tubulão sem base | informativo |
| `tubulao_com_base/compressao_terzaghi` | compressão | Compressão · Terzaghi | tubulão com base | validado (planilha) |
| `tubulao_com_base/arrancamento_biarez` | arrancamento | Arrancamento · Biarez (modelo TB) | tubulão com base | validado (planilha) |
| `tubulao_com_base/tombamento_broms_planilha` | tombamento | Tombamento · Broms (planilha ARAXA) | tubulão com base | validado (planilha) |
| `tubulao_com_base/armadura_fuste_abaco` | armadura do fuste | Armadura do fuste (N1) · ábaco | tubulão com base | informativo |
| `tubulao/estribos_n2` | estribos | Estribos (N2) · NBR 6118, cisalhamento (modelo I) | tubulão sem base e com base | validado (planilha) |
| `tubulao/armadura_fuste_envoltoria` | armadura do fuste | Armadura do fuste (N1) · envoltória, NBR 6118 | tubulão sem base e com base | validado (planilha) |
| `tubulao/estrutura_comum` | — | Helpers da estrutura dos tubulões (momento no fuste, ábacos); não registra autor | tubulão sem base e com base | — |
| `tubulao/tombamento_broms_modificado` | tombamento | Tombamento · Broms modificado (argila), planilha RXXg seção 3a | tubulão sem base e com base | método novo, validar |
| `tubulao/compressao_alonso` | compressao | Compressão · Alonso (σadm = N/5 kgf/cm², N = NSPT inferior; livro N/30 MPa) | tubulão sem base e com base | método novo, validar |
| `sapata/compressao_alonso` | compressao | Compressão · Alonso (σadm = N/5 kgf/cm², borda ≤ 1,3·σadm sempre; livro N/50 MPa) | sapata | método novo, validar |
| `tombamento_cap15/broms_livro` | tombamento | Tombamento · Broms (Velloso e Lopes) | tubulão sem base e com base | método novo, validar |
| `tombamento_cap15/winkler` | tombamento | Tombamento · Winkler (≤ 25 mm) | tubulão sem base e com base | método novo, validar |
| `tombamento_cap15/comum` | — | Tabelas de solo e auxiliares do cap. 15 | tubulão sem base e com base | — |
| `viga_l/arrancamento_grenoble` | arrancamento | Arrancamento da viga L · Grenoble, placa retangular (VIGA L.xlsm) | viga L (estai) | método novo, validar |
| `viga_l/lateral_rankine` | lateral | Empuxo lateral da viga L · Rankine | viga L (estai) | método novo, validar |
| `viga_l/lateral_tensao_admissivel` | lateral | Empuxo lateral da viga L · tensão admissível (alternativa) | viga L (estai) | método novo, validar |
| `bloco_ancorado/compressao_rocha` | compressao | Compressão do bloco ancorado · σmáx na rocha ≤ σr | bloco ancorado em rocha | método novo, validar |
| `bloco_ancorado/arrancamento_chumbadores` | arrancamento | Arrancamento · aderência nata × rocha, cone individual e do grupo | bloco ancorado em rocha | método novo, validar |
| `bloco_ancorado/deslizamento_atrito` | deslizamento | Deslizamento · atrito rocha × concreto | bloco ancorado em rocha | método novo, validar |

O ábaco de cada tubulão (`tubulao_sem_base/armadura_fuste_abaco`, `tubulao_com_base/armadura_fuste_abaco`) é informativo; a armadura do fuste que vale é a da envoltória.

Em cada pasta: `calculo.py` (o código do método), `LEIAME.md` (expressões e fonte), `exemplo*.json` (entrada), `pacote.json` (entrada do autor, ver Contrato; nas pastas compartilhadas `tubulao/*` e `tombamento_cap15/*` há um por tipo: `pacote_tubulao_sem_base.json` e `pacote_tubulao_com_base.json`),
`esperado.json` (resultado aceito) e `validar.py`:

```
python -X utf8 motor/autores/<pasta>/validar.py           # mostra os valores do autor e confere com esperado.json
python -X utf8 motor/autores/<pasta>/validar.py --gravar  # grava os valores atuais como esperado
```

Depois de alterar um `calculo.py`, rode `python -X utf8 motor/embutir.py` para atualizar a cópia dentro do index.html.

## Contrato

O autor é uma função `calc_*(pacote) -> dict`, registrada com `registrar(meta, fn)` (`_base.py`). O `pacote` é um JSON
com tudo o que o autor lê, montado pelo motor do tipo para cada solo:

- `solo`, `geometria`, `materiais`, `armaduras`: dados da entrada, com os valores derivados;
- `cargas_compressao`, `cargas_tracao`: as cargas por hipótese;
- `fatores`: fatores do solo (Kp, Nq, ...);
- `opcoes`: excentricidades, lançamento Mx/My, método da N1;
- `estrutural`: dados que só existem depois da estrutura (`bitola_estribo_mm` da N2; `Mu_n1_kgfm` da N1).
  Os autores que precisam deles rodam depois da N1.

O resultado tem: `fs` (número ou nulo), `atende` (`ATENDE`, `NÃO ATENDE` ou `NA`), `hipotese` (a que governa),
`hipoteses` (lista com nome, fs e atende de cada uma), `detalhe` (valores intermediários), `passos` (a memória de
cálculo em texto) e `campos` (chaves que vão para a linha de resultado quando o autor é o padrão). Opcionais:
`nao_aplica` (motivo de o método não valer para o caso), `erro` (o autor falhou; o motor não cai) e `informacao`.

Na saída do motor do tubulão sem base (`resultados[solo].autores[esforço][id]`) o `campos` não é gravado (o do autor
padrão já está na linha do solo) e o `detalhe` da N1 sai sem as listas grandes que a linha já tem (`mxmy_n1`,
`alternativas_n1`, `envoltoria_n1`): a saída vai para o salvamento automático da tela. A chave antiga
`autores_tombamento` não sai mais no tubulão sem base; a tela a remonta de `autores.tombamento` (`linhaTb`).

Rodar um autor sozinho, com o `pacote.json` da pasta (nas pastas compartilhadas, o `pacote_<tipo>.json`; o autor roda só para o `tipo_fundacao` do pacote),
imprime `{id: resultado}`:

```
python -X utf8 motor/autores/_base.py motor/autores/<tipo>/<pasta>/calculo.py motor/autores/<tipo>/<pasta>/pacote.json
```

Os helpers das pastas irmãs `estrutura_comum` e `comum` (e `../tubulao/estrutura_comum`) são carregados antes do autor. `_maestro.py` (`rodar_autores(tipo, ...)`, `padrao`, `_guardar_autores`) é o maestro genérico, carregado logo depois de `_base.py`. Os pacotes dos
tubulões foram gerados do 1º solo do 1º exemplo (`arrancamento_biarez/exemplo.json`) com `"modo": "pacotes"`,
e o `estrutural` vem do cálculo completo desse solo.
