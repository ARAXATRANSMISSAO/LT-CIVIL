// Tela da 2.0 (layout C1): funções puras (testadas) e a aplicação (DOM, eventos, navegação).
(function (raiz) {
  'use strict';

  const F2 = () => raiz.F2 || {};
  const fmt = (v, d) => F2().formato.fmt(v, d);
  const num = t => F2().formato.num(t);
  const esc = s => String(s === undefined || s === null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

  // abas na ordem do fluxograma (revisão de 07/12/2026)
  const ETAPAS = [['serie', 'Série de estruturas'], ['solos', 'Solos típicos'], ['materiais', 'Materiais'], ['dimensionamento', 'Dimensionamento'],
                  ['tipificacao', 'Tipificação'], ['quantitativos', 'Quantitativos e esquemas']];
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
    const L = (estado.linhas || []).find(l => l.id === T.linhaId);
    return {
      serie: !!(T.nome && T.stub && T.stub.altura_vertical_mm > 0) && C.compressao.length > 0 && hs.every(h => h.tipo_carga),
      solos: solos.length > 0 && solos.every(({ s }) => s.nome && numero(s.gamma_kgf_m3) && numero(s.phi_graus)),
      dimensionamento: solos.length > 0 && solos.every(({ it }) => pronto(it)),
      tipificacao: !!(L && (L.torresLinha || []).length && F2().tipificacao && !F2().tipificacao.avisos(estado, L.id).length),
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
      estado: null, torreId: null, tipId: null, etapa: 'serie', conferencia: null, motor: null, statusMotor: 'Motor parado',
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
    function cartaoEmpreendimento() {
      const L = linhaSerie(), il = app.estado.linhas.indexOf(L), d = app.estado.doc;
      return `<section class="cartao"><h2>Empreendimento</h2><div class="grade">
        <label class="campo"><span>Empreendimento</span>${seletor('_linha', L.id, app.estado.linhas.map(l => [l.id, l.nome]), 'data-acao-change="trocarLinha"')}</label>
        ${il >= 0 ? campoTxt('Nome do empreendimento', `linhas.${il}.nome`, L.nome) : ''}
        ${[['numDoc', 'Nº do documento'], ['rev', 'Revisão'], ['titulo', 'Título'], ['subtitulo', 'Subtítulo'], ['status', 'Situação'], ['data', 'Data'],
           ['execucao', 'Execução'], ['verificacao', 'Verificação'], ['aprovacao', 'Aprovação']].map(([k, r]) => campoTxt(r, 'doc.' + k, d[k])).join('')}
        </div><div class="acoes"><button data-acao="novaLinha">+ Empreendimento</button></div></section>`;
    }

    // empreendimento mostrado na Série: o escolhido no seletor, ou o da estrutura atual
    const linhaSerie = () => app.estado.linhas.find(l => l.id === app.linhaId) || app.estado.linhas.find(l => l.id === torre().linhaId) || app.estado.linhas[0];

    // estruturas da série do empreendimento escolhido (clique para abrir)
    function cartaoEstruturas() {
      const marca = (ok, t) => `<span class="${ok ? 'ok-sim' : 'ok-nao'}">${ok ? '✓' : '·'} ${t}</span>`;
      const l = linhaSerie();
      const torres = app.estado.torres.filter(t => t.linhaId === l.id);
      const linhasTab = torres.map(t => {
        const ok = etapasConcluidas(app.estado, t.id);
        const C = t.cargas[t.sistema || 'ort'];
        const nSolos = t.tips.reduce((n, tp) => n + ((app.estado.tipificacoes.find(x => x.id === tp) || { solos: [] }).solos.length), 0);
        return `<tr${t.id === torre().id ? ' class="adotada"' : ''}><td><button class="link" data-acao="abrirTorre" data-torre="${esc(t.id)}">${esc(t.nome)}</button></td>
          <td>${t.tipoEstrutura === 'estaiada' ? 'Estaiada' : 'Autoportante'}</td>
          <td class="num">${C.compressao.length} / ${C.tracao.length}</td><td class="num">${nSolos}</td>
          <td>${marca(ok.serie, 'estrutura e cargas')} ${marca(ok.solos, 'solos')} ${marca(ok.dimensionamento, 'dimensionamento')}</td></tr>`;
      }).join('');
      return `<section class="cartao"><h2>Série de estruturas <small>${esc(l.nome)} · ${torres.length} estrutura(s)</small></h2>
        ${torres.length ? `<table><thead><tr><th>Estrutura</th><th>Tipo</th><th class="num">Hipóteses (C / T)</th><th class="num">Solos</th><th>Situação</th></tr></thead><tbody>${linhasTab}</tbody></table>`
                        : '<p class="nota">Nenhuma estrutura neste empreendimento.</p>'}
        <div class="acoes"><button data-acao="novaTorreNaLinha" data-linha="${esc(l.id)}">+ Estrutura neste empreendimento</button></div></section>`;
    }

    function telaSerie() {
      return `<div class="cab"><h1>Série de estruturas</h1><p>Empreendimento, estruturas, stub e cargas de cada estrutura.</p></div>
        ${cartaoEmpreendimento()}${cartaoEstruturas()}${corpoTorre()}${corpoCargas()}`;
    }

    function corpoTorre() {
      const T = torre(), i = app.estado.torres.indexOf(T), s = T.stub, b = `torres.${i}`;
      const conjuntos = app.estado.tipificacoes.map(tp => `<label class="chave"><input type="checkbox" data-acao-change="ligarConjunto" data-tip="${esc(tp.id)}"${T.tips.includes(tp.id) ? ' checked' : ''}> ${esc(tp.nome)}</label>`).join(' ');
      return `<section class="cartao"><h2>Estrutura</h2><div class="grade">
        <label class="campo"><span>Estrutura</span>${seletor('_torre', T.id, app.estado.torres.map(t => [t.id, t.nome]), 'data-acao-change="trocarTorre"')}</label>
        ${campoTxt('Nome da estrutura', b + '.nome', T.nome)}
        <label class="campo"><span>Tipo de estrutura</span>${seletor(b + '.tipoEstrutura', T.tipoEstrutura || 'autoportante', [['autoportante', 'Autoportante'], ['estaiada', 'Estaiada']])}</label>
        <label class="campo"><span>Empreendimento desta estrutura</span>${seletor(b + '.linhaId', T.linhaId, app.estado.linhas.map(l => [l.id, l.nome]))}</label>
        ${campoTxt('Fornecedor da estrutura', b + '.fornecedor', T.fornecedor)}
      </div><p class="nota">Conjuntos de solos desta estrutura: ${conjuntos}</p>
      ${T.tipoEstrutura === 'estaiada' ? '<div class="aviso">Estrutura estaiada: dimensionamento a implementar (mastro e estai).</div>' : ''}
      <div class="acoes"><button data-acao="novaTorre">+ Estrutura</button> <button data-acao="duplicarTorre">Duplicar</button> <button data-acao="excluirTorre" class="perigo">Excluir</button></div></section>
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

    function corpoCargas() {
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
      return `<section class="cartao"><h2>Cargas <small>${esc(T.nome)} · o tipo de carga define o fator da tensão de borda na compressão da sapata (vento 1,3; sem vento 1,0)</small></h2>${imp}</section>${conf}<section class="cartao">${tabela('compressao')}${tabela('tracao')}</section>`;
    }

    function criterios() {
      const P = app.estado.padrao, alt = app.estado.alteracoes || {}, trav = !app.estado.avancado;
      const c = (rot, grupo, k, casas) => campoNum(rot, `padrao.${grupo}.${k}`, P[grupo][k],
        { casas, travado: trav, alterado: !!alt[`${grupo}.${k}`], dica: alt[`${grupo}.${k}`] ? 'padrão: ' + fmt(alt[`${grupo}.${k}`].padrao, casas) : '' });
      return `<section class="cartao"><h2>Materiais e critérios (Padrão ARAXA)
        <label class="chave"><input type="checkbox" data-acao-change="avancado"${app.estado.avancado ? ' checked' : ''}> Modo avançado</label></h2>
        <div class="grade">${c('fck (MPa)', 'materiais', 'fck_mpa', 0)}${c('fyk (MPa)', 'materiais', 'fyk_mpa', 0)}${c('γc tubulão', 'materiais', 'gamma_concreto_tubulao', 2)}
        ${c('γc demais', 'materiais', 'gamma_concreto_demais', 2)}${c('γs', 'materiais', 'gamma_aco', 2)}${c('Cobrimento (cm)', 'materiais', 'cobrimento_cm', 1)}
        ${c('γf geotécnico', 'materiais', 'coef_geotecnico', 2)}${c('γf estrutural', 'materiais', 'coef_estrutural', 2)}
        ${c('L máximo do tubulão (m)', 'grade', 'L_max', 2)}${c('A máximo da sapata (m)', 'grade', 'A_max', 2)}${c('Profundidade máxima da sapata (m)', 'grade', 'prof_max', 2)}</div>
        ${Object.keys(alt).length ? `<p class="nota">Valores fora do Padrão ARAXA ficam marcados e saem na memória de cálculo.</p>` : ''}</section>`;
    }

    function telaMateriais() {
      const P = app.estado.padrao, alt = app.estado.alteracoes || {}, trav = !app.estado.avancado;
      const lista = (rot, k) => `<label class="campo${alt['armaduras.' + k] ? ' alterado' : ''}"><span>${esc(rot)}</span><input type="text" data-path="padrao.armaduras.${k}" data-lista="1" value="${esc((P.armaduras[k] || []).map(x => fmt(x, x % 1 ? 1 : 0)).join('; '))}"${trav ? ' disabled' : ''}></label>`;
      return `<div class="cab"><h1>Materiais</h1><p>Concreto, aço, coeficientes e bitolas do Padrão ARAXA. O modo avançado libera a edição; o que mudar sai destacado na memória.</p></div>
        ${criterios()}<section class="cartao"><h2>Bitolas disponíveis</h2><div class="grade">${lista('Ø N1 · longitudinais (mm)', 'bitolas_longitudinais_disponiveis_mm')}${lista('Ø N2 · estribos (mm)', 'bitolas_estribos_disponiveis_mm')}</div></section>`;
    }

    // parâmetros que valem por estrutura e solo (G mín/G máx e sapata): uma coluna por estrutura ligada ao conjunto
    const POR_ESTRUTURA = [['G mín (m)', 'afl.min', 2], ['G máx (m)', 'afl.max', 2], ['σadm (kgf/cm²)', 'sap.sigma_adm', 2],
      ['Solo-cimento', 'sap.solo_cimento', null], ['γ solo-cimento (kgf/m³)', 'sap.gamma_sc', 0], ['Ø base (mm)', 'sap.barra_base_mm', 1],
      ['Ø fuste (mm)', 'sap.barra_fuste_mm', 1], ['Barras extras na base', 'sap.barras_extra_base', 0]];

    function telaSolos() {
      const tip = tipif(), it = app.estado.tipificacoes.indexOf(tip);
      const estruturas = app.estado.torres.filter(t => t.tips.includes(tip.id));
      const linhas = tip.solos.map((s, j) => {
        const sb = `tipificacoes.${it}.solos.${j}`;
        const itens = estruturas.map(t => {
          const porTip = app.estado.fund[t.id] || (app.estado.fund[t.id] = {});
          return itemDe(porTip[tip.id] || (porTip[tip.id] = {}), s.nome);
        });
        const corpo = POR_ESTRUTURA.map(([rot, k, casas]) => `<tr><td>${esc(rot)}</td>${estruturas.map((t, n) => {
          const caminho = `fund.${t.id}.${tip.id}.${s.nome}.${k}`, v = getPath(itens[n], k);
          return `<td>${casas === null ? seletor(caminho, v || 'Não', [['Não', 'Não'], ['Sim', 'Sim']]) : campoNum('', caminho, v, { casas })}</td>`;
        }).join('')}</tr>`).join('');
        const porEstr = estruturas.length ? `<h4>Por estrutura</h4><table class="edit por-estrutura"><thead><tr><th></th>${estruturas.map(t => `<th>${esc(t.nome)}</th>`).join('')}</tr></thead><tbody>${corpo}</tbody></table>`
          : '<p class="nota">Nenhuma estrutura ligada a este conjunto (ligue na aba Série de estruturas).</p>';
        return `<div class="solo"><h3>Solo ${esc(s.nome)}</h3><div class="grade">
          ${campoTxt('Nome', sb + '.nome', s.nome)}${campoNum('γ (kgf/m³)', sb + '.gamma_kgf_m3', s.gamma_kgf_m3, { casas: 0 })}${campoNum('φ (°)', sb + '.phi_graus', s.phi_graus, { casas: 1 })}
          ${campoNum('c (kgf/m²)', sb + '.coesao_kgf_m2', s.coesao_kgf_m2, { casas: 0 })}${campoNum('Aderência (kgf/cm²)', sb + '.aderencia_kgf_cm2', s.aderencia_kgf_cm2)}
          <label class="campo"><span>Submerso</span>${seletor(sb + '.submerso', s.submerso ? 'sim' : 'nao', [['nao', 'Não'], ['sim', 'Sim']], 'data-bool="1"')}</label></div>
          ${porEstr}</div>`;
      }).join('');
      return `<div class="cab"><h1>Solos típicos</h1><p>Conjuntos de solos (por trecho ou região) e os parâmetros de cada solo típico. G mín, G máx e os parâmetros da sapata valem por estrutura.</p></div>
        <section class="cartao"><div class="acoes"><label class="campo inline"><span>Conjunto de solos</span>${seletor('_tip', tip.id, app.estado.tipificacoes.map(t => [t.id, t.nome]), 'data-acao-change="trocarTip"')}</label>
        ${campoTxt('Nome do conjunto', `tipificacoes.${it}.nome`, tip.nome)}
        <button data-acao="novoConjunto">+ Conjunto</button> <button data-acao="novoSolo">+ Solo</button></div>${linhas || '<p class="nota">Nenhum solo neste conjunto.</p>'}</section>`;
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

    // resumo por solo da estrutura atual: tipo adotado, geometria, o que governa (com o autor) e situação
    function resumoSolos() {
      const F = fundTip(), tip = tipif();
      const linhas = tip.solos.map(s => {
        const item = itemDe(F, s.nome), tipo = item.adotado;
        if (!tipo) return `<tr><td>${esc(s.nome)}</td><td>—</td><td>—</td><td>—</td><td>adote um tipo</td></tr>`;
        const c = celulaTipo(s.nome, tipo, item), v = c.verificacao;
        const gov = v && v.governa && v.governa.verificacao;
        const vg = gov && v.verificacoes && v.verificacoes[gov];
        const autor = vg && vg.autor ? ((F2().tipos.autoresDe(tipo, gov).find(a => a.id === vg.autor) || {}).nome || vg.autor) : '';
        const nomeGov = gov ? (F2().tipos.ESFORCOS.find(e => e[0] === gov) || [gov, gov])[1] : '—';
        const sit = c.erro ? 'erro' : c.motivo ? 'não atende' : v ? (v.atende ? 'atende' : 'não atende') : 'não calculado';
        return `<tr><td>${esc(s.nome)}</td><td>${esc(TIPOS[tipo])}</td><td>${esc(c.geometria ? textoGeometria(c.geometria, tipo) : '—')}</td>
          <td>${esc(nomeGov)}${autor ? ` · ${esc(autor)}` : ''}${vg && typeof vg.fs === 'number' ? ` (${fmt(vg.fs, 2)})` : ''}</td><td class="${sit === 'atende' ? '' : 'falha'}">${sit}</td></tr>`;
      }).join('');
      return `<section class="cartao"><h2>Resultado por solo <small>${esc(torre().nome)} · ${esc(tip.nome)}</small></h2>
        <table class="resumo-solos"><thead><tr><th>Solo</th><th>Tipo adotado</th><th>Geometria</th><th>Governa</th><th>Situação</th></tr></thead><tbody>${linhas}</tbody></table></section>`;
    }

    // troca de autor pendente: pede o motivo antes de gravar
    function caixaTrocaAutor(solo) {
      const t = app.trocaAutor;
      if (!t || t.solo !== solo) return '';
      const nome = t.autor ? ((F2().tipos.autoresDe(t.tipo, t.esforco).find(a => a.id === t.autor) || {}).nome || t.autor) : 'mais conservador (automático)';
      const esf = (F2().tipos.ESFORCOS.find(e => e[0] === t.esforco) || [t.esforco, t.esforco])[1];
      return `<div class="aviso">Trocar o autor de ${esc(esf)} (${esc(TIPOS[t.tipo])}) para <b>${esc(nome)}</b>. Informe o motivo (sai na memória de cálculo):
        <input type="text" data-campo="motivoAutor"${t.invalido ? ' class="invalido"' : ''} value="${esc(t.motivo || '')}">
        <button class="principal" data-acao="confirmarAutor">Confirmar</button> <button data-acao="cancelarAutor">Cancelar</button></div>`;
    }

    function telaDimensionamento() {
      ajustarConjunto();
      const F = fundTip(), tip = tipif(), T = torre();
      const seletores = `<label class="campo inline"><span>Estrutura</span>${seletor('_torre', T.id, app.estado.torres.map(t => [t.id, t.nome]), 'data-acao-change="trocarTorre"')}</label>
        <label class="campo inline"><span>Conjunto de solos</span>${seletor('_tip', tip.id, app.estado.tipificacoes.filter(t => T.tips.includes(t.id)).map(t => [t.id, t.nome]), 'data-acao-change="trocarTip"')}</label>`;
      const cab = `<div class="cab"><h1>Dimensionamento</h1><p>Estrutura → solo típico → tipo de fundação → geotécnico (autores lado a lado) → estrutural. Compare e adote um tipo por solo.</p></div>`;
      if (T.tipoEstrutura === 'estaiada') {
        return cab + `<section class="cartao"><div class="acoes">${seletores}</div><div class="aviso">Estrutura estaiada: dimensionamento a implementar.</div></section>`;
      }
      const blocos = tip.solos.map(s => {
        const item = itemDe(F, s.nome);
        const porTipo = {};
        for (const t of F2().tipos.LISTA) porTipo[t.id] = celulaTipo(s.nome, t.id, item);
        return `<section class="cartao"><h2>${esc(T.nome)} · Solo ${esc(s.nome)}</h2>
          ${F2().dimensionamento.tabelaComparativa(s.nome, porTipo, item.adotado)}${caixaTrocaAutor(s.nome)}</section>${painel(s.nome, item)}`;
      }).join('');
      // tipos de fundação no topo: os do registro (preto = adotado em algum solo) e os futuros, tracejados
      const usados = t => tip.solos.filter(s => (F[s.nome] || {}).adotado === t).map(s => s.nome);
      const tiposHtml = `<div class="tipos">${F2().tipos.LISTA.map(t => { const u = usados(t.id);
          return `<div class="tipo${u.length ? ' usado' : ''}"><b>${esc(t.nome)}</b><small>${u.length ? 'adotado em ' + esc(u.join(', ')) : 'motor/' + esc(t.motor) + '.py'}</small></div>`; }).join('')}
        ${['Bloco ancorado em rocha', 'Viga L', 'Estaca raiz', 'Estaca helicoidal'].map(n => `<div class="tipo futuro"><b>${n}</b><small>a implementar</small></div>`).join('')}</div>`;
      return cab + tiposHtml + `<section class="cartao"><div class="acoes">${seletores} <button class="principal" data-acao="calcular"${app.rodando ? ' disabled' : ''}>${app.rodando ? 'Calculando…' : 'Dimensionar e verificar'}</button></div></section>
        ${tip.solos.length ? resumoSolos() : ''}${blocos || '<section class="cartao"><p class="nota">Nenhum solo neste conjunto.</p></section>'}`;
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

    // documento: memória (prévia, PDF, Word, Excel) e DXF, com o tipo adotado de cada solo
    function cartaoDocumento() {
      return `<section class="cartao"><h2>Documento <small>memória de cálculo no padrão ARAXA e prancha DXF, com o tipo adotado de cada solo</small></h2>
        ${botoesAdotados('previa', 'Pré-visualizar — ')}
        <div class="acoes"><button data-acao="imprimir"${app.preview ? '' : ' disabled'}>Imprimir / PDF</button> <button data-acao="word"${app.preview ? '' : ' disabled'}>Word</button> <button data-acao="excel"${app.preview ? '' : ' disabled'}>Excel (.xlsx)</button></div>
        ${app.preview ? '<iframe class="previa" title="Memória de cálculo"></iframe>' : ''}
        <h3>Desenho (DXF)</h3>${botoesAdotados('dxf', 'DXF — ')}
        <p class="nota">O DXF usa a geometria adotada (ou digitada) de cada solo. Na primeira vez o programa baixa a biblioteca de desenho.</p></section>`;
    }

    // resultado de um tipo num solo: o gravado (Programado) ou o verificado nesta sessão (Digitado, só a estrutura atual)
    function resultadoDe(estrId, tipId, solo, tipo) {
      const salvo = F2().tipificacao.resultadoSalvo(app.estado)(estrId, tipId, solo, tipo);
      if (salvo) return salvo;
      if (estrId !== torre().id || tipId !== tipif().id) return null;
      const v = (app.verificados[tipo] || {})[solo];
      return v && !v.erro ? v : null;
    }
    const linhaAtual = () => app.estado.linhas.find(l => l.id === (app.linhaTipId || torre().linhaId)) || app.estado.linhas[0];

    function telaQuantitativos() {
      const T = torre(), tip = tipif(), F = fundTip();
      const adotados = tip.solos.map(s => s.nome).filter(n => F[n] && F[n].adotado);
      const linhasAd = adotados.map(n => {
        const tipo = F[n].adotado, v = resultadoDe(T.id, tip.id, n, tipo);
        const r = v ? F2().tipos.resumo(v, tipo) : {};
        const g = F[n].tipos[tipo].modo === 'verificar' ? F[n].tipos[tipo].geometria : (F[n].tipos[tipo].adotada || {}).geometria;
        return `<tr><td>${esc(n)}</td><td>${esc(TIPOS[tipo])}</td><td>${esc(g ? textoGeometria(g, tipo) : '—')}</td>
          <td class="num">${v ? fmt(r.concreto, 2) : '—'}</td><td class="num">${v ? fmt(r.aco, 0) : '—'}</td><td class="num">${v ? fmt(r.escavacao, 2) : '—'}</td>
          <td><button class="discreto" data-acao="esquema" data-solo="${esc(n)}" data-tipo="${tipo}">Ver esquema</button></td></tr>`;
      }).join('');
      const cAd = `<section class="cartao"><h2>Fundações adotadas <small>${esc(T.nome)} · ${esc(tip.nome)}</small></h2>${adotados.length
        ? `<table><thead><tr><th>Solo</th><th>Tipo</th><th>Geometria</th><th class="num">Concreto (m³)</th><th class="num">Aço (kg)</th><th class="num">Escavação (m³)</th><th></th></tr></thead><tbody>${linhasAd}</tbody></table>`
        : '<p class="nota">Adote um tipo de fundação na aba Dimensionamento.</p>'}</section>`;
      return `<div class="cab"><h1>Quantitativos e esquemas</h1><p>Fundações adotadas, esquemas, total da linha e documento.</p></div>${cAd}${cartaoEsquemas()}${cartaoTotalLinha()}${cartaoDocumento()}`;
    }

    // esquema do solo escolhido em "Ver esquema" (só do tipo adotado); sempre com id, para ser trocado sozinho
    const esquemaVisivel = () => { const det = app.detalhe, F = fundTip(); return !!(det && F[det.solo] && F[det.solo].adotado === det.tipo); };
    function cartaoEsquemas() {
      let cEsq = '<section id="cartao-esquemas" hidden></section>';
      const det = app.detalhe;
      if (esquemaVisivel()) {
        const dr = app.detalheRun[chaveDet(det.tipo, det.solo)];
        const corpo = !dr || dr.carregando ? '<p class="nota">carregando o esquema…</p>' : dr.erro ? `<div class="aviso">${esc(dr.erro)}</div>`
          : `<div class="figuras">${(dr.figuras || {}).corte || ''}${(dr.figuras || {}).planta || ''}</div>`;
        cEsq = `<section class="cartao" id="cartao-esquemas"><h2>Esquemas <small>Solo ${esc(det.solo)} · ${esc(TIPOS[det.tipo])}: corte da fundação; planta, seção e armadura</small></h2>${corpo}</section>`;
      }
      return cEsq;
    }

    function cartaoTotalLinha() {
      const L = linhaAtual();
      const tot = F2().tipificacao.totalLinha(app.estado, L.id, resultadoDe);
      const pend = tot.pendentes.length ? `<p class="nota">Pendentes (${tot.pendentes.length}): ${tot.pendentes.slice(0, 20).map(p => `${esc(p.torre)} pé ${p.pe}: ${esc(p.motivo)}`).join(' · ')}${tot.pendentes.length > 20 ? ' …' : ''}</p>` : '';
      const cTot = `<section class="cartao"><h2>Total da linha <small>${esc(L.nome)} · ${(L.torresLinha || []).length} torre(s), ${tot.pes} pé(s) somado(s)</small></h2>
        ${(L.torresLinha || []).length ? `<table><tbody><tr><td>Concreto</td><td class="num">${fmt(tot.concreto, 2)}</td><td>m³</td></tr>
          <tr><td>Aço</td><td class="num">${fmt(tot.aco, 0)}</td><td>kg</td></tr><tr><td>Escavação</td><td class="num">${fmt(tot.escavacao, 2)}</td><td>m³</td></tr></tbody></table>${pend}`
          : '<p class="nota">Preencha as torres da linha na aba Tipificação.</p>'}</section>`;
      return cTot;
    }

    function telaTipificacao() {
      const L = linhaAtual(), il = app.estado.linhas.indexOf(L), TL = L.torresLinha || (L.torresLinha = []);
      const estrs = [['', '—']].concat(app.estado.torres.map(t => [t.id, t.nome]));
      const conjs = [['', '—']].concat(app.estado.tipificacoes.map(t => [t.id, t.nome]));
      const linhas = TL.map((t, j) => {
        const b = `linhas.${il}.torresLinha.${j}`;
        const pes = F2().tipificacao.PES.map(p => {
          const pe = (t.pes || {})[p] || {};
          const tp = app.estado.tipificacoes.find(x => x.id === pe.tipId);
          const solos = [['', '—']].concat(tp ? tp.solos.map(s => [s.nome, s.nome]) : []);
          const it = t.estruturaId && pe.tipId && pe.solo ? (((app.estado.fund[t.estruturaId] || {})[pe.tipId]) || {})[pe.solo] : null;
          return `<td>${seletor(`${b}.pes.${p}.tipId`, pe.tipId || '', conjs)}</td><td>${seletor(`${b}.pes.${p}.solo`, pe.solo || '', solos)}</td>
            <td>${campoNum('', `${b}.pes.${p}.afl_m`, pe.afl_m, { casas: 2 })}</td><td>${it && it.adotado ? esc(TIPOS[it.adotado]) : '—'}</td>`;
        }).join('');
        return `<tr><td>${campoTxt('', b + '.nome', t.nome)}</td><td>${seletor(b + '.estruturaId', t.estruturaId || '', estrs)}</td>
          <td>${campoNum('', b + '.altura_m', t.altura_m, { casas: 1 })}</td>${pes}
          <td><button class="discreto" data-acao="removerTorreLinha" data-j="${j}">remover</button></td></tr>`;
      }).join('');
      const cabPes = F2().tipificacao.PES.map(p => `<th>Pé ${p}: conjunto</th><th>solo</th><th>afl. (m)</th><th>fundação</th>`).join('');
      const av = F2().tipificacao.avisos(app.estado, L.id);
      const probs = app.problemasTip && app.problemasTip.length
        ? `<div class="aviso-erro"><b>Linhas coladas com problema</b> (entraram com o campo vazio):<ul>${app.problemasTip.map(p => `<li>Linha ${p.linha}: ${esc(p.msg)}</li>`).join('')}</ul></div>` : '';
      return `<div class="cab"><h1>Tipificação</h1><p>Torres da linha, pé a pé: estrutura, conjunto de solos, solo típico e afloramento (dados do eletromecânico). A fundação de cada pé é o tipo adotado no Dimensionamento.</p></div>
        <section class="cartao"><div class="acoes"><label class="campo inline"><span>Empreendimento</span>${seletor('_linhaTip', L.id, app.estado.linhas.map(l => [l.id, l.nome]), 'data-acao-change="trocarLinhaTip"')}</label>
          <button data-acao="novaTorreLinha">+ Torre</button></div>
          <div class="rolagem"><table class="edit tipificacao"><thead><tr><th>Torre</th><th>Estrutura</th><th>Altura (m)</th>${cabPes}<th></th></tr></thead><tbody>${linhas}</tbody></table></div>
          ${TL.length ? '' : '<p class="nota">Nenhuma torre. Use “+ Torre” ou cole do Excel.</p>'}</section>
        <section class="cartao"><h2>Colar do Excel <small>colunas: Torre, Estrutura, Altura, e para cada pé A, B, C, D: Conjunto, Solo, Afloramento</small></h2>
          <textarea data-campo="colarTipificacao" rows="5" placeholder="Copie as linhas no Excel e cole aqui"></textarea>
          <div class="acoes"><button class="principal" data-acao="colarTipificacao">Acrescentar torres</button></div>${probs}</section>
        ${av.length ? `<section class="cartao"><h2>Avisos <small>${av.length}</small></h2><ul>${av.map(a => `<li>${esc(a.torre)}${a.pe ? ` pé ${a.pe}` : ''}: ${esc(a.msg)}</li>`).join('')}</ul></section>` : ''}`;
    }

    // ---------------- render
    function renderMenu() {
      const ok = etapasConcluidas(app.estado, torre().id);
      // contagens à direita, como na primeira versão
      const L = app.estado.linhas.find(l => l.id === torre().linhaId) || app.estado.linhas[0];
      const cont = { serie: app.estado.torres.filter(t => t.linhaId === L.id).length, solos: tipif().solos.length,
                     tipificacao: (L.torresLinha || []).length };
      $('nav.menu').innerHTML = `<div><div class="marca"><small>LT · FUNDAÇÕES</small><b>Dimensionamento</b></div><div class="etapas">${ETAPAS.map(([k, t]) =>
        `<button data-etapa="${k}" class="${app.etapa === k ? 'ativo' : ''}"><span class="rot">${t}${ok[k] ? '<span class="ok">✓</span>' : ''}</span><span class="cont">${cont[k] || ''}</span></button>`).join('')}</div></div>
        <div class="rodape"><button data-acao="salvar">↓ Salvar projeto</button><label class="botao">↑ Abrir projeto<input type="file" accept=".json" data-acao-arquivo="abrir" hidden></label>
        <div class="status">${esc(app.statusMotor)}</div></div>`;
    }

    function render() {
      renderMenu();
      const telas = { serie: telaSerie, solos: telaSolos, materiais: telaMateriais, dimensionamento: telaDimensionamento, tipificacao: telaTipificacao, quantitativos: telaQuantitativos };
      const avisos = (app.erro ? `<div class="aviso-erro">${esc(app.erro)}</div>` : '') + (app.aviso ? `<div class="aviso">${esc(app.aviso)}</div>` : '');
      $('main').innerHTML = avisos + telas[app.etapa]();
      const fr = $('iframe.previa');
      if (fr && app.preview) fr.srcdoc = app.preview.html;
      if ((app.etapa === 'dimensionamento' || (app.etapa === 'quantitativos' && esquemaVisivel())) && app.detalhe) carregarDetalhe();
    }

    // atualizações em segundo plano (status do motor, progresso, alternativas): só redesenham a tela de Dimensionamento,
    // para não recarregar a pré-visualização da memória nem tirar o cursor de um campo
    function renderFundo() {
      if (app.etapa === 'dimensionamento') return render();
      renderMenu();
      const q = app.etapa === 'quantitativos' && $('#cartao-esquemas');
      if (q) q.outerHTML = cartaoEsquemas();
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
      novaLinha() { app.estado.linhas.push({ id: novoId('l'), nome: 'Empreendimento ' + (app.estado.linhas.length + 1), torresLinha: [] }); mudou(); },
      novoConjunto() {
        const id = novoId('tp');
        app.estado.tipificacoes.push({ id, nome: 'Conjunto ' + (app.estado.tipificacoes.length + 1), solos: [] });
        if (!torre().tips.includes(id)) torre().tips.push(id);
        app.tipId = id; limparSessao(); mudou();
      },
      novaTorreNaLinha(b) {
        const id = novoId('t');
        const t = F2().estado.torreVazia(id, 'Torre ' + (app.estado.torres.length + 1));
        t.linhaId = b.dataset.linha;
        t.tips = [app.estado.tipificacoes[0].id];
        app.estado.torres.push(t);
        app.torreId = id; limparSessao();
        mudou();
      },
      abrirTorre(b) { app.torreId = b.dataset.torre; app.linhaId = null; ajustarConjunto(); limparSessao(); app.etapa = 'serie'; render(); },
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
      confirmarAutor() {
        const t = app.trocaAutor;
        if (!t) return;
        const campo = $('input[data-campo="motivoAutor"]');
        const motivo = campo ? campo.value.trim() : '';
        if (!motivo) { t.invalido = true; t.motivo = campo ? campo.value : ''; return render(); }
        const it = itemDe(fundTip(), t.solo).tipos[t.tipo];
        it.autores = it.autores || {}; it.autoresMotivo = it.autoresMotivo || {};
        if (t.autor) { it.autores[t.esforco] = t.autor; it.autoresMotivo[t.esforco] = motivo; }
        else { delete it.autores[t.esforco]; it.autoresMotivo[t.esforco] = motivo; }
        // o resultado anterior foi calculado com outro autor: recalcular
        it.adotada = null;
        if (app.resultados[t.tipo]) delete app.resultados[t.tipo][t.solo];
        if (app.verificados[t.tipo]) delete app.verificados[t.tipo][t.solo];
        delete app.detalheRun[chaveDet(t.tipo, t.solo)];
        app.trocaAutor = null;
        app.aviso = `Autor trocado: recalcule o solo ${t.solo}.`;
        mudou();
      },
      cancelarAutor() { app.trocaAutor = null; render(); },
      colarTipificacao() {
        const ta = $('textarea[data-campo="colarTipificacao"]');
        const { linhas, problemas } = F2().tipificacao.colar(ta ? ta.value : '', app.estado);
        const L = linhaAtual();
        L.torresLinha = (L.torresLinha || []).concat(linhas);
        app.problemasTip = problemas;
        mudou();
      },
      novaTorreLinha() {
        const L = linhaAtual();
        (L.torresLinha || (L.torresLinha = [])).push({ id: novoId('tl'), nome: 'T' + String((L.torresLinha || []).length + 1).padStart(2, '0'),
          estruturaId: torre().id, altura_m: null, pes: F2().estado.pesVazios() });
        mudou();
      },
      removerTorreLinha(b) { linhaAtual().torresLinha.splice(+b.dataset.j, 1); mudou(); },
      esquema(b) { app.detalhe = { solo: b.dataset.solo, tipo: b.dataset.tipo }; render(); },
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

    // o conjunto de solos selecionado precisa estar ligado à estrutura (senão a tela mostraria um e calcularia outro)
    function ajustarConjunto() {
      const T = torre();
      if (!T.tips.includes(tipif().id)) app.tipId = T.tips[0];
    }

    function limparSessao() { app.resultados = {}; app.verificados = {}; app.detalhe = null; app.detalheRun = {}; app.trocaAutor = null; }

    function aoMudar(ev) {
      const el = ev.target;
      if (el.dataset.acaoChange === 'tipoArquivo') { app.tipoArquivo = el.value; app.erro = null; return render(); }
      if (el.dataset.acaoChange === 'trocarTorre') { app.torreId = el.value; ajustarConjunto(); limparSessao(); return render(); }
      if (el.dataset.acaoChange === 'trocarLinha') {
        app.linhaId = el.value;
        const primeira = app.estado.torres.find(t => t.linhaId === el.value);
        if (primeira) { app.torreId = primeira.id; ajustarConjunto(); limparSessao(); }
        return render();
      }
      if (el.dataset.acaoChange === 'trocarTip') { app.tipId = el.value; limparSessao(); return render(); }
      if (el.dataset.acaoChange === 'trocarLinhaTip') { app.linhaTipId = el.value; app.problemasTip = null; return render(); }
      if (el.dataset.acaoChange === 'trocarAutor') {
        app.trocaAutor = { solo: el.dataset.solo, tipo: el.dataset.tipo, esforco: el.dataset.esforco, autor: el.value, motivo: '' };
        return render();
      }
      if (el.dataset.acaoChange === 'avancado') { app.estado.avancado = el.checked; return mudou(); }
      if (el.dataset.acaoChange === 'ligarConjunto') {
        const T = torre(), id = el.dataset.tip;
        T.tips = el.checked ? T.tips.concat(T.tips.includes(id) ? [] : [id]) : T.tips.filter(x => x !== id);
        if (!T.tips.length) T.tips = [id];      // a estrutura fica com pelo menos um conjunto
        ajustarConjunto(); limparSessao(); return mudou();
      }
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
      else if (el.dataset.lista) {
        valor = el.value.split(/[;\s]+/).filter(Boolean).map(x => num(x));
        if (!valor.length || valor.some(x => Number.isNaN(x))) { el.classList.add('invalido'); app.erro = `Lista inválida: "${el.value}"`; return render(); }
      }
      else if (el.dataset.texto) valor = el.value === '' && /tipo_carga$/.test(caminho) ? null : el.value;
      else {
        valor = el.value.trim() === '' ? null : num(el.value);
        if (Number.isNaN(valor)) { el.classList.add('invalido'); app.erro = `Número inválido: "${el.value}"`; return render(); }
      }
      app.erro = null;
      if (caminho.startsWith('padrao.')) {
        const rel = caminho.slice(7), orig = getPath(padraoOriginal(), rel);
        app.estado.alteracoes = app.estado.alteracoes || {};
        if (JSON.stringify(valor) === JSON.stringify(orig)) delete app.estado.alteracoes[rel]; else app.estado.alteracoes[rel] = { padrao: orig, valor };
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
      const estrutural = /\.(modo|tipo|sistema|linhaId|tipo_carga|nome|submerso|tipoEstrutura|estruturaId|tipId|solo|afl_m)$/.test(caminho) || caminho.startsWith('padrao.');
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
        app.tipoArquivo = ''; app.etapa = 'serie'; app.erro = null; render();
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
