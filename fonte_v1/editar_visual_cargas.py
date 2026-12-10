"""Edição única (10/12/2026):
1. Resultado do stub mais visual: um cartão por E (calculado em destaque, digitado e diferença), croqui em planta
   desenhado com os valores do projeto e aviso quando E transversal e E longitudinal parecem trocados.
2. Cargas como na 2.0: um cartão só, com o sistema (Oblíquas/Retangulares), Importar CSV, Exportar CSV e Baixar modelo,
   e as tabelas de compressão e tração do sistema escolhido.
"""
import re
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


BOTAO = "border:1px solid rgba(29,31,33,.16);background:#fff;border-radius:4px;padding:5px 11px;white-space:nowrap;font:500 12px 'IBM Plex Sans',sans-serif"

# ====================================================================== 1. stub
i = s.index('        <div style="display:flex;flex-wrap:wrap;gap:6px 26px;padding:12px 16px;border-top:1px dashed rgba(29,31,33,.14);background:#f7f6f2">\n          <sc-for list="{{ stubReadout }}"')
j = s.index("      </section>", i)
s = s[:i] + """        <div style="padding:14px 16px;border-top:1px dashed rgba(29,31,33,.14);background:#f7f6f2;display:flex;flex-direction:column;gap:12px">
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px">
            <sc-for list="{{ eCards }}" as="ec" hint-placeholder-count="3">
              <div style="background:#fff;border:1px solid rgba(29,31,33,.1);border-left:4px solid {{ ec.cor }};border-radius:5px;padding:10px 12px;display:flex;flex-direction:column;gap:3px">
                <span style="font:600 11px 'IBM Plex Sans',sans-serif;color:#5d6166;letter-spacing:.02em">{{ ec.nome }} <span style="font-weight:400">· {{ ec.ang }}</span></span>
                <span style="font:600 22px/1.15 'IBM Plex Mono',monospace;color:#1d1f21">{{ ec.val }} <span style="font:500 12px 'IBM Plex Mono',monospace;color:#8a8e93">mm</span></span>
                <span style="font:400 11.5px 'IBM Plex Sans',sans-serif;color:#5d6166">{{ ec.origem }}</span>
                <sc-if value="{{ ec.temDif }}"><span style="align-self:flex-start;margin-top:2px;padding:2px 8px;border-radius:10px;background:{{ ec.difBg }};color:{{ ec.difC }};font:500 11px 'IBM Plex Mono',monospace">{{ ec.dif }}</span></sc-if>
              </div>
            </sc-for>
          </div>
          <sc-if value="{{ eTemAlerta }}"><div style="padding:9px 12px;border-left:3px solid oklch(0.55 0.16 30);background:oklch(0.96 0.03 30);border-radius:0 4px 4px 0;font:500 12.5px/1.5 'IBM Plex Sans',sans-serif;color:#1d1f21">{{ eAlerta }}</div></sc-if>
          <div style="display:flex;flex-wrap:wrap;gap:6px 26px">
            <sc-for list="{{ stubReadout }}" as="r" hint-placeholder-count="4">
              <div style="display:flex;gap:8px;align-items:baseline">
                <span style="font:400 11px 'IBM Plex Sans',sans-serif;color:#5d6166">{{ r.label }}</span>
                <span style="font:600 12.5px 'IBM Plex Mono',monospace">{{ r.val }}</span>
              </div>
            </sc-for>
          </div>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:16px 22px;align-items:center;padding:14px 16px;border-top:1px dashed rgba(29,31,33,.14)">
          <img src="{{ cotasImg }}" width="380" alt="Croqui em planta das cotas E do stub" style="flex:none;max-width:100%;background:#fff;border:1px solid rgba(29,31,33,.1);border-radius:4px">
          <div style="flex:1 1 260px;font:400 12px/1.6 'IBM Plex Sans',sans-serif;color:#3d4146;text-wrap:pretty">
            <div style="font-weight:600;margin-bottom:4px">Cotas E do stub (em planta)</div>
            <div>O stub é inclinado: ao longo da <b>altura vertical H</b>, o pé se desloca na horizontal. <b>E</b> é esse deslocamento em planta, E = H·√(sec² − 1).</div>
            <div><b style="color:oklch(0.5 0.13 155)">E transversal</b>: na direção transversal à linha (ângulo α transversal).</div>
            <div><b style="color:oklch(0.5 0.13 155)">E longitudinal</b>: na direção da linha (ângulo α longitudinal).</div>
            <div><b style="color:oklch(0.5 0.12 245)">E real</b>: na diagonal do pé (ângulo β real) = √(Et² + El²).</div>
            <div style="margin-top:6px;font-family:'IBM Plex Mono',monospace;color:{{ eConfCor }}">{{ eConf }}</div>
          </div>
        </div>
""" + s[j:]

