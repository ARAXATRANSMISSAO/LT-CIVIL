// Aba Dimensionamento: HTML da comparação dos tipos de fundação por solo (funções puras, testadas sem navegador).
(function (raiz) {
  'use strict';

  const F2 = () => raiz.F2 || {};
  const T = () => F2().tipos || (typeof require === 'function' ? require('./tipos.js') : null);
  const fmt = (v, d) => (v === null || v === undefined ? '—' : F2().formato.fmt(v, d));
  const esc = s => String(s === undefined || s === null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

  function situacao(c) {
    if (c.calculando) return `calculando…${typeof c.progresso === 'number' ? ` ${Math.round(c.progresso * 100)} %` : ''}`;
    if (c.erro) return `erro — ${c.erro}`;
    if (c.motivo) return `não atende — ${c.motivo}`;
    if (c.verificacao) return c.verificacao.atende ? 'atende' : 'não atende';
    return 'não calculado';
  }

  /**
   * tabelaComparativa(solo, porTipo, adotado) → html
   * porTipo[tipoId] = { verificacao, geometria, erro, motivo, calculando, progresso }
   */
  function tabelaComparativa(solo, porTipo, adotado) {
    const tipos = T().LISTA;
    const cel = id => porTipo[id] || {};
    const classe = id => (id === adotado ? ' class="adotado"' : '');
    const cab = `<tr><th>Esforço</th><th class="num">Mín.</th>${tipos.map(t => `<th${classe(t.id)}>${esc(t.nome)}${t.id === adotado ? ' <small>adotado</small>' : ''}</th>`).join('')}</tr>`;
    const linha = (rot, minimo, f) => `<tr><td>${rot}</td><td class="num">${minimo}</td>${tipos.map(t => f(t.id, cel(t.id))).join('')}</tr>`;
    const td = (id, txt, extra = '') => `<td${id === adotado ? ' class="adotado"' : ''}${extra}>${txt}</td>`;

    const linhas = [linha('Geometria', '', (id, c) => td(id, esc(c.geometria ? T().textoGeometria(c.geometria, id) : '—')))];
    for (const [k, rot] of T().ESFORCOS) {
      const minimo = k === 'rigidez' || k === 'base' ? '' : fmt(T().FS_MINIMO, 2);
      linhas.push(linha(rot, minimo, (id, c) => {
        const e = T().celulaEsforco(c.verificacao, k, id);
        const hip = e.hipotese ? ` <small>${esc(e.hipotese)}</small>` : '';
        return `<td class="${e.falha ? 'falha' : 'num'}${id === adotado ? ' adotado' : ''}">${esc(e.texto)}${hip}</td>`;
      }));
    }
    linhas.push(linha('Governa', '', (id, c) => {
      const g = c.verificacao && c.verificacao.governa;
      const nome = g && (T().ESFORCOS.find(e => e[0] === g.verificacao) || [])[1];
      return td(id, nome ? `${esc(nome)}${g.fs !== null && g.fs !== undefined ? ` (${fmt(g.fs, 2)})` : ''}` : '—');
    }));
    const valores = [['Profundidade (m)', 'profundidade', 2], ['Concreto (m³)', 'concreto', 2], ['Aço (kg)', 'aco', 0], ['Escavação (m³)', 'escavacao', 2]];
    for (const [rot, k, casas] of valores) {
      linhas.push(linha(rot, '', (id, c) => td(id, c.verificacao ? fmt(T().resumo(c.verificacao, id)[k], casas) : '—', ' style="text-align:right"')));
    }
    for (const [rot, k] of [['N1', 'n1'], ['N2', 'n2'], ['Base', 'base']]) {
      linhas.push(linha(rot, '', (id, c) => td(id, esc((c.verificacao && T().resumo(c.verificacao, id)[k]) || '—'))));
    }
    linhas.push(linha('Situação', '', (id, c) => {
      const ruim = c.erro || c.motivo || (c.verificacao && !c.verificacao.atende);
      return `<td class="${ruim ? 'falha' : ''}${id === adotado ? ' adotado' : ''}">${esc(situacao(c))}</td>`;
    }));
    linhas.push(linha('', '', (id, c) => {
      const pode = c.verificacao && c.verificacao.atende && !c.erro && !c.motivo && !c.calculando;
      const adotar = id === adotado ? '<b>Adotado</b>'
        : (pode ? `<button data-acao="adotarTipo" data-solo="${esc(solo)}" data-tipo="${id}">Adotar</button>` : '');
      return td(id, `${adotar} <button class="discreto" data-acao="detalhe" data-solo="${esc(solo)}" data-tipo="${id}">Ver cálculo</button>`);
    }));
    return `<table class="comparacao"><thead>${cab}</thead><tbody>${linhas.join('')}</tbody></table>
      <p class="nota">FS calculados com as cargas majoradas por γf (geotécnico e estrutural): o mínimo exigido é 1,00. Em vermelho, o que não atende.</p>`;
  }

  const api = { tabelaComparativa };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.dimensionamento = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
