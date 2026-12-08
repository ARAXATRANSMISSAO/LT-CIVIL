// Motor de cálculo: o pacote Python `fundacoes` (plano 1A) rodando no Pyodide, dentro de um Web Worker,
// para a tela não travar. O código Python vem de window.F2_EMBUTIDOS (app/embutidos.js).
(function (raiz) {
  'use strict';

  const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/';
  const FUNCOES = ['padrao_araxa', 'verificar', 'dimensionar', 'completar_alternativa', 'verificar_autores'];
  const TIMEOUT_MS = 90000;

  // ---- rodam DENTRO do worker (e no Node, nos testes): mesma rotina nos dois lugares ----
  function prepararPython(py, emb) {
    py.FS.mkdirTree('/home/pyodide/fundacoes');
    for (const [arq, fonte] of Object.entries(emb.py || {})) py.FS.writeFile('/home/pyodide/' + arq, fonte);
    py.runPython([
      'import sys, json',
      "if '/home/pyodide' not in sys.path: sys.path.insert(0, '/home/pyodide')",
      'from fundacoes import api as _api',
    ].join('\n'));
  }

  function chamarPython(py, funcao, args, onProgresso) {
    return new Promise((ok, falha) => {
      if (!['padrao_araxa', 'verificar', 'dimensionar', 'completar_alternativa', 'verificar_autores'].includes(funcao)) {
        falha(new Error('função não permitida: ' + funcao));
        return;
      }
      try {
        py.globals.set('_args_json', JSON.stringify(args || []));
        py.globals.set('_prog_js', onProgresso ? (txt => onProgresso(JSON.parse(txt))) : null);
        const r = py.runPython([
          '_args = json.loads(_args_json)',
          `_f = getattr(_api, ${JSON.stringify(funcao)})`,
          "if _f.__name__ == 'dimensionar':",
          '    _cb = (lambda p: _prog_js(json.dumps(p))) if _prog_js is not None else None',
          '    _r = _f(_args[0], _cb)',
          'else:',
          '    _r = _f(*_args)',
          'json.dumps(_r, default=float)',
        ].join('\n'));
        ok(JSON.parse(r));
      } catch (e) {
        falha(new Error(String(e && e.message || e).split('\n').filter(Boolean).slice(-1)[0] || String(e)));
      }
    });
  }

  // ---- código-fonte do worker (vira um Blob) ----
  function fonteWorker() {
    return [
      `importScripts(${JSON.stringify(PYODIDE + 'pyodide.js')});`,
      prepararPython.toString(),
      chamarPython.toString(),
      'let py = null, emb = null, dxfPronto = null;',
      'async function carregarDxf(whl) {',
      "  await py.loadPackage('micropip');",
      "  const mp = py.pyimport('micropip');",
      '  let erro = null;',
      "  for (const alvo of [whl, 'ezdxf'].filter(Boolean)) { try { await mp.install(alvo); erro = null; break; } catch (e) { erro = e; } }",
      '  if (erro) throw erro;',
      "  py.FS.writeFile('/home/pyodide/desenho_dxf.py', emb.desenho_dxf);",
      "  py.runPython('import desenho_dxf as _dxf');",
      '}',
      'onmessage = async (ev) => {',
      '  const m = ev.data;',
      '  try {',
      "    if (m.tipo === 'iniciar') {",
      "      postMessage({ tipo: 'status', msg: 'Carregando Python…' });",
      '      py = await loadPyodide();',
      "      postMessage({ tipo: 'status', msg: 'Carregando bibliotecas…' });",
      "      await py.loadPackage(['numpy', 'pandas']);",
      '      emb = m.embutidos; prepararPython(py, emb);',
      "      postMessage({ tipo: 'pronto' });",
      "    } else if (m.tipo === 'chamar') {",
      "      const r = await chamarPython(py, m.funcao, m.args, p => postMessage({ tipo: 'progresso', id: m.id, solo: p.solo, fracao: p.fracao }));",
      "      postMessage({ tipo: 'ok', id: m.id, resultado: r });",
      "    } else if (m.tipo === 'dxf') {",
      '      if (!dxfPronto) dxfPronto = carregarDxf(m.whl);',
      '      await dxfPronto;',
      "      py.globals.set('_dxf_json', m.json);",
      "      const out = JSON.parse(py.runPython('_dxf.rodar(_dxf_json)'));",
      "      postMessage({ tipo: 'ok', id: m.id, resultado: out.dxf });",
      '    }',
      '  } catch (e) {',
      "    postMessage({ tipo: 'erro', id: m.id, erro: String(e && e.message || e) });",
      '  }',
      '};',
    ].join('\n');
  }

  // ---- lado da página ----
  function _criar({ criarWorker, timeoutMs = TIMEOUT_MS, timeoutInicioMs = 180000, embutidos, onStatus = () => {} }) {
    let worker = null, iniciado = null, seq = 0;
    const pendentes = new Map();
    const m = { reinicios: 0 };

    // encerra o worker atual e falha TODAS as chamadas pendentes (o worker morto não responde mais nenhuma)
    function derrubar(erro) {
      for (const p of pendentes.values()) { clearTimeout(p.timer); p.falha(erro); }
      pendentes.clear();
      if (worker) { try { worker.terminate(); } catch (e) { /* já encerrado */ } }
    }

    function receber(d) {
      if (d.tipo === 'status') return onStatus(d.msg);
      const p = pendentes.get(d.id);
      if (!p) return;
      if (d.tipo === 'progresso') return p.onProgresso && p.onProgresso({ solo: d.solo, fracao: d.fracao });
      clearTimeout(p.timer);
      pendentes.delete(d.id);
      if (d.tipo === 'ok') p.ok(d.resultado);
      else p.falha(new Error(d.erro));
    }

    m.iniciar = function () {
      const w = worker = criarWorker();
      iniciado = new Promise((ok, falha) => {
        const relogio = setTimeout(() => falha(new Error('O motor de cálculo não terminou de carregar (verifique a conexão com a internet).')),
                                   timeoutInicioMs);
        w.onmessage = ev => {
          const d = ev.data || {};
          if (d.tipo === 'pronto') { clearTimeout(relogio); ok(); }
          else if (d.tipo === 'erro' && d.id === undefined) { clearTimeout(relogio); falha(new Error(d.erro)); }
          else receber(d);
        };
        w.onerror = ev => {
          clearTimeout(relogio);
          const erro = new Error('Falha ao carregar o motor de cálculo: ' + ((ev && ev.message) || 'erro desconhecido'));
          falha(erro);
          if (w === worker) derrubar(erro);
        };
      });
      iniciado.catch(() => {});   // quem chama trata; evita aviso de promessa sem tratamento
      w.postMessage({ tipo: 'iniciar', embutidos });
      return iniciado;
    };

    function enviar(msg, onProgresso) {
      return iniciado.then(() => new Promise((ok, falha) => {
        const id = ++seq;
        const timer = setTimeout(() => {
          const erro = new Error(`Cálculo excedeu ${Math.round(timeoutMs / 1000)} s; o motor foi reiniciado.`);
          derrubar(erro);
          m.reinicios += 1;
          m.iniciar();
        }, timeoutMs);
        pendentes.set(id, { ok, falha, timer, onProgresso });
        worker.postMessage(Object.assign({ id }, msg));
      }));
    }

    m.chamar = function (funcao, args, { onProgresso } = {}) {
      if (!FUNCOES.includes(funcao)) return Promise.reject(new Error('função não permitida: ' + funcao));
      return enviar({ tipo: 'chamar', funcao, args }, onProgresso);
    };

    m.dxf = function (json) {
      let whl = null;
      if (typeof location !== 'undefined' && /^https?:/.test(location.protocol)) {
        whl = new URL('../modelo/ezdxf-1.4.5-py3-none-any.whl', location.href).href;
      }
      return enviar({ tipo: 'dxf', json, whl });
    };

    m.pronto = () => iniciado;
    return m;
  }

  function criarNavegador(opcoes = {}) {
    const fonte = fonteWorker();
    return _criar(Object.assign({
      criarWorker: () => new Worker(URL.createObjectURL(new Blob([fonte], { type: 'text/javascript' }))),
      embutidos: raiz.F2_EMBUTIDOS,
    }, opcoes));
  }

  const api = { prepararPython, chamarPython, fonteWorker, _criar, criar: criarNavegador, FUNCOES, TIMEOUT_MS };
  raiz.F2 = raiz.F2 || {};
  raiz.F2.motor = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
