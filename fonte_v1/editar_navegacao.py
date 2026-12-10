"""Edição única (10/12/2026): Dimensionamento em três telas, como pediu a engenheira.
1. Início: só os cartões das fundações (conforme o tipo de estrutura), no meio da tela.
2. Fundação escolhida (ex.: Sapata): geometria (digitada; a dimensão ótima entra na próxima etapa) e os autores de
   cada esforço, com o autor do relatório em destaque; demais resultados em abas abaixo. Sai o resumo de materiais.
3. Autor escolhido: o cálculo detalhado, com a opção de usá-lo no relatório.
"""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


TXT = "font:400 12.5px/1.5 'IBM Plex Sans',sans-serif;color:#5d6166"

# ====================================================================== 1. início: cartões no meio da tela
ini = s.index('    <div style="display:flex;flex-wrap:wrap;gap:8px">\n      <sc-for list="{{ tiposAtivos }}"')
fim = s.index("    </div>\n", s.index('<sc-for list="{{ tiposPendentes }}"', ini)) + len("    </div>\n")
s = s[:ini] + """    <sc-if value="{{ nivTipos }}">
    <div style="display:flex;flex-direction:column;align-items:center;gap:18px;padding:40px 0 20px">
      <div style="text-align:center;display:flex;flex-direction:column;gap:6px">
        <span style="font:600 18px 'IBM Plex Sans',sans-serif">Qual fundação você quer dimensionar?</span>
        <span style=\"""" + TXT + """\">{{ nivTiposSub }}</span>
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,260px));gap:14px;justify-content:center;width:100%;max-width:1100px">
        <sc-for list="{{ tiposAtivos }}" as="tp" hint-placeholder-count="3">
          <button sc-camel-on-click="{{ tp.onClick }}" style="display:flex;flex-direction:column;align-items:flex-start;gap:6px;padding:22px 20px;border-radius:8px;background:#fffefb;color:#1d1f21;border:1px solid rgba(29,31,33,.18);text-align:left;cursor:pointer;min-height:120px" style-hover="border-color:#1f2326;background:#fff">
            <span style="font:600 16px/1.3 'IBM Plex Sans',sans-serif">{{ tp.t }}</span>
            <span style="font:400 11px/1.3 'IBM Plex Mono',monospace;color:#5d6166">{{ tp.s }}</span>
            <span style="margin-top:auto;font:600 12px 'IBM Plex Sans',sans-serif;color:oklch(0.48 0.12 245)">Dimensionar →</span>
          </button>
        </sc-for>
        <sc-for list="{{ tiposPendentes }}" as="tp" hint-placeholder-count="2">
          <div title="Código ainda não integrado" style="display:flex;flex-direction:column;gap:6px;padding:22px 20px;border-radius:8px;border:1px dashed rgba(29,31,33,.22);color:#7a7e83;min-height:120px">
            <span style="font:500 15px/1.3 'IBM Plex Sans',sans-serif">{{ tp.t }}</span>
            <span style="font:400 11px/1.3 'IBM Plex Mono',monospace">aguardando código</span>
          </div>
        </sc-for>
      </div>
    </div>
    </sc-if>

    <sc-if value="{{ nivFund }}">
    <div style="display:flex;align-items:center;gap:8px;font:500 12.5px 'IBM Plex Sans',sans-serif">
      <button sc-camel-on-click="{{ irTipos }}" style="border:0;background:transparent;color:oklch(0.48 0.12 245);font:600 12.5px 'IBM Plex Sans',sans-serif;padding:0">← Dimensionamento</button>
      <span style="color:#8a8e93">›</span><span style="font-weight:600">{{ fundNome }}</span>
    </div>
""" + s[fim:]