# lógica: cartões, alerta de troca e croqui com os valores
a = s.index("    const cotasImg = 'data:image/svg+xml;charset=utf-8,'")
b = s.index("\n", a)
s = s[:a] + r"""    // croqui em planta com os valores usados no cálculo (escala proporcional a Et e El)
    const cotasImg = (() => {
      const et = sc ? sc.proj_transversal : 1, el = sc ? sc.proj_longitudinal : 1, m = Math.max(et, el, 1), k = 130 / m;
      const x0 = 70, y0 = 80, x1 = x0 + et * k, y1 = y0 + el * k, A = 'oklch(0.5 0.12 245)', V = 'oklch(0.5 0.13 155)', F = 'font-family="IBM Plex Sans,Arial,sans-serif"';
      const n = v => (sc ? f(v, 2) : '—');
      const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 290">'
        + '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="' + A + '"/></marker>'
        + '<marker id="v" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="' + V + '"/></marker></defs>'
        + '<rect x="' + (x0 - 18) + '" y="' + (y0 - 18) + '" width="36" height="36" fill="#f3f2ee" stroke="#1d1f21" stroke-width="1.5"/>'
        + '<text x="' + (x0 - 18) + '" y="' + (y0 - 26) + '" font-size="11" ' + F + ' fill="#1d1f21">pé no nível de referência</text>'
        + '<rect x="' + (x1 - 18) + '" y="' + (y1 - 18) + '" width="36" height="36" fill="none" stroke="#1d1f21" stroke-width="1.5" stroke-dasharray="4 3"/>'
        + '<text x="' + (x1 - 18) + '" y="' + (y1 + 32) + '" font-size="11" ' + F + ' fill="#1d1f21">pé deslocado</text>'
        + '<line x1="' + x0 + '" y1="' + y0 + '" x2="' + x1 + '" y2="' + y1 + '" stroke="' + A + '" stroke-width="2.5" marker-end="url(#a)"/>'
        + '<text x="' + ((x0 + x1) / 2 - 70) + '" y="' + ((y0 + y1) / 2 + 4) + '" font-size="12" font-weight="700" ' + F + ' fill="' + A + '">E real ' + n(sc && sc.proj_real) + '</text>'
        + '<line x1="' + x0 + '" y1="262" x2="' + x1 + '" y2="262" stroke="' + V + '" stroke-width="2" marker-start="url(#v)" marker-end="url(#v)"/>'
        + '<line x1="' + x0 + '" y1="' + (y0 + 20) + '" x2="' + x0 + '" y2="270" stroke="#b5b8bb" stroke-dasharray="3 3"/><line x1="' + x1 + '" y1="' + (y1 + 20) + '" x2="' + x1 + '" y2="270" stroke="#b5b8bb" stroke-dasharray="3 3"/>'
        + '<text x="' + ((x0 + x1) / 2) + '" y="284" text-anchor="middle" font-size="12" font-weight="700" ' + F + ' fill="' + V + '">E transversal ' + n(et) + '</text>'
        + '<line x1="' + (x1 + 70) + '" y1="' + y0 + '" x2="' + (x1 + 70) + '" y2="' + y1 + '" stroke="' + V + '" stroke-width="2" marker-start="url(#v)" marker-end="url(#v)"/>'
        + '<line x1="' + (x0 + 20) + '" y1="' + y0 + '" x2="' + (x1 + 78) + '" y2="' + y0 + '" stroke="#b5b8bb" stroke-dasharray="3 3"/><line x1="' + (x1 + 20) + '" y1="' + y1 + '" x2="' + (x1 + 78) + '" y2="' + y1 + '" stroke="#b5b8bb" stroke-dasharray="3 3"/>'
        + '<text x="' + (x1 + 78) + '" y="' + ((y0 + y1) / 2 + 4) + '" font-size="12" font-weight="700" ' + F + ' fill="' + V + '">E long. ' + n(el) + '</text>'
        + '</svg>';
      return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    })();
    // cartões de E: calculado em destaque; com E digitado, mostra os dois e a diferença
    const eCards = sc ? [['real', 'E real', 'β ' + f(sc.ang_real, 3) + '°', 'oklch(0.5 0.12 245)'], ['transversal', 'E transversal', 'α ' + f(sc.ang_transversal, 3) + '°', 'oklch(0.5 0.13 155)'], ['longitudinal', 'E longitudinal', 'α ' + f(sc.ang_longitudinal, 3) + '°', 'oklch(0.5 0.13 155)']].map(([d, nome, ang, cor]) => {
      const calc = eCalc(d), dig = sc['dig_' + d], usado = sc['proj_' + d], dif = dig ? usado - calc : 0, grande = Math.abs(dif) > Math.max(1, 0.03 * Math.abs(calc));
      return { nome, ang, cor, val: f(usado, 2), origem: dig ? 'digitado · calculado pela secante ' + f(calc, 2) + ' mm' : 'calculado pela secante (H·√(sec² − 1))',
        temDif: dig, dif: (dif >= 0 ? '+' : '') + f(dif, 2) + ' mm em relação ao calculado', difBg: grande ? 'oklch(0.95 0.035 30)' : 'oklch(0.95 0.04 150)', difC: grande ? 'oklch(0.5 0.15 30)' : 'oklch(0.42 0.12 150)' };
    }) : [];
    // E transversal e longitudinal digitados que batem com os calculados trocados: provável inversão
    const eTroca = sc && sc.dig_transversal && sc.dig_longitudinal
      && Math.abs(sc.proj_transversal - eCalc('longitudinal')) + Math.abs(sc.proj_longitudinal - eCalc('transversal')) < Math.abs(sc.proj_transversal - eCalc('transversal')) + Math.abs(sc.proj_longitudinal - eCalc('longitudinal'))
      && Math.abs(eCalc('transversal') - eCalc('longitudinal')) > 1;
    const eAlerta = eTroca ? 'Os E transversal e longitudinal digitados batem melhor com os calculados trocados (digitado transversal ' + f(sc.proj_transversal, 2) + ' ≈ calculado longitudinal ' + f(eCalc('longitudinal'), 2) + '). Confira se os campos ou as secantes α transversal e α longitudinal não estão invertidos.' : '';""" + s[b:]
