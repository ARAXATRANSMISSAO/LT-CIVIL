# Mudanças de resultado da 2.0 em relação à versão 1

Gerado por `python 2.0/ferramentas/comparar_v1.py` nos casos sintéticos de `2.0/tests/casos/`.
Cada diferença é reproduzida aplicando a mudança intencional ao código da versão 1.

| Mudança | Onde |
|---|---|
| tan φ com 6 casas | `fatores_solo` (tubulões): a v1 usava 6 casas no 1º solo e 4 nos demais |
| fbd até C50 | `Materiais.fbd_mpa`: limite `fck <= 500` corrigido para `<= 50` (NBR 6118); sem efeito até C50 |
| hipóteses da sapata | a sapata aceita mais de 4 hipóteses por tipo (v1: até 4); sem efeito nos casos com até 4 |
| fator 1,3 por tipo de carga | `verificar_geotecnia` (sapata), compressão: σadm da borda × 1,3 nas hipóteses de vento e × 1,0 nas de construção/montagem, conforme o campo `tipo_carga` de cada hipótese (sem o campo = vento). A v1 aplicava 1,3 só na 1ª hipótese |
| torre sem tração | tubulões e sapata calculam sem hipóteses de tração (arrancamento "não se aplica"; N3 da sapata sem esforço); a v1 parava com erro. Sem efeito nos casos com tração |

Campos principais alterados: 38 · demais campos alterados (mesmas causas): 108 · não explicados: 0

| Caso | Campo | v1 | 2.0 | Mudança |
|---|---|---|---|---|
| sapata_1 | `resultados.I.FS_compressao_min` | 3.6022517707289357 | 4.681952700534784 | fator 1,3 por tipo de carga |
| sapata_1 | `resultados.I.hip_compressao` | 2 | 1 | fator 1,3 por tipo de carga |
| sapata_1 | `resultados.II.FS_compressao_min` | 3.905519589000473 | 5.076142438284742 | fator 1,3 por tipo de carga |
| sapata_1 | `resultados.II.hip_compressao` | 2 | 1 | fator 1,3 por tipo de carga |
| sapata_1 | `resultados.III.FS_compressao_min` | 2.8100096980566547 | 3.6522876139722884 | fator 1,3 por tipo de carga |
| sapata_1 | `resultados.III.hip_compressao` | 2 | 1 | fator 1,3 por tipo de carga |
| sapata_1 | `tabelas.I.compressao[1].FS_compressao` | 3.6022517707289357 | 4.6829273019476165 | fator 1,3 por tipo de carga |
| sapata_1 | `tabelas.II.compressao[1].FS_compressao` | 3.905519589000473 | 5.077175465700615 | fator 1,3 por tipo de carga |
| sapata_1 | `tabelas.III.compressao[1].FS_compressao` | 2.8100096980566547 | 3.653012607473651 | fator 1,3 por tipo de carga |
| sapata_2 | `resultados.I.FS_compressao_min` | 3.803973602457865 | 4.704423117931995 | fator 1,3 por tipo de carga |
| sapata_2 | `resultados.I.hip_compressao` | 3 | 1 | fator 1,3 por tipo de carga |
| sapata_2 | `resultados.III.FS_compressao_min` | 2.65932982284533 | 3.3058899500735897 | fator 1,3 por tipo de carga |
| sapata_2 | `resultados.III.hip_compressao` | 3 | 1 | fator 1,3 por tipo de carga |
| sapata_2 | `resultados.IV.FS_compressao_min` | 0.3434200103296614 | 0.4074362365563398 | fator 1,3 por tipo de carga |
| sapata_2 | `resultados.IV.hip_compressao` | 2 | 1 | fator 1,3 por tipo de carga |
| sapata_2 | `tabelas.I.compressao[1].FS_compressao` | 3.839725998980677 | 4.991643798674881 | fator 1,3 por tipo de carga |
| sapata_2 | `tabelas.I.compressao[2].FS_compressao` | 3.803973602457865 | 4.945165683195225 | fator 1,3 por tipo de carga |
| sapata_2 | `tabelas.III.compressao[1].FS_compressao` | 2.6752752354771117 | 3.4778578061202454 | fator 1,3 por tipo de carga |
| sapata_2 | `tabelas.III.compressao[2].FS_compressao` | 2.65932982284533 | 3.4571287696989295 | fator 1,3 por tipo de carga |
| sapata_2 | `tabelas.IV.compressao[1].FS_compressao` | 0.3434200103296614 | 0.4464460134285599 | fator 1,3 por tipo de carga |
| sapata_2 | `tabelas.IV.compressao[2].FS_compressao` | 0.343703832002868 | 0.44681498160372846 | fator 1,3 por tipo de carga |
| sapata_3 | `resultados.II.FS_compressao_min` | 3.6135619631340807 | 4.697630552074306 | fator 1,3 por tipo de carga |
| sapata_3 | `resultados.III.FS_compressao_min` | 2.641333626513834 | 3.433733714467984 | fator 1,3 por tipo de carga |
| sapata_3 | `tabelas.II.compressao[1].FS_compressao` | 3.8498398223438923 | 5.004791769047061 | fator 1,3 por tipo de carga |
| sapata_3 | `tabelas.II.compressao[2].FS_compressao` | 3.6135619631340807 | 4.697630552074306 | fator 1,3 por tipo de carga |
| sapata_3 | `tabelas.II.compressao[3].FS_compressao` | 5.11966695287729 | 6.655567038740477 | fator 1,3 por tipo de carga |
| sapata_3 | `tabelas.III.compressao[1].FS_compressao` | 2.7718278191744656 | 3.603376164926805 | fator 1,3 por tipo de carga |
| sapata_3 | `tabelas.III.compressao[2].FS_compressao` | 2.641333626513834 | 3.433733714467984 | fator 1,3 por tipo de carga |
| sapata_3 | `tabelas.III.compressao[3].FS_compressao` | 3.491049789021192 | 4.258427739770361 | fator 1,3 por tipo de carga |
| sapata_4 | `resultados.I.FS_compressao_min` | 3.6022517707289357 | 4.681952700534784 | fator 1,3 por tipo de carga |
| sapata_4 | `resultados.I.hip_compressao` | 2 | 1 | fator 1,3 por tipo de carga |
| sapata_4 | `resultados.II.FS_compressao_min` | 3.905519589000473 | 5.076142438284742 | fator 1,3 por tipo de carga |
| sapata_4 | `resultados.II.hip_compressao` | 2 | 1 | fator 1,3 por tipo de carga |
| sapata_4 | `resultados.III.FS_compressao_min` | 2.8100096980566547 | 3.6522876139722884 | fator 1,3 por tipo de carga |
| sapata_4 | `resultados.III.hip_compressao` | 2 | 1 | fator 1,3 por tipo de carga |
| sapata_4 | `tabelas.I.compressao[1].FS_compressao` | 3.6022517707289357 | 4.6829273019476165 | fator 1,3 por tipo de carga |
| sapata_4 | `tabelas.II.compressao[1].FS_compressao` | 3.905519589000473 | 5.077175465700615 | fator 1,3 por tipo de carga |
| sapata_4 | `tabelas.III.compressao[1].FS_compressao` | 2.8100096980566547 | 3.653012607473651 | fator 1,3 por tipo de carga |