# fecha o nível 2 e abre o nível 3 (cálculo detalhado do autor), antes do fim da aba
CALC = """    </sc-if>

    <sc-if value="{{ nivAutor }}">
    <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font:500 12.5px 'IBM Plex Sans',sans-serif">
      <button sc-camel-on-click="{{ irTipos }}" style="border:0;background:transparent;color:oklch(0.48 0.12 245);font:600 12.5px 'IBM Plex Sans',sans-serif;padding:0">← Dimensionamento</button>
      <span style="color:#8a8e93">›</span><button sc-camel-on-click="{{ irFund }}" style="border:0;background:transparent;color:oklch(0.48 0.12 245);font:600 12.5px 'IBM Plex Sans',sans-serif;padding:0">{{ fundNome }}</button>
      <span style="color:#8a8e93">›</span><span style="font-weight:600">{{ calc.autorNome }}</span>
    </div>
    <sc-if value="{{ temCalc }}">
    <div style="display:flex;flex-direction:column;gap:14px;max-width:1100px">
      <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><span style="font:500 11px 'IBM Plex Mono',monospace;color:#5d6166;letter-spacing:.06em;margin-right:4px">SOLO</span><sc-for list="{{ soloChips }}" as="c"><button sc-camel-on-click="{{ c.onClick }}" style="height:30px;min-width:40px;padding:0 10px;border-radius:4px;border:1px solid {{ c.bd }};background:{{ c.bg }};color:{{ c.c }};font:600 12.5px 'IBM Plex Mono',monospace">{{ c.t }}</button></sc-for></div>
      <section style="background:#fffefb;border:1px solid rgba(29,31,33,.1);border-radius:6px;overflow:hidden">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08)">
          <span style="font:600 14px 'IBM Plex Sans',sans-serif">{{ calc.titulo }}</span>
          <sc-if value="{{ calc.podeRel }}"><button sc-camel-on-click="{{ calc.onRel }}" style="height:30px;padding:0 14px;border:1px solid rgba(29,31,33,.18);border-radius:4px;background:{{ calc.relBg }};color:{{ calc.relC }};font:500 12px 'IBM Plex Sans',sans-serif">{{ calc.relT }}</button></sc-if>
        </div>
        <div style="padding:12px 16px;display:flex;flex-direction:column;gap:6px;background:#f7f6f2">
          <span style="font:500 11px 'IBM Plex Sans',sans-serif;color:#5d6166">Expressões</span>
          <sc-for list="{{ calc.formulas }}" as="fm"><div style="font:500 12.5px/1.6 'IBM Plex Mono',monospace;color:#1d1f21">{{ fm.t }}</div></sc-for>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:8px 28px;padding:12px 16px;border-top:1px solid rgba(29,31,33,.08)">
          <sc-for list="{{ calc.params }}" as="pm"><div style="display:flex;gap:8px;align-items:baseline"><span style="font:500 11px 'IBM Plex Sans',sans-serif;color:#5d6166">{{ pm.l }}</span><span style="font:600 13px 'IBM Plex Mono',monospace">{{ pm.v }}</span></div></sc-for>
        </div>
        <sc-if value="{{ calc.temTab }}">
        <div style="overflow-x:auto;border-top:1px solid rgba(29,31,33,.08)"><div style="min-width:560px">
          <div style="display:grid;grid-template-columns:{{ calc.cols }};gap:8px;padding:8px 16px;background:#efede7;font:600 11px 'IBM Plex Sans',sans-serif;color:#4a4e53"><sc-for list="{{ calc.head }}" as="h"><span>{{ h.t }}</span></sc-for></div>
          <sc-for list="{{ calc.rows }}" as="rw"><div style="display:grid;grid-template-columns:{{ calc.cols }};gap:8px;padding:6px 16px;border-bottom:1px solid rgba(29,31,33,.06);font:400 12.5px 'IBM Plex Mono',monospace"><sc-for list="{{ rw.cells }}" as="cl"><span>{{ cl.t }}</span></sc-for></div></sc-for>
        </div></div>
        </sc-if>
      </section>
    </div>
    </sc-if>
    </sc-if>
"""
troca("""    </div>
  </div>
  </sc-if>

  <sc-if value="{{ isCmp }}">""", """    </div>
""" + CALC + """  </div>
  </sc-if>

  <sc-if value="{{ isCmp }}">""")