troca("""      cotasImg, eConf, eConfCor:""", """      cotasImg, eCards, eAlerta, eTemAlerta: !!eAlerta, eConf, eConfCor:""")
# a linha de leitura fica só com β, inclinação, e1 e e2 (os E viraram cartões)
troca("""{ label: 'E real', val: eTxt('real') }, { label: 'E transversal', val: eTxt('transversal') }, { label: 'E longitudinal', val: eTxt('longitudinal') }, """, "")

# ====================================================================== 2. cargas como na 2.0
ini = s.index('      <section style="background:#fffefb;border:1px solid rgba(29,31,33,.1);border-radius:6px">\n        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08)">\n          <span style="font:600 13px \'IBM Plex Sans\',sans-serif">Importar cargas')
k1 = s.index('<sc-if value="{{ impAtivo }}">', ini)
k2 = s.index('        </sc-if>\n      </section>', k1) + len('        </sc-if>')
conferencia = s[k1:k2]
g1 = s.index('      <sc-for list="{{ cargaGrupos }}" as="cgp"', k2)
FIM_GRUPOS = chr(10) + ' ' * 6 + '</sc-for>'
g2 = s.index(FIM_GRUPOS, g1) + len(FIM_GRUPOS)
grupos = s[g1:g2]
# dentro do cartão único: cada grupo vira um bloco (sem o rótulo do sistema, que agora fica no topo)
grupos = grupos.replace('<section style="background:#fffefb;border:1px solid rgba(29,31,33,.1);border-radius:6px;overflow:hidden">',
                        '<div style="border-top:1px solid rgba(29,31,33,.1)">').replace('      </section>\n      </sc-for>', '      </div>\n      </sc-for>')
