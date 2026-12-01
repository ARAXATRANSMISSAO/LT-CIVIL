// Importação das hipóteses de carga (.xlsx ou .csv) com o tipo de carga de cada hipótese (vento × construção).
(function (raiz) {
  'use strict';

  const formato = (raiz.F2 && raiz.F2.formato) || (typeof require === 'function' ? require('./formato.js') : null);
  const KGF = { kgf: 1, tf: 1000, kn: 101.971621 };
  const ROTULOS = { torre: 'torre', hipotese: 'hipotese', descricao: 'descricao', tipo: 'tipo', carga: 'carga', v: 'v', t: 't', l: 'l' };

  const normal = s => String(s === undefined || s === null ? '' : s).normalize('NFD').replace(/[̀-ͯ]/g, '').trim().toLowerCase();

  // Tipo de carga pelas palavras do texto: vento → 1,3; construção, montagem ou manutenção → 1,0.
  function classificar(texto) {
    const t = normal(texto);
    if (!t) return null;
    if (/(constru|montag|manut)/.test(t)) return 'construcao';
    if (/vento/.test(t)) return 'vento';
    return null;
  }

  function lerArquivo(nome, conteudo) {
    if (/\.xlsx?$/i.test(nome)) {
      const X = raiz.XLSX;
      if (!X) throw new Error('biblioteca de planilhas (XLSX) não carregada');
      const wb = X.read(conteudo, { type: typeof conteudo === 'string' ? 'binary' : 'array' });
      const ws = wb.Sheets[wb.SheetNames[0]];
      return X.utils.sheet_to_json(ws, { header: 1, raw: true, defval: '' });
    }
    let txt = conteudo;
    if (typeof conteudo !== 'string') {
      // o CSV do Excel em português sai em Windows-1252; UTF-8 inválido → tenta Windows-1252
      try { txt = new TextDecoder('utf-8', { fatal: true }).decode(conteudo); }
      catch (e) { txt = new TextDecoder('windows-1252').decode(conteudo); }
    }
    txt = txt.replace(/^﻿/, '');
    const sep = txt.includes(';') ? ';' : '\t';
    return txt.split(/\r?\n/).map(l => l.split(sep).map(c => c.trim()));
  }

  function interpretar(linhas, { codigosFornecedor = {}, fornecedor, unidade } = {}) {
    const c = { unidade: 'kgf', unidadeLida: false, sistema: 'ort', fornecedor: fornecedor || '', torres: {}, problemas: [], naoClassificadas: [] };
    const definirUnidade = u => { c.unidade = u === 'kn' ? 'kN' : u; c.unidadeLida = true; };
    if (unidade) definirUnidade(normal(unidade));   // escolhida na conferência: prevalece sobre o arquivo
    let cab = null, semCabecalho = 0;
    linhas.forEach((linha, i) => {
      const n = i + 1;
      const celulas = linha.map(x => (x === undefined || x === null ? '' : x));
      if (celulas.every(x => String(x).trim() === '')) return;
      if (!cab) {
        const chaves = celulas.map(normal);
        if (chaves.includes('hipotese') && chaves.includes('v')) {
          cab = {};
          chaves.forEach((k, j) => { if (ROTULOS[k] && !(k in cab)) cab[k] = j; });
          return;
        }
        const k = chaves[0];
        const valor = String(celulas[1] === undefined ? '' : celulas[1]).trim();
        const txtLinha = chaves.join(' ');
        const achada = txtLinha.match(/unidade\s*[:=]?\s*(kgf|tf|kn)\b/) || txtLinha.match(/\bem\s+(kgf|tf|kn)\b/);
        if (k === 'unidade' && valor) {
          const u = normal(valor);
          if (!(u in KGF)) c.problemas.push({ linha: n, msg: `Unidade "${valor}" não reconhecida (use kgf, tf ou kN).` });
          else if (!unidade) definirUnidade(u);
        } else if (achada) {
          if (!unidade) definirUnidade(achada[1]);
        } else if (k.startsWith('unidade')) {
          c.problemas.push({ linha: n, msg: `Unidade "${celulas.join(' ').trim()}" não reconhecida (use kgf, tf ou kN).` });
        } else if (k === 'sistema') {
          const sv = normal(valor);
          c.sistema = sv.startsWith('ret') ? 'ret' : sv.startsWith('obl') ? 'obl' : 'ort';
        } else if (k === 'fornecedor') {
          c.fornecedor = valor || c.fornecedor;
        } else {
          semCabecalho += 1;   // linha que não é cabeçalho nem metadado, antes de achar o cabeçalho
        }
        return;
      }
      const pega = k => (cab[k] === undefined ? '' : celulas[cab[k]]);
      const torre = String(pega('torre')).trim() || 'Torre';
      const hipotese = String(pega('hipotese')).trim();
      const tipo = normal(pega('tipo'));
      const lado = tipo.startsWith('compr') ? 'compressao' : tipo.startsWith('tra') ? 'tracao' : null;
      if (!hipotese) return c.problemas.push({ linha: n, msg: 'Hipótese sem nome.' });
      if (!lado) return c.problemas.push({ linha: n, msg: `Hipótese ${hipotese}: Tipo deve ser Compressão ou Tração.` });
      const fator = KGF[normal(c.unidade)];
      const valores = {};
      for (const [k, campo] of [['v', 'vertical_kgf'], ['t', 'transversal_kgf'], ['l', 'longitudinal_kgf']]) {
        const bruto = pega(k);
        const vazio = String(bruto).trim() === '';
        const x = vazio ? (k === 'v' ? NaN : 0) : formato.num(bruto);
        if (Number.isNaN(x)) return c.problemas.push({ linha: n, msg: `Hipótese ${hipotese}: valor de ${k.toUpperCase()} inválido ou vazio ("${bruto}").` });
        valores[campo] = x * fator;
      }
      const descricao = String(pega('descricao')).trim();
      let tipo_carga = classificar(pega('carga')), origem = tipo_carga ? 'coluna Carga' : null;
      if (!tipo_carga) { tipo_carga = classificar(descricao); origem = tipo_carga ? 'descrição' : null; }
      if (!tipo_carga) {
        const conhecido = (codigosFornecedor[c.fornecedor] || {})[hipotese];
        if (conhecido) { tipo_carga = conhecido; origem = 'código do fornecedor'; }
      }
      if (!tipo_carga) c.naoClassificadas.push({ torre, hipotese });
      const t = c.torres[torre] || (c.torres[torre] = { compressao: [], tracao: [] });
      t[lado].push(Object.assign({ hipotese, descricao, tipo_carga, origem }, valores));
    });
    // modelo em branco (só metadados) não é problema; dados sem cabeçalho são
    if (!cab && semCabecalho) c.problemas.push({ linha: 0, msg: 'Cabeçalho não encontrado (precisa das colunas Hipótese e V).' });
    return c;
  }

  function aplicar(estado, c) {
    const e = JSON.parse(JSON.stringify(estado));
    e.codigosFornecedor = e.codigosFornecedor || {};
    for (const [nome, cargas] of Object.entries(c.torres)) {
      let t = e.torres.find(x => x.nome === nome);
      if (!t) {
        const est = raiz.F2 && raiz.F2.estado;
        t = est ? est.torreVazia('t' + (e.torres.length + 1) + '_' + Date.now(), nome)
                : { id: 't' + (e.torres.length + 1), nome, cargas: { ort: { compressao: [], tracao: [] }, ret: { compressao: [], tracao: [] } } };
        e.torres.push(t);
      }
      const limpa = h => ({ hipotese: h.hipotese, descricao: h.descricao, tipo_carga: h.tipo_carga,
                            vertical_kgf: h.vertical_kgf, transversal_kgf: h.transversal_kgf, longitudinal_kgf: h.longitudinal_kgf });
      t.cargas[c.sistema] = { compressao: cargas.compressao.map(limpa), tracao: cargas.tracao.map(limpa) };
      t.sistema = c.sistema;
      if (c.fornecedor) {
        t.fornecedor = c.fornecedor;
        const mapa = e.codigosFornecedor[c.fornecedor] || (e.codigosFornecedor[c.fornecedor] = {});
        for (const h of cargas.compressao.concat(cargas.tracao)) if (h.tipo_carga) mapa[h.hipotese] = h.tipo_carga;
      }
    }
    return e;
  }

  function modeloXlsx() {
    const X = raiz.XLSX;
    const ws = X.utils.aoa_to_sheet([
      ['Unidade', 'kgf'], ['Sistema', 'Ortogonais'], ['Fornecedor', ''], [],
      ['Torre', 'Hipótese', 'Descrição', 'Tipo', 'Carga', 'V', 'T', 'L'],
    ]);
    ws['!cols'] = [{ wch: 10 }, { wch: 12 }, { wch: 34 }, { wch: 12 }, { wch: 12 }, { wch: 10 }, { wch: 10 }, { wch: 10 }];
    const wb = X.utils.book_new();
    X.utils.book_append_sheet(wb, ws, 'Cargas');
    return X.write(wb, { type: 'array', bookType: 'xlsx' });
  }

  const api = { classificar, lerArquivo, interpretar, aplicar, modeloXlsx, KGF };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.importacao = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