# ====================================================================== 2. tela da fundação
# sem o resumo de materiais (fica na aba Materiais)
i = s.rindex("        <section", 0, s.index("Materiais e coeficientes</span>"))
assert "Materiais e coeficientes" in s[i:i + 600] and i > s.index('<sc-if value="{{ nivFund }}">')
j = s.index("        </section>\n", i) + len("        </section>\n")
s = s[:i] + s[j:]
# geometria: digitada pelo engenheiro; a dimensão ótima entra na próxima etapa
troca("""<div style="padding:11px 14px;border-bottom:1px solid rgba(29,31,33,.08);font:600 13px 'IBM Plex Sans',sans-serif">Geometria por solo <span style="font:400 11px 'IBM Plex Mono',monospace;color:#8a8e93">{{ geoUnid }}</span></div>""",
      """<div style="padding:11px 14px;border-bottom:1px solid rgba(29,31,33,.08);font:600 13px 'IBM Plex Sans',sans-serif;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px"><span>Geometria por solo <span style="font:400 11px 'IBM Plex Mono',monospace;color:#8a8e93">{{ geoUnid }}</span></span><button disabled title="Busca automática da menor geometria que atende: próxima etapa" style="height:26px;padding:0 10px;border:1px dashed rgba(29,31,33,.25);border-radius:4px;background:transparent;color:#8a8e93;font:500 11.5px 'IBM Plex Sans',sans-serif">Calcular dimensão ótima · em breve</button></div>
          <div style="padding:8px 14px 0;font:400 11.5px/1.5 'IBM Plex Sans',sans-serif;color:#5d6166">Geometria escolhida pelo engenheiro. Quando a dimensão ótima estiver pronta, o programa sugere a menor geometria que atende e você pode aceitá-la ou alterar.</div>""")

# ====================================================================== lógica
troca("onClick: () => this.setState({ fundTipo: k, runAtivo: null }), bg: on ?", "onClick: () => this.setState({ fundTipo: k, runAtivo: null, dimNivel: 'fundacao', aba: 'autores' }), bg: on ?")
troca("const abaIds = [['resumo', 'Resumo'], ['autores', 'Autores'], ['calc', 'Cálculo detalhado'], ['verif', 'Verificações'],",
      "const abaIds = [['autores', 'Autores'], ['resumo', 'Resumo'], ['verif', 'Verificações'],")
troca("    if (aba !== 'autores' && aba !== 'calc') return { autGrupos: [], calc: null, temCalc: false, semCalc: true };",
      "    if (aba !== 'autores' && aba !== 'calc' && this.state.dimNivel !== 'autor') return { autGrupos: [], calc: null, temCalc: false, semCalc: true };")
troca("        onVer: () => { if (a.ok) this.setState({ autorDet: { esf: e.id, autor: a.id }, aba: 'calc' }); } };",
      "        onVer: () => { if (a.ok) this.setState({ autorDet: { esf: e.id, autor: a.id }, dimNivel: 'autor' }); } };")
troca("""    const calc = d ? { titulo: e.nome + ' · ' + a.nome + ' · solo ' + solo,""",
      """    const relA = this.autorRel(ft, e.id) === a.id, podeRel = a.pend !== 'informativo' && !(a.valor && (a.valor(r) || {}).st === 'NA');
    const calc = d ? { titulo: e.nome + ' · ' + a.nome + ' · solo ' + solo, autorNome: e.nome + ' · ' + a.nome, podeRel,
      relT: relA ? 'No relatório' : 'Usar no relatório', relBg: relA ? '#1f2326' : '#fff', relC: relA ? '#fff' : '#1d1f21',
      onRel: () => { if (podeRel) this.updFund(['autoresRel', ft, e.id], a.id); },""")
troca("""      tiposPendentes: (T.tipoEstrutura === 'estaiada'""", """      nivTipos: (s.dimNivel || 'tipos') === 'tipos', nivFund: s.dimNivel === 'fundacao', nivAutor: s.dimNivel === 'autor',
      nivTiposSub: T.tipoEstrutura === 'estaiada' ? 'Estrutura estaiada · ' + T.nome + ': fundações de mastro e estai (ainda sem código)' : 'Estrutura autoportante · ' + T.nome + ' · clique na fundação para ver os autores e dimensionar',
      fundNome: this.MOTORES[this.ft()].nome,
      irTipos: () => this.setState({ dimNivel: 'tipos' }), irFund: () => this.setState({ dimNivel: 'fundacao', aba: 'autores' }),
      tiposPendentes: (T.tipoEstrutura === 'estaiada'""")
# título da aba conforme a tela
troca("fundacoes: ['Dimensionamento · ' + this.MOTORES[this.ft()].nome,", "fundacoes: [(s.dimNivel || 'tipos') === 'tipos' ? 'Dimensionamento' : 'Dimensionamento · ' + this.MOTORES[this.ft()].nome,")
troca("const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, sisCarga, autorDet, ...rest } = this.state;",
      "const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, sisCarga, autorDet, dimNivel, ...rest } = this.state;")
P.write_text(s, encoding="utf-8")
print("parte 1 ok")