grupos = re.sub(r'<span style="font:600 10\.5px \'IBM Plex Mono\',monospace;letter-spacing:\.08em;color:oklch\(0\.48 0\.12 245\)">\{\{ cgp\.sis \}\}</span>', '', grupos)
assert grupos.count('<div style="border-top') == 1 and grupos.count('</div>\n      </sc-for>') == 1
CARTAO = f"""      <section style="background:#fffefb;border:1px solid rgba(29,31,33,.1);border-radius:6px;overflow:hidden">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08)">
          <span style="font:600 13px 'IBM Plex Sans',sans-serif">Cargas na fundação <span style="font:400 11px 'IBM Plex Mono',monospace;color:#8a8e93">kgf</span></span>
          <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">
            <div style="display:flex;border:1px solid rgba(29,31,33,.18);border-radius:5px;overflow:hidden">
              <sc-for list="{{{{ sisCargaOpts }}}}" as="so"><button sc-camel-on-click="{{{{ so.onClick }}}}" style="border:0;padding:6px 14px;background:{{{{ so.bg }}}};color:{{{{ so.c }}}};font:500 12px 'IBM Plex Sans',sans-serif">{{{{ so.t }}}}</button></sc-for>
            </div>
            <button sc-camel-on-click="{{{{ impModelo }}}}" style="{BOTAO}">Baixar modelo</button>
            <button sc-camel-on-click="{{{{ cargasExportar }}}}" style="{BOTAO}">Exportar CSV</button>
            <label style="{BOTAO};background:#1f2326;color:#fff;border-color:#1f2326;cursor:pointer">Importar CSV<input type="file" accept=".csv,.txt" sc-camel-on-change="{{{{ impArquivo }}}}" style="display:none"></label>
          </div>
        </div>
        <div style="padding:8px 16px;font:400 11.5px/1.5 'IBM Plex Sans',sans-serif;color:#5d6166;background:#f7f6f2">Cada arquivo importado é de vento (1,3) ou sem vento (1,0) e soma às hipóteses existentes; as de mesmo nome são atualizadas. O tipo de carga define o fator da tensão de borda na compressão da sapata. Extensão e Pé nivelado são só identificação.</div>
        {conferencia}
{grupos}
      </section>"""
s = s[:ini] + CARTAO + s[g2:]

# só o sistema escolhido aparece; os rótulos do sistema saem dos títulos
troca("""    const cargaGrupos = [['ort', 'compressao', 'OBLÍQUAS', 'Cargas máximas de compressão'], ['ort', 'tracao', 'OBLÍQUAS', 'Cargas máximas de tração'], ['ret', 'compressao', 'RETANGULARES', 'Cargas máximas de compressão'], ['ret', 'tracao', 'RETANGULARES', 'Cargas máximas de tração']].map(""",
      """    const sisCarga = s.sisCarga === 'ret' ? 'ret' : 'ort';
    const cargaGrupos = [[sisCarga, 'compressao', '', 'Compressão'], [sisCarga, 'tracao', '', 'Tração']].map(""")
troca("""      impModelo: () => this.cargasModelo(),""",
      """      sisCargaOpts: [['ort', 'Oblíquas'], ['ret', 'Retangulares']].map(([k, t]) => Object.assign({ t, onClick: () => this.setState({ sisCarga: k }) }, this.chip(sisCarga === k))),
      cargasExportar: () => this.cargasExportar(sisCarga),
      impModelo: () => this.cargasModelo(),""")

