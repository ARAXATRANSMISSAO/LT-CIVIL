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
      linhas.push(...linhasDeAutores(solo, k, tipos, cel, adotado));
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

  const CRITERIO = { conservador: '(mais conservador)', escolha: '(escolha do engenheiro)' };

  // sub-linhas do esforço: uma por autor; com mais de um autor, o seletor de troca fica na primeira
  function linhasDeAutores(solo, esforco, tipos, cel, adotado) {
    const porTipo = {};
    for (const t of tipos) porTipo[t.id] = T().linhasAutores(cel(t.id).verificacao, esforco, t.id);
    const n = Math.max(0, ...Object.values(porTipo).map(l => l.length));
    const out = [];
    for (let i = 0; i < n; i++) {
      const tds = tipos.map(t => {
        const l = porTipo[t.id], a = l[i];
        const cls = [a && a.vale ? 'vale' : '', t.id === adotado ? 'adotado' : ''].filter(Boolean).join(' ');
        if (!a) return `<td${cls ? ` class="${cls}"` : ''}></td>`;
        let fs = a.fs === null || a.fs === undefined ? (a.atende ? 'atende' : 'não atende') : fmt(a.fs, 2);
        if (a.informativo) {
          const d = a.dados || {};
          fs = `y topo ${fmt(d.y_topo_mm, 2)} mm · Mmáx ${fmt(d.M_max_kgfm, 0)} kgf·m (z = ${fmt(d.z_M_max_m, 2)} m)`;
        } else if (a.dados && a.dados.caso) fs += ` · estaca ${a.dados.caso}`;
        const novo = a.situacao && a.situacao !== 'validado' ? ' <small>método novo, validar</small>' : '';
        const marca = a.vale ? ` <small>${CRITERIO[a.criterio] || ''}</small>` : '';
        const hip = a.hipotese ? ` <small>${esc(a.hipotese)}</small>` : '';
        let sel = '';
        const escolhiveis = l.filter(x => !x.informativo);
        if (i === 0 && escolhiveis.length > 1) {
          const atual = (l.find(x => x.vale && x.criterio === 'escolha') || {}).id || '';
          sel = ` <select data-acao-change="trocarAutor" data-solo="${esc(solo)}" data-tipo="${t.id}" data-esforco="${esforco}">${
            [['', 'Mais conservador (automático)']].concat(escolhiveis.map(x => [x.id, x.nome]))
              .map(([v, r]) => `<option value="${esc(v)}"${v === atual ? ' selected' : ''}>${esc(r)}</option>`).join('')}</select>`;
        }
        return `<td${cls ? ` class="${cls}"` : ''}>${esc(a.nome)}: ${esc(fs)}${hip}${marca}${novo}${sel}</td>`;
      }).join('');
      out.push(`<tr class="autor"><td></td><td></td>${tds}</tr>`);
    }
    return out;
  }

  function campo(rotulo, caminho, valor, casas) {
    const v = valor === null || valor === undefined ? '' : F2().formato.fmt(valor, casas);
    return `<label class="campo"><span>${esc(rotulo)}</span><input type="text" inputmode="decimal" data-path="${esc(caminho)}" data-casas="${casas}" value="${esc(v)}"></label>`;
  }

  const digitadaCompleta = (itemTipo, tipo) => T().digitadaCompleta(itemTipo, tipo);

  /**
   * painelDetalhe({solo, tipo, itemTipo, caminho, alternativasHtml, detalhe}) → html
   * detalhe = {run, figuras} | {erro} | {carregando: true} | null
   */
  function painelDetalhe({ solo, tipo, itemTipo, caminho, alternativasHtml, detalhe }) {
    const t = T().porId(tipo), base = `${caminho}.tipos.${tipo}`;
    const modo = itemTipo.modo === 'verificar' ? 'verificar' : 'dimensionar';
    const opcoes = [['dimensionar', 'Programado'], ['verificar', 'Digitado']]
      .map(([v, r]) => `<option value="${v}"${v === modo ? ' selected' : ''}>${r}</option>`).join('');
    let entrada;
    if (modo === 'verificar') {
      const g = itemTipo.geometria || {};
      entrada = `<div class="grade">${t.camposDigitados.map(([k, rot, casas]) => campo(rot, `${base}.geometria.${k}`, g[k], casas)).join('')}</div>
        <div class="acoes"><button class="principal" data-acao="verificarDigitado" data-solo="${esc(solo)}" data-tipo="${tipo}">Verificar</button></div>`;
    } else {
      entrada = alternativasHtml || '<p class="nota">Clique em “Dimensionar e verificar” para a busca automática.</p>';
    }
    let calculo;
    if (!detalhe) calculo = '<p class="nota">Dimensione ou digite a geometria para ver o cálculo.</p>';
    else if (detalhe.carregando) calculo = '<p class="nota">carregando o cálculo…</p>';
    else if (detalhe.erro) calculo = `<div class="aviso-erro">${esc(detalhe.erro)}</div>`;
    else {
      const f = detalhe.figuras || {};
      calculo = `<h3>Desenhos</h3><div class="figuras">${f.corte || ''}${f.planta || ''}</div>
        <h3>Cálculo executado</h3>${F2().tabelas.html(detalhe.run.res, tipo, solo)}`;
    }
    return `<section class="cartao detalhe"><h2>Solo ${esc(solo)} · ${esc(t.nome)} <button class="discreto" data-acao="fecharDetalhe">fechar</button></h2>
      <div class="acoes"><label class="campo inline"><span>Modo</span><select data-path="${esc(base)}.modo" data-texto="1">${opcoes}</select></label></div>
      ${entrada}${calculo}</section>`;
  }

  const api = { tabelaComparativa, painelDetalhe, digitadaCompleta };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.dimensionamento = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
