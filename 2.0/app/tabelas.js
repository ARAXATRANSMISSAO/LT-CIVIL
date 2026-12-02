// Tabelas do "cálculo executado" (aba Dimensionamento) — definições copiadas da v1 (v1_referencia/ui.js: defsBase, defsSap, defsTabelas),
// com os mesmos rótulos, unidades e casas. Números em pt-BR. Gerado por ferramentas (ver plano de 02/12); edite com cuidado.
(function (raiz) {
  'use strict';

  const F2 = () => raiz.F2 || {};
  const esc = s => String(s === undefined || s === null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

  function defsSap() {
    return {
      verif: [
        ['Geometria e rigidez', [['A_m', 'Lado da base A', 'm', 2], ['a_m', 'Lado do fuste a', 'm', 2], ['La_m', 'Altura do talude La', 'm', 2], ['Lb_m', 'Altura da borda Lb', 'm', 2], ['Lf_m', 'Altura do fuste Lf', 'm', 2], ['L_m', 'Profundidade L', 'm', 2], ['D_m', 'D = La + Lf', 'm', 2], ['Dc_m', 'Dc = 2,5·(A − a)', 'm', 2], ['rigidez', 'Rigidez', '', null], ['vent_m3', 'Volume enterrado', 'm³', 3], ['reaterro_m3', 'Reaterro', 'm³', 3], ['Pmin_kgf', 'Peso próprio mín.', 'kgf', 0], ['Pmax_kgf', 'Peso próprio máx.', 'kgf', 0], ['Ps_kgf', 'Peso do solo', 'kgf', 0]]],
        ['Compressão e deslizamento', [['sigma_adm_calc', 'σadm calculada', 'kgf/cm²', 3], ['sigma_empirica', 'σadm empírica', 'kgf/cm²', 3], ['sigma_media_max', 'σ média máx.', 'kgf/cm²', 3], ['sigma_borda_max', 'σ borda máx.', 'kgf/cm²', 3], ['FS_compressao_min', 'FS compressão', '', 2], ['hip_compressao', 'Hipótese crítica', '', null], ['FS_empirico_min', 'FS empírico', '', 2], ['compressao', 'Situação compressão', '', null], ['FS_deslizamento_min', 'FS deslizamento', '', 2], ['hip_deslizamento', 'Hipótese crítica', '', null], ['deslizamento', 'Situação deslizamento', '', null]]],
        ['Tração — arrancamento e tombamento', [['Qrt_kgf', 'Qrt (Biarez)', 'kgf', 0], ['FS_arrancamento_min', 'FS arrancamento', '', 2], ['hip_arrancamento', 'Hipótese crítica', '', null], ['arrancamento', 'Situação arrancamento', '', null], ['FS_tombamento_min', 'FS tombamento', '', 2], ['FS_USBR_min', 'FS USBR', '', 2], ['hip_tombamento', 'Hipótese crítica', '', null], ['tombamento', 'Situação tombamento', '', null]]],
      ],
      arm: [
        ['Armaduras adotadas e punção', [['base_txt', 'Base N3/N4 (por direção)', '', null], ['base_As_cm2', 'As base', 'cm²', 2], ['N3_transpasse_cm', 'Transpasse N3', 'cm', 0], ['N4_transpasse_cm', 'Transpasse N4', 'cm', 0], ['N1_txt', 'Fuste N1', '', null], ['N1_As_req_cm2', 'As requerida N1', 'cm²', 2], ['N1_As_cm2', 'As adotada N1', 'cm²', 2], ['N1_esp_cm', 'Espaçamento N1', 'cm', 1], ['N1_transpasse_cm', 'Transpasse N1', 'cm', 0], ['N1_metodo', 'Método N1', '', null], ['N1_MRd_kgfm', 'MRd N1 (barras adotadas)', 'kgf·m', 0], ['N1_utilizacao', 'Utilização N1 Md / MRd', '', 2], ['N2_txt', 'Estribos N2', '', null], ['N2_Vd_kgf', 'Vd', 'kgf', 0], ['N2_Vc_kgf', 'Vc', 'kgf', 0], ['N2_Vsw_kgf', 'Vsw', 'kgf', 0], ['N2_VRd2_kgf', 'VRd2', 'kgf', 0], ['FS_puncao_min', 'FS punção', '', 2], ['puncao', 'Situação punção', '', null]]],
      ],
    };
  }

  function defsBase() {
    return {
      verif: [
        ['Verificação à compressão', [['D_m', 'Diâmetro', 'm', 2], ['L_enterrado_m', 'Comprimento enterrado', 'm', 2], ['sigma_solicitante_kgf_cm2', 'Tensão solicitante', 'kgf/cm²', 2], ['sigma_admissivel_kgf_cm2', 'Tensão admissível', 'kgf/cm²', 2], ['compressao', 'Situação', '', null]]],
        ['Verificação ao tombamento', [['momento_solicitante_kgfm', 'Momento solicitante', 'kgf·m', 1], ['momento_resistente_kgfm', 'Momento resistente', 'kgf·m', 1], ['fs_tombamento', 'FS', '', 2], ['tombamento', 'Situação', '', null]]],
        ['Verificação ao arrancamento (Grenoble)', [['tracao_solicitante_kgf', 'Tração solicitante', 'kgf', 1], ['resistencia_arrancamento_kgf', 'Resistência ao arrancamento', 'kgf', 2], ['fs_arrancamento', 'FS', '', 2], ['arrancamento', 'Situação', '', null]]],
      ],
      arm: [
        ['Armadura longitudinal — N1', [['hipotese_compressao_n1', 'Hipótese crítica compressão', '', null], ['Nd_compressao_kgf', 'Nd compressão', 'kgf', 0], ['Md_compressao_kgfm', 'Md compressão', 'kgf·m', 0], ['hipotese_tracao_n1', 'Hipótese crítica tração', '', null], ['Nd_tracao_kgf', 'Nd tração', 'kgf', 0], ['Md_tracao_kgfm', 'Md tração', 'kgf·m', 0], ['nu', 'ν — convenção do ábaco (referência)', '', 3], ['mu', 'μ — convenção do ábaco (referência)', '', 3], ['omega', 'ω (envoltória)', '', 3], ['omega_abaco', 'ω pelo ábaco (referência)', '', 3], ['rho_percentual', 'ρ', '%', 3], ['As_calculada_cm2', 'As calculada', 'cm²', 2], ['As_minima_cm2', 'As mínima', 'cm²', 2], ['As_requerida_cm2', 'As requerida', 'cm²', 2], ['As_adotada_cm2', 'As adotada', 'cm²', 2], ['bitola_longitudinal_mm', 'Bitola escolhida', 'mm', 1], ['quantidade_minima_por_area', 'Nº mínimo por área', '', 0], ['quantidade_barras', 'Nº adotado de barras', '', 0], ['espacamento_longitudinal_cm', 'Espaçamento', 'cm', 1], ['faixa_espacamento_n1', 'Classificação', '', null], ['transpasse_calculado_cm', 'Transpasse calculado (deste solo)', 'cm', 0], ['transpasse_cm', 'Transpasse adotado (maior entre os solos)', 'cm', 0], ['metodo_n1', 'Método de cálculo', '', null], ['caso_governante_n1', 'Hipótese que governa As', '', null], ['hipotese_verificacao_n1', 'Hipótese de maior Md/MRd (barras adotadas)', '', null], ['MRd_n1_kgfm', 'MRd com as barras adotadas', 'kgf·m', 0], ['utilizacao_n1', 'Utilização Md / MRd', '', 2]]],
        ['Cisalhamento e armadura transversal — N2', [['Vd_kgf', 'Vd', 'kgf', 1], ['Vc_kgf', 'Vc', 'kgf', 0], ['Vsw_phi6_3_15cm_kgf', 'Vsw Ø6,3 — s=15 cm', 'kgf', 0], ['Vsw_phi6_3_10cm_kgf', 'Vsw Ø6,3 — s=10 cm', 'kgf', 0], ['Vsw_phi8_15cm_kgf', 'Vsw Ø8 — s=15 cm', 'kgf', 0], ['Vsw_phi8_10cm_kgf', 'Vsw Ø8 — s=10 cm', 'kgf', 0], ['bitola_estribo_adotada_mm', 'Bitola adotada', 'mm', 1], ['espacamento_estribo_adotado_cm', 'Espaçamento adotado', 'cm', 0], ['Vsw_kgf', 'Vsw adotado', 'kgf', 0], ['criterio_Vsw_maior_Vd', 'Vsw > Vd', '', null], ['Vrd3_kgf', 'Vrd3', 'kgf', 0], ['Vrd2_kgf', 'Vrd2', 'kgf', 0], ['fs_cisalhamento', 'FS', '', 2], ['cisalhamento', 'Situação final', '', null]]],
      ],
    };
  }

  function definicoes(ft) {
    if (ft === 'sap') return defsSap();
    const d = defsBase();
    if (ft === 'tcb') {
      d.verif[0][1] = [['D_m', 'Diâmetro do fuste Df', 'm', 2], ['Db_m', 'Diâmetro da base Db', 'm', 2], ['La_m', 'Altura do alargamento La', 'm', 2], ['Lb_m', 'Altura do rodapé Lb', 'm', 2], ['Lf_m', 'Fuste reto Lf', 'm', 2], ['L_enterrado_m', 'Comprimento enterrado', 'm', 2], ['profundidade_admissivel_m', 'Profundidade p/ σadm', 'm', 2], ['comprimento_atrito_m', 'Trecho de atrito (L − 1,5·Db)', 'm', 2]].concat(d.verif[0][1].slice(2));
      d.verif[2][1] = [['tracao_solicitante_kgf', 'Tração solicitante', 'kgf', 1], ['resistencia_base_kgf', 'Resistência da base', 'kgf', 1], ['resistencia_fuste_kgf', 'Resistência do fuste', 'kgf', 1], ['peso_proprio_min_kgf', 'Peso próprio (G mín)', 'kgf', 1]].concat(d.verif[2][1].slice(1));
    }
    return d;
  }

  const RUIM = /^(REVER|NÃO ATENDE|NAO ATENDE|NÃO)$/i;

  function valor(v, casas) {
    if (v === undefined || v === null || v === '') return '—';
    if (typeof v === 'boolean') return v ? 'Sim' : 'Não';
    if (casas === null || typeof v !== 'number') return String(v);
    return F2().formato.fmt(v, casas);
  }

  /** html(res, ft, solo): tabelas de verificação e de armaduras de um solo, a partir da saída de api.verificar. */
  function html(res, ft, solo) {
    const r = res && res.resultados && res.resultados[solo];
    if (!r) return '<p class="nota">Sem resultado de cálculo para este solo.</p>';
    const d = definicoes(ft);
    return d.verif.concat(d.arm).map(([titulo, campos]) => {
      const linhas = campos.map(([k, rot, un, casas]) => {
        const t = valor(r[k], casas);
        const ruim = typeof r[k] === 'string' && RUIM.test(r[k].trim());
        return `<tr><td>${esc(rot)}</td><td>${esc(un)}</td><td class="${ruim ? 'falha' : 'num'}">${esc(t)}</td></tr>`;
      }).join('');
      return `<h3>${esc(titulo)}</h3><table class="calculo"><thead><tr><th>Grandeza</th><th>Unid.</th><th class="num">Solo ${esc(solo)}</th></tr></thead><tbody>${linhas}</tbody></table>`;
    }).join('');
  }

  const api = { definicoes, html };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.tabelas = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