# exportar CSV (mesmas colunas da importação + o tipo de carga de cada hipótese)
troca("""  cargasLer(e) {""", r"""  cargasExportar(sis) {
    const T = this.torre(), C = (T.cargas && T.cargas[sis]) || { compressao: [], tracao: [] };
    const q = x => { const t = String(x == null ? '' : x); return /[;"\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; };
    const nume = x => String(x == null ? '' : x).replace('.', ',');
    const linhas = ['Unidade;kgf', 'Sistema;' + (sis === 'ret' ? 'Retangulares' : 'Oblíquas'), 'Torre;Hipótese;Tipo;V;T;L;Carga;Extensão;Pé nivelado'];
    for (const [lado, nome] of [['compressao', 'Compressão'], ['tracao', 'Tração']]) {
      for (const h of C[lado]) linhas.push([T.nome, h.hipotese, nome, nume(h.vertical_kgf), nume(h.transversal_kgf), nume(h.longitudinal_kgf),
        h.tipo_carga === 'construcao' ? 'Sem vento' : h.tipo_carga === 'vento' ? 'Vento' : '', h.extensao || '', h.pe_nivelado || ''].map(q).join(';'));
    }
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob(['﻿' + linhas.join('\n') + '\n'], { type: 'text/csv;charset=utf-8' }));
    a.download = 'cargas_' + T.nome + '_' + (sis === 'ret' ? 'retangulares' : 'obliquas') + '.csv'; document.body.appendChild(a); a.click(); a.remove();
  }
  cargasLer(e) {""")
# importação: lê "Sistema" e a coluna "Carga" (vento/sem vento por hipótese) quando existirem
troca("""      this.setState({ imp: Object.assign({ arquivo: arq.name, tipo: '', sis: 'ort' }, this.cargasInterpretar(txt.replace(/^﻿/, ''))) });""",
      """      const r = this.cargasInterpretar(txt.replace(/^\\ufeff/, ''));
      this.setState(st => ({ imp: Object.assign({ arquivo: arq.name, tipo: '' }, r, { sis: r.sis || (st.sisCarga === 'ret' ? 'ret' : 'ort') }) }));""")
troca("""      if (!cab && sem(c[0]) === 'unidade') {""", """      if (!cab && sem(c[0]) === 'sistema') { const v = sem(c[1]); sis = v.startsWith('ret') ? 'ret' : (v.startsWith('obl') || v.startsWith('ort')) ? 'ort' : ''; return; }
      if (!cab && sem(c[0]) === 'unidade') {""")
troca("""    let unidade = '', cab = null; const out = [], problemas = [];""", """    let unidade = '', cab = null, sis = ''; const out = [], problemas = [];""")
troca("""      out.push({ torre, hip, lado, v, t, l: lv, extensao: ext || '', pe_nivelado: pe || '' });""",
      """      const cg = cab.indexOf('carga') >= 0 ? sem(col('carga')) : '', tipo_carga = cg.startsWith('sem') || cg.startsWith('constr') ? 'construcao' : cg.startsWith('vento') ? 'vento' : '';
      out.push({ torre, hip, lado, v, t, l: lv, extensao: ext || '', pe_nivelado: pe || '', tipo_carga });""")
troca("""    return { linhas: out, problemas, unidade };""", """    return { linhas: out, problemas, unidade, sis };""")
troca("""    if (!imp || !imp.tipo || !UNID[imp.unidade] || !imp.linhas.length) return;""",
      """    if (!imp || !UNID[imp.unidade] || !imp.linhas.length || (!imp.tipo && imp.linhas.some(x => !x.tipo_carga))) return;""")
troca("""        const novo = { hipotese: x.hip, vertical_kgf: r(x.v), transversal_kgf: r(x.t), longitudinal_kgf: r(x.l), tipo_carga: imp.tipo,""",
      """        const novo = { hipotese: x.hip, vertical_kgf: r(x.v), transversal_kgf: r(x.t), longitudinal_kgf: r(x.l), tipo_carga: x.tipo_carga || imp.tipo,""")
troca("""    const impAviso = !imp ? '' : !imp.tipo ? 'Escolha se o arquivo é de vento ou sem vento.'""",
      """    const impAviso = !imp ? '' : (!imp.tipo && imp.linhas.some(x => !x.tipo_carga)) ? 'Escolha se o arquivo é de vento ou sem vento.'""")
troca("""      return { torres, imp: null, torreId:""", """      return { torres, imp: null, sisCarga: imp.sis, torreId:""")
# a conferência e o projeto salvo não guardam o sistema visível
troca("const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, ...rest } = this.state;",
      "const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, sisCarga, ...rest } = this.state;")

P.write_text(s, encoding="utf-8")
print("ok")
