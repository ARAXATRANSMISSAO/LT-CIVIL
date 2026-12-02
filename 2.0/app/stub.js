// E, inclinação e e1 do stub — porta de calcular_stub (motor/fundacoes/tubulao_comum.py) para mostrar na aba Torre.
// E = H·√(sec² − 1), com H = altura vertical do stub (equação da planilha, confirmada pela engenheira).
(function (raiz) {
  'use strict';

  const DIRECOES = [
    ['real', 'secante_beta_real', 'e_real_mm', 'sec β real'],
    ['trans', 'secante_alfa_transversal', 'e_trans_mm', 'sec α transversal'],
    ['long', 'secante_alfa_longitudinal', 'e_long_mm', 'sec α longitudinal'],
  ];
  const vazio = erro => ({ E_real_mm: null, E_trans_mm: null, E_long_mm: null, E_real_calc_mm: null, E_trans_calc_mm: null,
                           E_long_calc_mm: null, inclinacao_pct: null, e1_mm: null, erro });
  const numero = x => typeof x === 'number' && Number.isFinite(x);

  function calcular(stub) {
    const s = stub || {};
    const H = s.altura_vertical_mm;
    if (!numero(H) || H <= 0) return vazio('Altura vertical do stub deve ser maior que zero.');
    const r = vazio(null);
    for (const [d, sec, dig, nome] of DIRECOES) {
      const x = s[sec];
      if (!numero(x) || x < 1) return vazio(`${nome} deve ser maior ou igual a 1.`);
      r[`E_${d}_calc_mm`] = H * Math.sqrt(x * x - 1);
      r[`E_${d}_mm`] = numero(s[dig]) ? s[dig] : r[`E_${d}_calc_mm`];
    }
    r.inclinacao_pct = Math.trunc(r.E_real_mm / H * 100000) / 1000;
    r.e1_mm = r.inclinacao_pct / 100 * ((s.altura_enterrada_mm || 0) - (s.nivel_concreto_mm || 0)) / 2;
    return r;
  }

  const api = { calcular };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.stub = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
