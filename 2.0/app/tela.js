// Tela da 2.0 (layout C1): funções puras (testadas) e a aplicação (DOM, eventos, navegação).
(function (raiz) {
  'use strict';

  const F2 = () => raiz.F2 || {};
  const fmt = (v, d) => F2().formato.fmt(v, d);
  const num = t => F2().formato.num(t);
  const esc = s => String(s === undefined || s === null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

  const ETAPAS = [['linhas', 'Linhas e torres'], ['torre', 'Torre'], ['cargas', 'Cargas'], ['solos', 'Solos'], ['dimensionamento', 'Dimensionamento'], ['desenho', 'Desenho'], ['memoria', 'Memória de cálculo']];
  const TIPOS = { tsb: 'Tubulão sem base', tcb: 'Tubulão com base', sap: 'Sapata' };
  const VERIF = { compressao: 'Compressão', tombamento: 'Tombamento', arrancamento: 'Arrancamento', deslizamento: 'Deslizamento',
                  puncao: 'Punção', rigidez: 'Rigidez', n1: 'N1', n2: 'N2', vsw: 'Vsw', base: 'Base' };
  const ARTIGO = { compressao: 'a compressão', tombamento: 'o tombamento', arrancamento: 'o arrancamento', deslizamento: 'o deslizamento',
                   puncao: 'a punção', rigidez: 'a rigidez', n1: 'a armadura N1', n2: 'o estribo N2', vsw: 'o estribo (Vsw)', base: 'a armadura da base' };
  const FRASES = {
    esbeltez_90: 'Fuste esbelto demais (λ > 90) para o método disponível.',
    as_maior_8: 'Armadura do fuste acima de 8 % da seção.',
    estribo_nao_atende: 'Nenhuma combinação de estribos atende ao cisalhamento.',
    fora_abaco: 'Esforços fora do ábaco de dimensionamento do fuste.',
    metodo_nao_disponivel: 'Caso fora do modelo implementado (solo coesivo, D ≥ Dc ou L < 1,5 Db).',
    fora_tabela_contato: 'Excentricidade fora da tabela de contato da sapata.',
    fora_tabela_kc: 'Seção da base fora da tabela kc/ks.',
    geometria_invalida: 'Geometria inválida para este solo.',
    fuste_curto: 'Fuste curto demais para os trechos fixos de estribos.',
  };

  const prof = g => g.La + g.Lb + g.Lf;

  // ------------------------------------------------------------------ funções puras

  const textoGeometria = (g, tipo) => F2().tipos.textoGeometria(g, tipo);

  function textoMotivo(m, tipo) {
    if (!m) return '';
    if (m.codigo !== 'nao_atende') return 'Nenhuma opção da grade atende: ' + (FRASES[m.codigo] || m.codigo);
    const g = m.geometria || {};
    const limite = tipo === 'sap' ? `profundidade = ${fmt(prof(g), 2)} m` : `L = ${fmt(g.comprimento_enterrado_m, 2)} m`;
    const geo = tipo === 'sap' ? `A ${fmt(g.A, 2)} e profundidade ${fmt(prof(g), 2)}`
      : tipo === 'tcb' ? `D ${fmt(g.diametro_m, 2)}, Db ${fmt(g.diametro_base_m, 2)} e L ${fmt(g.comprimento_enterrado_m, 2)}`
        : `D ${fmt(g.diametro_m, 2)} e L ${fmt(g.comprimento_enterrado_m, 2)}`;
    let t = `Até ${limite} ${ARTIGO[m.verificacao] || m.verificacao} governa (FS ${fmt(m.fs, 2)} com ${geo}).`;
    if (m.sugestao === 'tubulao_com_base') t += ' Considere tubulão com base.';
    return t;
  }

  function linhaDe(op, rotulo, tipo) {
    const v = op.verificacao || {};
    const q = v.quantitativos && v.quantitativos.linhas;
    const aco = q && q.length ? Math.max(...q.map(l => l.peso_total_kgf || l.aco_total_kg || 0)) : null;
    const gov = v.governa || {};
    return { rotulo, geometria: textoGeometria(op.geometria, tipo), concreto: fmt(v.volume_concreto_m3, 2),
             aco: aco === null ? '—' : fmt(aco, 0), fsMin: fmt(gov.fs, 2), governa: VERIF[gov.verificacao] || '—',
             situacao: op.calculando ? 'calculando…' : (v.atende ? 'atende' : 'não atende') };
  }

  function linhasResultado(r, tipo) {
    if (!r || !r.adotada) return [];
    return [linhaDe(r.adotada, 'Adotada', tipo)].concat((r.alternativas || []).map(a => linhaDe(a, '', tipo)));
  }

  function etapasConcluidas(estado, torreId) {
    const T = estado.torres.find(t => t.id === torreId) || estado.torres[0];
    const C = T.cargas[T.sistema || 'ort'];
    const hs = C.compressao.concat(C.tracao);
    const F = estado.fund[T.id] || {};
    const solos = T.tips.flatMap(tp => {
      const tip = estado.tipificacoes.find(x => x.id === tp);
      return tip ? tip.solos.map(s => ({ s, it: (F[tp] || {})[s.nome] })) : [];
    });
    const numero = x => typeof x === 'number' && Number.isFinite(x);
    const pronto = it => !!(it && it.adotado && it.tipos && F2().tipos.temGeometria(it.tipos[it.adotado], it.adotado));
    return {
      linhas: estado.torres.length > 0,
      torre: !!(T.nome && T.stub && T.stub.altura_vertical_mm > 0),
      cargas: C.compressao.length > 0 && hs.every(h => h.tipo_carga),
      solos: solos.length > 0 && solos.every(({ s }) => s.nome && numero(s.gamma_kgf_m3) && numero(s.phi_graus)),
      dimensionamento: solos.length > 0 && solos.every(({ it }) => pronto(it)),
    };
  }

  // ------------------------------------------------------------------ aplicação

  function campoNum(rotulo, caminho, valor, { casas = 2, travado = false, alterado = false, dica = '' } = {}) {
    return `<label class="campo${alterado ? ' alterado' : ''}"><span>${esc(rotulo)}</span>` +
      `<input type="text" inputmode="decimal" data-path="${esc(caminho)}" data-casas="${casas}" value="${esc(valor === null || valor === undefined ? '' : fmt(valor, casas))}"${travado ? ' disabled' : ''}${dica ? ` title="${esc(dica)}"` : ''}></label>`;
  }

  function campoTxt(rotulo, caminho, valor) {
    return `<label class="campo"><span>${esc(rotulo)}</span><input type="text" data-path="${esc(caminho)}" data-texto="1" value="${esc(valor)}"></label>`;
  }

  function seletor(caminho, valor, opcoes, extra = '') {
    return `<select data-path="${esc(caminho)}" data-texto="1" ${extra}>` +
      opcoes.map(([v, t]) => `<option value="${esc(v)}"${String(v) === String(valor) ? ' selected' : ''}>${esc(t)}</option>`).join('') + '</select>';
  }

  function criarApp(doc, win) {
    const app = {
      estado: null, torreId: null, tipId: null, etapa: 'linhas', conferencia: null, motor: null, statusMotor: 'Motor parado',
      rodando: false, progresso: {}, resultados: {}, verificados: {}, erro: null, aviso: null, preview: null,
      detalhe: null, detalheRun: {},
    };
    const $ = s => doc.querySelector(s);
    let salvarTimer = null;

    let contadorId = 0;
    const novoId = pre => pre + Date.now().toString(36) + (++contadorId);
    const torre = () => app.estado.torres.find(t => t.id === app.torreId) || app.estado.torres[0];
    const tipif = () => app.estado.tipificacoes.find(t => t.id === app.tipId) || app.estado.tipificacoes[0];
    const fundTip = () => {
      const f = app.estado.fund[torre().id] || (app.estado.fund[torre().id] = {});
      return f[tipif().id] || (f[tipif().id] = {});
    };
    // item do solo (estado v3), criado com os padrões quando ainda não existe
    const itemDe = (F, nome) => F[nome] || (F[nome] = F2().estado.itemSolo());
    const padraoOriginal = () => F2().estado.padraoAraxa();

    function setPath(obj, caminho, valor) {
      const p = caminho.split('.');
      let o = obj;
      for (const k of p.slice(0, -1)) o = o[k] === undefined || o[k] === null ? (o[k] = {}) : o[k];
      o[p[p.length - 1]] = valor;
    }
    const getPath = (obj, caminho) => caminho.split('.').reduce((o, k) => (o == null ? undefined : o[k]), obj);

    function mudou() {
      clearTimeout(salvarTimer);
      salvarTimer = setTimeout(() => F2().estado.salvarLocal(app.estado), 400);
      render();
    }

    function baixar(nome, dados, tipo) {
      const blob = dados instanceof Blob ? dados : new Blob([dados], { type: tipo || 'application/octet-stream' });
      const a = doc.createElement('a');
      a.href = win.URL.createObjectURL(blob);
      a.download = nome;
      doc.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => win.URL.revokeObjectURL(a.href), 4000);
    }

    // ---------------- telas
    // visão geral: todas as linhas e as torres de cada uma, para não perder o rastro ao criar torres
    function telaLinhas() {
      const marca = (ok, t) => `<span class="${ok ? 'ok-sim' : 'ok-nao'}">${ok ? '✓' : '·'} ${t}</span>`;
      const blocos = app.estado.linhas.map((l, i) => {
        const torres = app.estado.torres.filter(t => t.linhaId === l.id);
        const linhasTab = torres.map(t => {
          const ok = etapasConcluidas(app.estado, t.id);
          const C = t.cargas[t.sistema || 'ort'];
          const nSolos = t.tips.reduce((n, tp) => n + ((app.estado.tipificacoes.find(x => x.id === tp) || { solos: [] }).solos.length), 0);
          return `<tr${t.id === torre().id ? ' class="adotada"' : ''}><td><button class="link" data-acao="abrirTorre" data-torre="${esc(t.id)}">${esc(t.nome)}</button></td>
            <td class="num">${C.compressao.length} / ${C.tracao.length}</td><td class="num">${nSolos}</td>
            <td>${marca(ok.cargas, 'cargas')} ${marca(ok.solos, 'solos')} ${marca(ok.dimensionamento, 'dimensionamento')}</td></tr>`;
        }).join('');
        return `<section class="cartao"><h2>${esc(l.nome)} <small>${torres.length} torre(s)</small></h2>
          ${torres.length ? `<table><thead><tr><th>Torre</th><th class="num">Hipóteses (C / T)</th><th class="num">Solos</th><th>Situação</th></tr></thead><tbody>${linhasTab}</tbody></table>`
                          : '<p class="nota">Nenhuma torre nesta linha.</p>'}
          <div class="acoes"><button data-acao="novaTorreNaLinha" data-linha="${esc(l.id)}">+ Torre nesta linha</button>${campoTxt('Renomear linha', `linhas.${i}.nome`, l.nome)}</div></section>`;
      }).join('');
      return `<div class="cab"><h1>Linhas e torres</h1><p>Todas as linhas do projeto e as torres de cada uma. Clique numa torre para abri-la.</p></div>
        <section class="cartao"><div class="acoes"><button data-acao="novaLinha">+ Linha</button></div></section>${blocos}`;
    }

    function telaTorre() {
      const T = torre(), i = app.estado.torres.indexOf(T), s = T.stub, b = `torres.${i}`;
      const linhas = app.estado.linhas.map(l => [l.id, l.nome]);
      return `<div class="cab"><h1>Torre</h1><p>Linha, estrutura, stub e geometria da torre.</p></div>
      <section class="cartao"><h2>Identificação</h2><div class="grade">
        <label class="campo"><span>Torre</span>${seletor('_torre', T.id, app.estado.torres.map(t => [t.id, t.nome]), 'data-acao-change="trocarTorre"')}</label>
        ${campoTxt('Nome da torre', b + '.nome', T.nome)}
        <label class="campo"><span>Linha</span>${seletor(b + '.linhaId', T.linhaId, linhas)}</label>
        ${campoTxt('Nome da linha', `linhas.${app.estado.linhas.findIndex(l => l.id === T.linhaId)}.nome`, (app.estado.linhas.find(l => l.id === T.linhaId) || {}).nome)}
        ${campoTxt('Fornecedor da torre', b + '.fornecedor', T.fornecedor)}
      </div><div class="acoes"><button data-acao="novaTorre">+ Torre</button> <button data-acao="duplicarTorre">Duplicar</button> <button data-acao="excluirTorre" class="perigo">Excluir</button></div></section>
      <section class="cartao"><h2>Stub</h2><div class="grade">
        ${campoTxt('Código do stub', b + '.stub.codigo', s.codigo)}
        ${campoNum('Altura real (mm)', b + '.stub.altura_real_mm', s.altura_real_mm, { casas: 1 })}
        ${campoNum('Altura vertical (mm)', b + '.stub.altura_vertical_mm', s.altura_vertical_mm, { casas: 1 })}
        ${campoNum('Altura enterrada (mm)', b + '.stub.altura_enterrada_mm', s.altura_enterrada_mm, { casas: 1 })}
        ${campoNum('Espessura (mm)', b + '.stub.espessura_mm', s.espessura_mm, { casas: 1 })}
        ${campoNum('Nível do concreto (mm)', b + '.stub.nivel_concreto_mm', s.nivel_concreto_mm, { casas: 1 })}
        ${campoNum('sec β real', b + '.stub.secante_beta_real', s.secante_beta_real, { casas: 6 })}
        ${campoNum('sec α transversal', b + '.stub.secante_alfa_transversal', s.secante_alfa_transversal, { casas: 6 })}
        ${campoNum('sec α longitudinal', b + '.stub.secante_alfa_longitudinal', s.secante_alfa_longitudinal, { casas: 6 })}
        ${campoNum('E real (mm, opcional)', b + '.stub.e_real_mm', s.e_real_mm, { casas: 1 })}
        ${campoNum('E transversal (mm, opcional)', b + '.stub.e_trans_mm', s.e_trans_mm, { casas: 1 })}
        ${campoNum('E longitudinal (mm, opcional)', b + '.stub.e_long_mm', s.e_long_mm, { casas: 1 })}
        ${campoNum('e2 · excen. horizontal (mm)', b + '.stub.e_horiz_mm', s.e_horiz_mm, { casas: 1 })}
        ${campoNum('Acréscimo de nivelamento N1 — com base (m)', b + '.nivelamento_n1_m', T.nivelamento_n1_m || 0, { casas: 2 })}
      </div></section>
      ${quadroStub(s)}
      <section class="cartao"><h2>Geometria da torre (desenho)</h2><div class="grade">
        ${campoNum('Largura da aba (mm)', b + '.geom.largura_aba_mm', T.geom.largura_aba_mm, { casas: 0 })}
        ${campoNum('Base transversal (m)', b + '.geom.base_transversal_m', T.geom.base_transversal_m)}
        ${campoNum('Base longitudinal (m)', b + '.geom.base_longitudinal_m', T.geom.base_longitudinal_m)}
        ${campoNum('Deflexão (°)', b + '.geom.deflexao_graus', T.geom.deflexao_graus, { casas: 1 })}
      </div></section>`;
    }

    // E, inclinação e e1 calculados (mesma conta do motor); o E digitado prevalece e aparece ao lado do calculado
    function quadroStub(s) {
      const c = F2().stub.calcular(s);
      if (c.erro) return `<section class="cartao" id="quadro-stub"><h2>Calculado pelo programa</h2><div class="aviso-erro">${esc(c.erro)}</div></section>`;
      const linhaE = (rot, d, dig) => {
        const v = typeof s[dig] === 'number' ? `digitado ${fmt(s[dig], 2)} · calculado ${fmt(c[`E_${d}_calc_mm`], 2)}` : fmt(c[`E_${d}_mm`], 2);
        return `<tr><td>${rot}</td><td class="num">${v}</td><td>mm</td></tr>`;
      };
      return `<section class="cartao" id="quadro-stub"><h2>Calculado pelo programa <small>E = H·√(sec² − 1)</small></h2><table><tbody>
        ${linhaE('E real', 'real', 'e_real_mm')}${linhaE('E transversal', 'trans', 'e_trans_mm')}${linhaE('E longitudinal', 'long', 'e_long_mm')}
        <tr><td>Inclinação</td><td class="num">${fmt(c.inclinacao_pct, 3)}</td><td>%</td></tr>
        <tr><td>e1 · excentricidade vertical</td><td class="num">${fmt(c.e1_mm, 3)}</td><td>mm</td></tr></tbody></table></section>`;
    }

    function linhaHip(h, lado, j, sis, i) {
      const b = `torres.${i}.cargas.${sis}.${lado}.${j}`;
      const semTipo = !h.tipo_carga;
      return `<tr${semTipo ? ' class="pendente"' : ''}><td>${campoTxt('', b + '.hipotese', h.hipotese)}</td>
        <td>${seletor(b + '.tipo_carga', h.tipo_carga || '', [['', '⚠ escolher'], ['vento', 'Vento (1,3)'], ['construcao', 'Construção (1,0)']])}</td>
        <td>${campoNum('', b + '.vertical_kgf', h.vertical_kgf, { casas: 0 })}</td><td>${campoNum('', b + '.transversal_kgf', h.transversal_kgf, { casas: 0 })}</td>
        <td>${campoNum('', b + '.longitudinal_kgf', h.longitudinal_kgf, { casas: 0 })}</td>
        <td><button data-acao="removerHip" data-lado="${lado}" data-j="${j}" class="discreto">remover</button></td></tr>`;
    }

    function telaCargas() {
      const T = torre(), i = app.estado.torres.indexOf(T), sis = T.sistema || 'ort', C = T.cargas[sis];
      const imp = `<div class="acoes"><button data-acao="baixarModelo">Baixar modelo (.xlsx)</button>
        <label class="botao principal">Importar .xlsx / .csv<input type="file" accept=".xlsx,.xls,.csv" data-acao-arquivo="importar" hidden></label>
        <label class="campo inline"><span>Sistema</span>${seletor(`torres.${i}.sistema`, sis, [['ort', 'Ortogonais'], ['ret', 'Retangulares']])}</label></div>`;
      let conf = '';
      if (app.conferencia) {
        const c = app.conferencia;
        const linhas = Object.entries(c.torres).flatMap(([tn, x]) => ['compressao', 'tracao'].flatMap(lado => x[lado].map(h =>
          `<tr><td>${esc(tn)}</td><td>${esc(h.hipotese)}</td><td>${lado === 'compressao' ? 'Compressão' : 'Tração'}</td>
           <td class="num">${fmt(h.vertical_kgf, 0)}</td><td class="num">${fmt(h.transversal_kgf, 0)}</td><td class="num">${fmt(h.longitudinal_kgf, 0)}</td></tr>`)));
        const tipoArq = `<label class="campo inline"><span>Este arquivo é de</span><select data-acao-change="tipoArquivo">${
          [['', 'escolher…'], ['vento', 'Vento (1,3)'], ['construcao', 'Sem vento / construção (1,0)']]
            .map(([v, t]) => `<option value="${v}"${(app.tipoArquivo || '') === v ? ' selected' : ''}>${t}</option>`).join('')}</select></label>`;
        const escolherUnidade = c.unidadeLida ? '' : `<div class="aviso-erro"><b>O arquivo não informa a unidade das cargas.</b>
          <label class="campo inline"><span>Unidade</span><select data-acao-change="unidadeConf"><option value="">escolher…</option>
          <option value="kgf">kgf</option><option value="tf">tf</option><option value="kN">kN</option></select></label></div>`;
        conf = escolherUnidade + `<section class="cartao destaque"><h2>Conferência da importação <small>unidade ${c.unidadeLida ? esc(c.unidade) : '?'} → kgf ·${c.sistema === 'ret' ? 'Retangulares' : 'Ortogonais'} · fornecedor ${esc(c.fornecedor || '—')}</small></h2>
          ${c.problemas.length ? `<div class="aviso-erro"><b>Linhas com problema (não entram):</b><ul>${c.problemas.map(p => `<li>Linha ${p.linha}: ${esc(p.msg)}</li>`).join('')}</ul></div>` : ''}
          <div class="acoes">${tipoArq}</div>
          <table><thead><tr><th>Torre</th><th>Hipótese</th><th>Tipo</th><th class="num">V (kgf)</th><th class="num">T (kgf)</th><th class="num">L (kgf)</th></tr></thead><tbody>${linhas.join('')}</tbody></table>
          <div class="acoes"><button class="principal" data-acao="confirmarImportacao">Confirmar</button> <button data-acao="cancelarImportacao">Cancelar</button></div></section>`;
      }
      const tabela = lado => `<h3>${lado === 'compressao' ? 'Compressão' : 'Tração'}</h3><table class="edit"><thead><tr><th>Hipótese</th><th>Tipo de carga</th><th class="num">V (kgf)</th><th class="num">T (kgf)</th><th class="num">L (kgf)</th><th></th></tr></thead>
        <tbody>${C[lado].map((h, j) => linhaHip(h, lado, j, sis, i)).join('')}</tbody></table><button data-acao="novaHip" data-lado="${lado}">+ Hipótese</button>`;
      return `<div class="cab"><h1>Cargas</h1><p>Hipóteses da torre ${esc(T.nome)}. O tipo de carga define o fator da tensão de borda na compressão da sapata (vento 1,3; construção 1,0).</p></div>
        <section class="cartao">${imp}</section>${conf}<section class="cartao">${tabela('compressao')}${tabela('tracao')}</section>`;
    }

    function criterios() {
      const P = app.estado.padrao, alt = app.estado.alteracoes || {}, trav = !app.estado.avancado;
      const c = (rot, grupo, k, casas) => campoNum(rot, `padrao.${grupo}.${k}`, P[grupo][k],
        { casas, travado: trav, alterado: !!alt[`${grupo}.${k}`], dica: alt[`${grupo}.${k}`] ? 'padrão: ' + fmt(alt[`${grupo}.${k}`].padrao, casas) : '' });
      return `<section class="cartao"><h2>Critérios (Padrão ARAXA)
        <label class="chave"><input type="checkbox" data-acao-change="avancado"${app.estado.avancado ? ' checked' : ''}> Modo avançado</label></h2>
        <div class="grade">${c('fck (MPa)', 'materiais', 'fck_mpa', 0)}${c('fyk (MPa)', 'materiais', 'fyk_mpa', 0)}${c('γc tubulão', 'materiais', 'gamma_concreto_tubulao', 2)}
        ${c('γc demais', 'materiais', 'gamma_concreto_demais', 2)}${c('γs', 'materiais', 'gamma_aco', 2)}${c('Cobrimento (cm)', 'materiais', 'cobrimento_cm', 1)}
        ${c('γf geotécnico', 'materiais', 'coef_geotecnico', 2)}${c('γf estrutural', 'materiais', 'coef_estrutural', 2)}
        ${c('L máximo do tubulão (m)', 'grade', 'L_max', 2)}${c('A máximo da sapata (m)', 'grade', 'A_max', 2)}${c('Profundidade máxima da sapata (m)', 'grade', 'prof_max', 2)}</div>
        ${Object.keys(alt).length ? `<p class="nota">Valores fora do Padrão ARAXA ficam marcados e saem na memória de cálculo.</p>` : ''}</section>`;
    }

    function telaSolos() {
      const tip = tipif(), F = fundTip(), it = app.estado.tipificacoes.indexOf(tip), tId = torre().id;
      const linhas = tip.solos.map((s, j) => {
        const item = itemDe(F, s.nome), p = item.sap;
        const b = `fund.${tId}.${tip.id}.${s.nome}`, sb = `tipificacoes.${it}.solos.${j}`;
        const sap = campoNum('σadm (kgf/cm²)', b + '.sap.sigma_adm', p.sigma_adm) +
          `<label class="campo"><span>Solo-cimento</span>${seletor(b + '.sap.solo_cimento', p.solo_cimento || 'Não', [['Não', 'Não'], ['Sim', 'Sim']])}</label>` +
          campoNum('γ solo-cimento', b + '.sap.gamma_sc', p.gamma_sc, { casas: 0 }) + campoNum('Ø base (mm)', b + '.sap.barra_base_mm', p.barra_base_mm, { casas: 1 }) +
          campoNum('Ø fuste (mm)', b + '.sap.barra_fuste_mm', p.barra_fuste_mm, { casas: 1 }) + campoNum('Barras extras na base', b + '.sap.barras_extra_base', p.barras_extra_base, { casas: 0 });
        return `<div class="solo"><h3>Solo ${esc(s.nome)}</h3><div class="grade">
          ${campoTxt('Nome', sb + '.nome', s.nome)}${campoNum('γ (kgf/m³)', sb + '.gamma_kgf_m3', s.gamma_kgf_m3, { casas: 0 })}${campoNum('φ (°)', sb + '.phi_graus', s.phi_graus, { casas: 1 })}
          ${campoNum('c (kgf/m²)', sb + '.coesao_kgf_m2', s.coesao_kgf_m2, { casas: 0 })}${campoNum('Aderência (kgf/cm²)', sb + '.aderencia_kgf_cm2', s.aderencia_kgf_cm2)}
          <label class="campo"><span>Submerso</span>${seletor(sb + '.submerso', s.submerso ? 'sim' : 'nao', [['nao', 'Não'], ['sim', 'Sim']], 'data-bool="1"')}</label>
          ${campoNum('G mín (m)', b + '.afl.min', item.afl.min)}${campoNum('G máx (m)', b + '.afl.max', item.afl.max)}</div>
          <h4>Parâmetros da sapata</h4><div class="grade">${sap}</div></div>`;
      }).join('');
      return `<div class="cab"><h1>Solos</h1><p>Parâmetros de cada solo. Os três tipos de fundação são calculados na aba Dimensionamento.</p></div>
        <section class="cartao"><div class="acoes"><label class="campo inline"><span>Tipificação</span>${seletor('_tip', tip.id, app.estado.tipificacoes.map(t => [t.id, t.nome]), 'data-acao-change="trocarTip"')}</label>
        <button data-acao="novoSolo">+ Solo</button></div>${linhas || '<p class="nota">Nenhum solo nesta tipificação.</p>'}</section>${criterios()}`;
    }

    function tabelaSolo(nome, tipo, r) {
      const linhas = linhasResultado(r, tipo);
      if (!linhas.length) return `<div class="aviso-erro"><b>Solo ${esc(nome)} não atende.</b> ${esc(textoMotivo(r.motivo, tipo))}</div>`;
      const verifs = r.adotada.verificacao.verificacoes || {};
      const gov = Object.entries(verifs).filter(([, v]) => v.hipotese).map(([k, v]) => `${VERIF[k]} <b>${esc(v.hipotese)}</b>`).join(' · ');
      const opcoes = [r.adotada].concat(r.alternativas || []);
      return `<table class="resultado"><thead><tr><th></th><th>Geometria</th><th class="num">Concreto (m³)</th><th class="num">Aço (kg)</th><th class="num">FS mín.</th><th>Governa</th><th>Situação</th><th></th></tr></thead><tbody>
        ${linhas.map((l, j) => `<tr${j === 0 ? ' class="adotada"' : ''}><td>${l.rotulo}</td><td>${esc(l.geometria)}</td><td class="num">${l.concreto}</td><td class="num">${l.aco}</td><td class="num">${l.fsMin}</td><td>${l.governa}</td><td>${l.situacao}</td>
          <td>${j > 0 && !opcoes[j].calculando && opcoes[j].verificacao.linha && opcoes[j].verificacao.atende ?`<button data-acao="adotar" data-solo="${esc(nome)}" data-tipo="${tipo}" data-j="${j}">Adotar</button>` : ''}</td></tr>`).join('')}
        </tbody></table>${gov ? `<p class="gov">Hipóteses que governam: ${gov}</p>` : ''}`;
    }

    const comResumo = (v, tipo) => (v ? Object.assign({}, v, { linha_resumo: v.linha_resumo || F2().tipos.linhaResumoDe(v.linha, tipo) }) : v);

    // o que a comparação mostra para um tipo num solo: resultado desta sessão, ou o que ficou gravado no projeto
    function celulaTipo(solo, tipo, item) {
      const it = item.tipos[tipo];
      const ver = (app.verificados[tipo] || {})[solo];
      if (ver && ver.erro) return { erro: ver.erro };
      if (it.modo === 'verificar') {
        if (ver) return { verificacao: comResumo(ver, tipo), geometria: it.geometria };
        return { geometria: it.geometria };
      }
      const rs = (app.resultados[tipo] || {})[solo];
      if (rs && !rs.adotada) return { motivo: textoMotivo(rs.motivo, tipo) };
      if (rs) return { verificacao: comResumo(rs.adotada.verificacao, tipo), geometria: rs.adotada.geometria };
      const prog = app.progresso[tipo + '|' + solo];
      if (prog !== undefined) return { calculando: true, progresso: prog };
      if (it.adotada) return { verificacao: it.adotada.verificacao, geometria: it.adotada.geometria };
      return {};
    }

    // a chave leva torre e tipificação: o detalhe de uma torre nunca aparece em outra
    const chaveDet = (tipo, solo) => [torre().id, tipif().id, tipo, solo].join('|');
    const temGeometria = (it, tipo) => F2().tipos.temGeometria(it, tipo);

    function painel(solo, item) {
      const det = app.detalhe;
      if (!det || det.solo !== solo) return '';
      const it = item.tipos[det.tipo];
      const rs = (app.resultados[det.tipo] || {})[solo];
      return F2().dimensionamento.painelDetalhe({
        solo, tipo: det.tipo, itemTipo: it, caminho: `fund.${torre().id}.${tipif().id}.${solo}`,
        alternativasHtml: rs ? tabelaSolo(solo, det.tipo, rs) : '',
        detalhe: temGeometria(it, det.tipo) ? (app.detalheRun[chaveDet(det.tipo, solo)] || null) : null,
      });
    }

    // carrega (uma vez por geometria) a verificação completa do solo para desenhos e tabelas do detalhe
    async function carregarDetalhe() {
      const det = app.detalhe;
      if (!det) return;
      const it = itemDe(fundTip(), det.solo).tipos[det.tipo], k = chaveDet(det.tipo, det.solo);
      if (!temGeometria(it, det.tipo) || app.detalheRun[k]) return;
      const tId = torre().id, tpId = tipif().id;
      const marca = { carregando: true };
      app.detalheRun[k] = marca;
      let fim;
      try {
        await garantirMotor();
        const r = await F2().saidas.runSolo(app.estado, tId, tpId, det.tipo, det.solo, app.motor);
        const erro = (r.res.erros || {})[det.solo];
        fim = erro || !r.res.resultados[det.solo] ? { erro: erro || 'Sem resultado para este solo.' }
          : { run: r, figuras: F2().figuras.doRun(r)[det.solo] || {} };
      } catch (e) {
        fim = { erro: String(e.message || e) };
      }
      // uma edição ou um novo cálculo no meio do caminho já trocou a entrada: esta resposta ficou velha
      if (app.detalheRun[k] !== marca) return;
      app.detalheRun[k] = fim;
      if (app.torreId === tId && app.tipId === tpId) renderFundo();
    }

    function telaDimensionamento() {
      const F = fundTip(), tip = tipif();
      const blocos = tip.solos.map(s => {
        const item = itemDe(F, s.nome);
        const porTipo = {};
        for (const t of F2().tipos.LISTA) porTipo[t.id] = celulaTipo(s.nome, t.id, item);
        return `<section class="cartao"><h2>Torre ${esc(torre().nome)} · Solo ${esc(s.nome)}</h2>
          ${F2().dimensionamento.tabelaComparativa(s.nome, porTipo, item.adotado)}</section>${painel(s.nome, item)}`;
      }).join('');
      return `<div class="cab"><h1>Dimensionamento</h1><p>Os três tipos de fundação calculados para cada solo. Compare e adote um por solo.</p></div>
        <section class="cartao"><div class="acoes"><button class="principal" data-acao="calcular"${app.rodando ? ' disabled' : ''}>${app.rodando ? 'Calculando…' : 'Dimensionar e verificar'}</button></div></section>${blocos || '<section class="cartao"><p class="nota">Nenhum solo nesta tipificação.</p></section>'}`;
    }

    // botões por tipo adotado (memória/DXF saem com o tipo que o engenheiro adotou em cada solo)
    function botoesAdotados(acao, prefixo) {
      const lista = F2().saidas.tiposAdotados(app.estado, torre().id, tipif().id);
      const faltam = F2().saidas.adotadosSemGeometria(app.estado, torre().id, tipif().id);
      const aviso = faltam.length ? `<div class="aviso-erro">${faltam.map(({ solo, tipo }) =>
        `Solo ${esc(solo)}: ${esc(TIPOS[tipo])} adotado, mas sem geometria válida — recalcule na aba Dimensionamento ou adote outro tipo.`).join('<br>')}</div>` : '';
      if (!lista.length) return aviso + '<p class="nota">Adote um tipo de fundação na aba Dimensionamento.</p>';
      return aviso + `<div class="acoes">${lista.map(({ tipo, solos }) =>
        `<button data-acao="${acao}" data-tipo="${tipo}">${prefixo}${esc(TIPOS[tipo])} — solo${solos.length > 1 ? 's' : ''} ${esc(solos.join(', '))}</button>`).join(' ')}</div>`;
    }

    function telaDesenho() {
      return `<div class="cab"><h1>Desenho</h1><p>Prancha A1 em DXF por solo, como na versão 1, com o tipo adotado de cada solo.</p></div>
        <section class="cartao">${botoesAdotados('dxf', 'DXF — ')}
        <p class="nota">O DXF usa a geometria adotada (ou digitada) de cada solo. Na primeira vez o programa baixa a biblioteca de desenho.</p></section>`;
    }

    function telaMemoria() {
      const d = app.estado.doc;
      return `<div class="cab"><h1>Memória de cálculo</h1><p>Documento no padrão ARAXA, com a seção “Critérios da 2.0”. Sai com o tipo adotado de cada solo.</p></div>
        <section class="cartao"><h2>Documento</h2><div class="grade">${['numDoc', 'rev', 'titulo', 'subtitulo', 'status', 'data', 'execucao', 'verificacao', 'aprovacao']
          .map(k => campoTxt(k, 'doc.' + k, d[k])).join('')}</div></section>
        <section class="cartao">${botoesAdotados('previa', 'Pré-visualizar — ')}
        <div class="acoes"><button data-acao="imprimir"${app.preview ? '' : ' disabled'}>Imprimir / PDF</button> <button data-acao="word"${app.preview ? '' : ' disabled'}>Word</button> <button data-acao="excel"${app.preview ? '' : ' disabled'}>Excel (.xlsx)</button></div>
        ${app.preview ? '<iframe class="previa" title="Memória de cálculo"></iframe>' : ''}</section>`;
    }

    // ---------------- render
    function renderMenu() {
      const ok = etapasConcluidas(app.estado, torre().id);
      $('nav.menu').innerHTML = `<div class="etapas">${ETAPAS.map(([k, t]) =>
        `<button data-etapa="${k}" class="${app.etapa === k ? 'ativo' : ''}">${t}${ok[k] ? ' <span class="ok">✓</span>' : ''}</button>`).join('')}</div>
        <div class="rodape"><button data-acao="salvar">↓ Salvar projeto</button><label class="botao">↑ Abrir projeto<input type="file" accept=".json" data-acao-arquivo="abrir" hidden></label>
        <div class="status">${esc(app.statusMotor)}</div></div>`;
    }

    function render() {
      renderMenu();
      const telas = { linhas: telaLinhas, torre: telaTorre, cargas: telaCargas, solos: telaSolos, dimensionamento: telaDimensionamento, desenho: telaDesenho, memoria: telaMemoria };
      const avisos = (app.erro ? `<div class="aviso-erro">${esc(app.erro)}</div>` : '') + (app.aviso ? `<div class="aviso">${esc(app.aviso)}</div>` : '');
      $('main').innerHTML = avisos + telas[app.etapa]();
      const fr = $('iframe.previa');
      if (fr && app.preview) fr.srcdoc = app.preview.html;
      if (app.etapa === 'dimensionamento' && app.detalhe) carregarDetalhe();
    }

    // atualizações em segundo plano (status do motor, progresso, alternativas): só redesenham a tela de Dimensionamento,
    // para não recarregar a pré-visualização da memória nem tirar o cursor de um campo
    function renderFundo() {
      if (app.etapa === 'dimensionamento') render(); else renderMenu();
    }

    // ---------------- ações
    async function garantirMotor() {
      if (!app.motor) throw new Error('O motor de cálculo não está disponível neste navegador.');
      await (app.motor.pronto ? app.motor.pronto() : app.motorPronto);
    }

    // o que fica gravado no projeto de uma opção da busca: verificações e quantitativos, sem as tabelas
    const adotadaDe = (op, tipo) => {
      const v = op.verificacao || {};
      return { geometria: op.geometria, verificacao: { atende: !!v.atende, governa: v.governa || null, verificacoes: v.verificacoes || {},
        volume_concreto_m3: v.volume_concreto_m3, profundidade_m: v.profundidade_m, quantitativos: v.quantitativos || null,
        linha_resumo: v.linha_resumo || F2().tipos.linhaResumoDe(v.linha, tipo) } };
    };

    // verifica a geometria digitada de um solo (comparação do tipo): saída de completar_alternativa ou {erro}
    async function verificarSolo(tId, tpId, tipo, solo) {
      const ver = F2().entrada.montar(app.estado, tId, tpId, { modo: 'verificar', tipo, solos: [solo] });
      if (ver.erros.length) return { erro: ver.erros.join(' ') };
      // a geometria já completada por montar() (G mín/G máx e padrões); na sapata, as chaves do solo
      const F = app.estado.fund[tId][tpId];
      const geo = tipo === 'sap' ? F[solo].tipos.sap.geometria : ver.entrada.geometrias[solo];
      try {
        const r = await app.motor.chamar('completar_alternativa', [ver.entrada, solo, geo]);
        return r.motivo ? { erro: FRASES[r.motivo.codigo] || r.motivo.mensagem || r.motivo.codigo } : r;
      } catch (e) { return { erro: String(e.message || e) }; }
    }

    async function calcular() {
      // a torre e a tipificação ficam fixas durante o cálculo, mesmo que o usuário troque de tela ou de torre
      const tId = torre().id, tpId = tipif().id, F = fundTip(), nomesTip = tipif().solos.map(s => s.nome);
      for (const n of nomesTip) itemDe(F, n);
      const naTela = () => app.torreId === tId && app.tipId === tpId;
      const daTela = (grupo, tipo) => app[grupo][tipo] || (app[grupo][tipo] = {});
      app.erro = null; app.aviso = null; app.rodando = true; app.progresso = {}; app.detalheRun = {}; render();
      const completar = [];
      try {
        await garantirMotor();
        for (const { id: tipo } of F2().tipos.LISTA) {
          const dim = F2().entrada.montar(app.estado, tId, tpId, { modo: 'dimensionar', tipo });
          const graves = dim.erros.filter(e => !/^Nenhum solo/.test(e));
          if (graves.length) throw new Error(graves.join(' '));
          if (!dim.erros.length) {
            for (const solo of dim.entrada.solos_dimensionar) {      // nada do cálculo anterior sobra
              F[solo].tipos[tipo].adotada = null; F[solo].tipos[tipo].escolhaManual = false;
              if (naTela()) { delete daTela('resultados', tipo)[solo]; delete daTela('verificados', tipo)[solo]; app.progresso[tipo + '|' + solo] = 0; }
            }
            renderFundo();
            const r = await app.motor.chamar('dimensionar', [dim.entrada],
              { onProgresso: p => { if (naTela()) { app.progresso[tipo + '|' + p.solo] = p.fracao; renderFundo(); } } });
            const meus = [];
            for (const [solo, rs] of Object.entries(r.solos)) {
              F[solo].tipos[tipo].adotada = rs.adotada ? adotadaDe(rs.adotada, tipo) : null;
              (rs.alternativas || []).forEach(a => { a.calculando = true; });
              meus.push([solo, rs]);
              if (naTela()) daTela('resultados', tipo)[solo] = rs;
            }
            for (const [solo, e] of Object.entries(r.erros || {})) if (naTela()) daTela('verificados', tipo)[solo] = { erro: e };
            for (const solo of dim.entrada.solos_dimensionar) delete app.progresso[tipo + '|' + solo];
            renderFundo();
            completar.push([dim.entrada, meus]);
          }
          const soVerificar = Object.entries(F).filter(([s, it]) => nomesTip.includes(s) && it.tipos[tipo].modo === 'verificar' && it.tipos[tipo].geometria).map(([s]) => s);
          for (const solo of soVerificar) {
            const r = await verificarSolo(tId, tpId, tipo, solo);
            if (naTela()) daTela('verificados', tipo)[solo] = r;
            renderFundo();
          }
        }
        clearTimeout(salvarTimer);
        salvarTimer = setTimeout(() => F2().estado.salvarLocal(app.estado), 400);
      } catch (e) {
        app.erro = String(e.message || e);
      } finally {
        app.rodando = false; app.progresso = {}; renderFundo();
      }
      // depois de todas as buscas, uma chamada por vez: nenhuma fica na fila atrás de uma busca longa
      (async () => { for (const [entrada, pares] of completar) await completarAlternativas(entrada, pares); })();
    }

    // completa (armaduras e quantitativos) só as alternativas desta chamada, com a entrada do mesmo tipo
    async function completarAlternativas(entrada, pares) {
      for (const [solo, rs] of pares) {
        for (const alt of rs.alternativas || []) {
          if (!alt.calculando) continue;
          try {
            const c = await app.motor.chamar('completar_alternativa', [entrada, solo, alt.geometria]);
            alt.verificacao = c.motivo ? Object.assign({}, alt.verificacao, { atende: false }) : c;
          } catch (e) { /* mantém a parte geotécnica */ }
          alt.calculando = false;
          renderFundo();
        }
      }
    }

    async function gerarRun(tipo) {
      await garantirMotor();
      return F2().saidas.run(app.estado, torre().id, tipif().id, tipo, app.motor);
    }

    const acoes = {
      novaLinha() { app.estado.linhas.push({ id: novoId('l'), nome: 'LT ' + (app.estado.linhas.length + 1) }); mudou(); },
      novaTorreNaLinha(b) {
        const id = novoId('t');
        const t = F2().estado.torreVazia(id, 'Torre ' + (app.estado.torres.length + 1));
        t.linhaId = b.dataset.linha;
        t.tips = [app.estado.tipificacoes[0].id];
        app.estado.torres.push(t);
        app.torreId = id; limparSessao();
        mudou();
      },
      abrirTorre(b) { app.torreId = b.dataset.torre; limparSessao(); app.etapa = 'torre'; render(); },
      novaTorre() { const id = novoId('t'); app.estado.torres.push(F2().estado.torreVazia(id, 'Torre ' + (app.estado.torres.length + 1))); app.torreId = id; mudou(); },
      duplicarTorre() { const c = JSON.parse(JSON.stringify(torre())); c.id = 't' + Date.now(); c.nome += ' (cópia)'; app.estado.torres.push(c); app.estado.fund[c.id] = JSON.parse(JSON.stringify(app.estado.fund[torre().id] || {})); app.torreId = c.id; mudou(); },
      excluirTorre() { if (app.estado.torres.length < 2 || !win.confirm('Excluir a torre ' + torre().nome + '?')) return; app.estado.torres = app.estado.torres.filter(t => t !== torre()); app.torreId = app.estado.torres[0].id; mudou(); },
      novaHip(b) { const T = torre(); T.cargas[T.sistema || 'ort'][b.dataset.lado].push({ hipotese: '', tipo_carga: null, vertical_kgf: 0, transversal_kgf: 0, longitudinal_kgf: 0 }); mudou(); },
      removerHip(b) { const T = torre(); T.cargas[T.sistema || 'ort'][b.dataset.lado].splice(+b.dataset.j, 1); mudou(); },
      novoSolo() { tipif().solos.push({ nome: 'S' + (tipif().solos.length + 1), gamma_kgf_m3: 1700, phi_graus: 30, coesao_kgf_m2: 0, aderencia_kgf_cm2: 0.3, submerso: false }); mudou(); },
      baixarModelo() { baixar('modelo-cargas-araxa.xlsx', F2().importacao.modeloXlsx(), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'); },
      confirmarImportacao() {
        if (!app.conferencia.unidadeLida) { app.erro = 'Informe a unidade das cargas (kgf, tf ou kN) antes de confirmar.'; return render(); }
        try { app.estado = F2().importacao.aplicar(app.estado, app.conferencia, app.tipoArquivo); }
        catch (e) { app.erro = String(e.message || e); return render(); }
        app.conferencia = null; app.tipoArquivo = ''; app.erro = null; mudou();
      },
      cancelarImportacao() { app.conferencia = null; app.tipoArquivo = ''; render(); },
      calcular,
      detalhe(b) { app.detalhe = { solo: b.dataset.solo, tipo: b.dataset.tipo }; render(); },
      fecharDetalhe() { app.detalhe = null; render(); },
      async verificarDigitado(b) {
        const tipo = b.dataset.tipo, solo = b.dataset.solo, tId = torre().id, tpId = tipif().id;
        const it = itemDe(fundTip(), solo).tipos[tipo];
        if (!F2().dimensionamento.digitadaCompleta(it, tipo)) { app.erro = 'Preencha todos os campos da geometria digitada.'; return render(); }
        app.erro = null;
        delete app.detalheRun[chaveDet(tipo, solo)];
        try { await garantirMotor(); } catch (e) { app.erro = String(e.message || e); return render(); }
        const r = await verificarSolo(tId, tpId, tipo, solo);
        if (app.torreId === tId && app.tipId === tpId) { (app.verificados[tipo] || (app.verificados[tipo] = {}))[solo] = r; render(); }
      },
      // o engenheiro adota o tipo de fundação do solo (o programa não escolhe)
      adotarTipo(b) { itemDe(fundTip(), b.dataset.solo).adotado = b.dataset.tipo; mudou(); },
      // adota uma alternativa da busca dentro de um tipo (não muda o tipo adotado do solo)
      adotar(b) {
        const tipo = b.dataset.tipo, rs = app.resultados[tipo][b.dataset.solo], j = +b.dataset.j, op = [rs.adotada].concat(rs.alternativas)[j];
        rs.alternativas = [rs.adotada].concat(rs.alternativas).filter((_, k) => k !== j);
        rs.adotada = op;
        const it = itemDe(fundTip(), b.dataset.solo).tipos[tipo];
        it.adotada = adotadaDe(op, tipo);
        it.escolhaManual = true;
        delete app.detalheRun[chaveDet(tipo, b.dataset.solo)];
        mudou();
      },
      async dxf(b) {
        try { const r = await gerarRun(b.dataset.tipo); const txt = await F2().saidas.dxf(r, app.estado.doc, torre().geom, app.motor);
              baixar(`Desenho_${b.dataset.tipo}_${torre().nome}.dxf`, txt, 'application/dxf;charset=utf-8'); }
        catch (e) { app.erro = 'DXF: ' + (e.message || e); render(); }
      },
      async previa(b) {
        try { const r = await gerarRun(b.dataset.tipo); app.preview = { run: r, html: F2().saidas.memoriaHtml(r, app.estado.doc) }; app.erro = null;
              app.aviso = (r.avisos || []).join(' ') || null; }
        catch (e) { app.erro = 'Memória: ' + (e.message || e); }
        render();
      },
      imprimir() { const fr = $('iframe.previa'); if (fr) fr.contentWindow.print(); },
      async word() {
        try { baixar(`Memoria_${app.preview.run.ft}_${torre().nome}.docx`, await F2().saidas.memoriaDocx(app.preview.run, app.estado.doc)); }
        catch (e) { app.erro = 'Word: ' + (e.message || e); render(); }
      },
      excel() { baixar(`Resumo_${app.preview.run.ft}_${torre().nome}.xlsx`, F2().saidas.xlsx(app.preview.run), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'); },
      salvar() { baixar(`projeto-fundacoes_${torre().nome}_${new Date().toISOString().slice(0, 10)}.json`, F2().estado.serializar(app.estado), 'application/json'); },
    };

    function limparSessao() { app.resultados = {}; app.verificados = {}; app.detalhe = null; app.detalheRun = {}; }

    function aoMudar(ev) {
      const el = ev.target;
      if (el.dataset.acaoChange === 'tipoArquivo') { app.tipoArquivo = el.value; app.erro = null; return render(); }
      if (el.dataset.acaoChange === 'trocarTorre') { app.torreId = el.value; limparSessao(); return render(); }
      if (el.dataset.acaoChange === 'trocarTip') { app.tipId = el.value; limparSessao(); return render(); }
      if (el.dataset.acaoChange === 'avancado') { app.estado.avancado = el.checked; return mudou(); }
      if (el.dataset.acaoChange === 'unidadeConf') {
        if (!el.value) return;
        app.conferencia = F2().importacao.interpretar(app.importacaoLinhas, { fornecedor: torre().fornecedor, unidade: el.value });
        app.erro = null;
        return render();
      }
      if (el.dataset.acaoArquivo) return lerArquivo(el);
      const caminho = el.dataset.path;
      if (!caminho || caminho.startsWith('_')) return;
      let valor;
      if (el.dataset.bool) valor = el.value === 'sim';
      else if (el.dataset.texto) valor = el.value === '' && /tipo_carga$/.test(caminho) ? null : el.value;
      else {
        valor = el.value.trim() === '' ? null : num(el.value);
        if (Number.isNaN(valor)) { el.classList.add('invalido'); app.erro = `Número inválido: "${el.value}"`; return render(); }
      }
      app.erro = null;
      if (caminho.startsWith('padrao.')) {
        const rel = caminho.slice(7), orig = getPath(padraoOriginal(), rel);
        app.estado.alteracoes = app.estado.alteracoes || {};
        if (valor === orig) delete app.estado.alteracoes[rel]; else app.estado.alteracoes[rel] = { padrao: orig, valor };
      }
      if (/\.modo$/.test(caminho) && valor === 'verificar') {
        const it = getPath(app.estado, caminho.replace(/\.modo$/, ''));
        if (!it.geometria) it.geometria = it.adotada ? JSON.parse(JSON.stringify(it.adotada.geometria)) : {};
      }
      const doTipo = caminho.match(/^fund\.[^.]+\.[^.]+\.([^.]+)\.tipos\.([^.]+)\./);
      if (doTipo) {
        delete app.detalheRun[chaveDet(doTipo[2], doTipo[1])];
        if (app.verificados[doTipo[2]]) delete app.verificados[doTipo[2]][doTipo[1]];
      }
      // solo, cargas, stub ou critérios mudaram: o cálculo executado do detalhe precisa ser refeito
      if (!doTipo && /^(fund\.|tipificacoes\.|torres\.|padrao\.)/.test(caminho)) app.detalheRun = {};
      setPath(app.estado, caminho, valor);
      const estrutural = /\.(modo|tipo|sistema|linhaId|tipo_carga|nome|submerso)$/.test(caminho) || caminho.startsWith('padrao.');
      if (estrutural) return mudou();
      // valor simples: só reformata o próprio campo e atualiza o menu (o cursor continua onde o usuário clicou)
      if (!el.dataset.texto && !el.dataset.bool && valor !== null) el.value = fmt(valor, +el.dataset.casas);
      el.classList.remove('invalido');
      // stub: só o quadro do E calculado é refeito (o cursor fica onde está)
      const q = /\.stub\./.test(caminho) && $('#quadro-stub');
      if (q) q.outerHTML = quadroStub(torre().stub);
      clearTimeout(salvarTimer);
      salvarTimer = setTimeout(() => F2().estado.salvarLocal(app.estado), 400);
      renderMenu();
    }

    async function lerArquivo(input) {
      const f = input.files && input.files[0];
      if (!f) return;
      try {
        if (input.dataset.acaoArquivo === 'abrir') {
          const { estado, avisos } = F2().estado.abrir(await f.text());
          app.estado = estado; app.torreId = estado.torres[0].id; app.tipId = estado.tipificacoes[0].id;
          limparSessao(); app.aviso = avisos.join(' ') || null; app.erro = null;
          return mudou();
        }
        // CSV vai como bytes: lerArquivo decide entre UTF-8 e Windows-1252 (CSV do Excel em português)
        app.importacaoLinhas = F2().importacao.lerArquivo(f.name, await f.arrayBuffer());
        app.conferencia = F2().importacao.interpretar(app.importacaoLinhas, { fornecedor: torre().fornecedor });
        app.tipoArquivo = ''; app.etapa = 'cargas'; app.erro = null; render();
      } catch (e) {
        app.erro = String(e.message || e); render();
      }
    }

    app.iniciar = function () {
      app.estado = F2().estado.carregarLocal() || F2().estado.padrao();
      app.torreId = app.estado.torres[0].id;
      app.tipId = app.estado.tipificacoes[0].id;
      doc.addEventListener('click', ev => {
        const et = ev.target.closest('[data-etapa]');
        if (et) { app.etapa = et.dataset.etapa; return render(); }
        const b = ev.target.closest('[data-acao]');
        if (b && acoes[b.dataset.acao]) acoes[b.dataset.acao](b);
      });
      doc.addEventListener('change', aoMudar);
      doc.addEventListener('keydown', ev => {
        if (!(ev.ctrlKey || ev.metaKey)) return;
        if (ev.key.toLowerCase() === 's') { ev.preventDefault(); acoes.salvar(); }
        if (ev.key.toLowerCase() === 'o') { ev.preventDefault(); const i = doc.querySelector('[data-acao-arquivo="abrir"]'); if (i) i.click(); }
      });
      if (typeof win.Worker === 'function' && F2().motor) {
        app.motor = F2().motor.criar({ onStatus: m => { app.statusMotor = m; renderFundo(); } });
        app.motorPronto = app.motor.iniciar();
        app.motorPronto.then(() => { app.statusMotor = 'Motor pronto'; renderFundo(); },
                                                  e => { app.statusMotor = 'Motor com erro: ' + (e.message || e); render(); });
      } else {
        app.statusMotor = 'Motor indisponível neste navegador';
      }
      render();
    };

    app.render = render;
    return app;
  }

  const api = { textoMotivo, textoGeometria, linhasResultado, etapasConcluidas, criarApp, ETAPAS };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.tela = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
