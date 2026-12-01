// Números no padrão brasileiro: uma função para mostrar (fmt) e uma para ler (num), usadas em todo o programa.
(function (raiz) {
  'use strict';

  const CASAS = { m: 2, m3: 2, kgf: 0, kg: 0, fs: 2, tensao: 2, graus: 1, mm: 1, cm: 0, rs: 2 };

  function fmt(v, casas) {
    if (v === null || v === undefined || v === '' || (typeof v === 'number' && Number.isNaN(v))) return '—';
    if (typeof v !== 'number') return String(v);
    const d = casas === undefined ? 2 : casas;
    return v.toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
  }

  function fmtG(v, grandeza) {
    return fmt(v, CASAS[grandeza]);
  }

  // Lê "0,8", "0.8", "1.234,5", "1 234,5", "40.000", "1,234.5". Devolve NaN quando a leitura é ambígua.
  function num(t) {
    if (typeof t === 'number') return t;
    if (t === null || t === undefined) return NaN;
    let s = String(t).replace(/[\s   ]/g, '');
    if (s === '' || !/^[-+]?[\d.,]+$/.test(s)) return NaN;
    const sinal = /^[-+]/.test(s) ? s[0] : '';
    s = s.replace(/^[-+]/, '');
    const temV = s.includes(','), temP = s.includes('.');
    const milharOk = (parte, sep) => {
      const g = parte.split(sep);
      return g[0].length >= 1 && g[0].length <= 3 && g.slice(1).every(x => x.length === 3);
    };
    let normal;
    if (temV && temP) {
      const dec = s.lastIndexOf(',') > s.lastIndexOf('.') ? ',' : '.';
      const mil = dec === ',' ? '.' : ',';
      const [inteira, frac, ...resto] = s.split(dec);
      if (resto.length || frac === undefined || frac.includes(mil) || !milharOk(inteira, mil)) return NaN;
      normal = inteira.split(mil).join('') + '.' + frac;
    } else if (temV) {
      const partes = s.split(',');
      if (partes.length !== 2) return NaN;
      normal = partes[0] + '.' + partes[1];
    } else if (temP) {
      const partes = s.split('.');
      // como na v1: "40.000" e "1.234.567" são milhar; "0.8", "12.5" e "0.250" são decimal
      const milhar = partes.length > 1 && partes[0] !== '0' && milharOk(s, '.');
      if (milhar) normal = partes.join('');
      else if (partes.length === 2) normal = s;
      else return NaN;
    } else {
      normal = s;
    }
    if (normal === '' || normal === '.') return NaN;
    return Number(sinal + normal);
  }

  const api = { CASAS, fmt, fmtG, num };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.formato = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
