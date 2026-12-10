"""Edição única (10/12/2026): rochas da tipificação (Tabela 4.3 — material de fundação), com parâmetros próprios.
Ainda não entram em nenhum cálculo (serão usados pelo bloco ancorado e pelo tirante)."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


CEL = "height:28px;padding:0 8px;border:1px solid rgba(29,31,33,.14);border-radius:4px;background:#fff;font:400 12.5px 'IBM Plex Mono',monospace;width:100%;min-width:0"
GRID = "grid-template-columns:70px minmax(220px,2.2fr) repeat(5,minmax(90px,1fr)) 40px"
UN = "font-weight:400"
SECAO = f"""    <section style="background:#fffefb;border:1px solid rgba(29,31,33,.1);border-radius:6px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08)">
        <span style="font:600 13px 'IBM Plex Sans',sans-serif">Rochas da tipificação <span style="font:400 11px 'IBM Plex Sans',sans-serif;color:#8a8e93">· {{{{ tipAtualNome }}}} · características físicas e de resistência (material de fundação)</span></span>
        <button sc-camel-on-click="{{{{ addRocha }}}}" style="border:1px solid rgba(29,31,33,.16);background:#fff;border-radius:4px;padding:4px 10px;white-space:nowrap;font:500 12px 'IBM Plex Sans',sans-serif">+ Rocha</button>
      </div>
      <div style="overflow-x:auto"><div style="min-width:900px">
        <div style="display:grid;{GRID};gap:8px;padding:8px 16px;background:#efede7;font:600 11px/1.3 'IBM Plex Sans',sans-serif;color:#4a4e53;align-items:end">
          <span>Categoria</span><span>Descrição</span><span style="text-align:right">γt <span style="{UN}">kgf/m³</span></span><span style="text-align:right">σr compressão <span style="{UN}">kgf/cm²</span></span><span style="text-align:right">τar aderência nata/rocha <span style="{UN}">kgf/m²</span></span><span style="text-align:right">τbr cisalhamento <span style="{UN}">kgf/m²</span></span><span style="text-align:right">Φ arrancamento <span style="{UN}">°</span></span><span></span>
        </div>
        <sc-for list="{{{{ rochaRows }}}}" as="r">
          <div style="display:grid;{GRID};gap:8px;padding:5px 16px;align-items:center;border-bottom:1px solid rgba(29,31,33,.06)">
            <input value="{{{{ r.nome }}}}" sc-camel-on-change="{{{{ r.onNome }}}}" style="{CEL};font-weight:600">
            <input value="{{{{ r.desc }}}}" sc-camel-on-change="{{{{ r.onDesc }}}}" placeholder="ex.: rocha medianamente alterada, RQD …, fraturada" style="{CEL};font-family:'IBM Plex Sans',sans-serif">
            <input inputmode="decimal" value="{{{{ r.gt }}}}" sc-camel-on-change="{{{{ r.onGt }}}}" style="{CEL};text-align:right">
            <input inputmode="decimal" value="{{{{ r.sr }}}}" sc-camel-on-change="{{{{ r.onSr }}}}" style="{CEL};text-align:right">
            <input inputmode="decimal" value="{{{{ r.tar }}}}" sc-camel-on-change="{{{{ r.onTar }}}}" style="{CEL};text-align:right">
            <input inputmode="decimal" value="{{{{ r.tbr }}}}" sc-camel-on-change="{{{{ r.onTbr }}}}" style="{CEL};text-align:right">
            <input inputmode="decimal" value="{{{{ r.phi }}}}" sc-camel-on-change="{{{{ r.onPhi }}}}" style="{CEL};text-align:right">
            <button sc-camel-on-click="{{{{ r.onDel }}}}" style="border:0;background:transparent;color:#8a8e93;font:500 16px/1 'IBM Plex Sans',sans-serif" style-hover="color:oklch(0.5 0.15 30)">×</button>
          </div>
        </sc-for>
        <sc-if value="{{{{ semRocha }}}}"><div style="padding:12px 16px;font:400 12px 'IBM Plex Sans',sans-serif;color:#8a8e93">Nenhuma rocha nesta tipificação. Use “+ Rocha” quando a fundação apoiar em rocha (bloco ancorado, tirante).</div></sc-if>
      </div></div>
    </section>
"""

# a seção de rochas entra logo depois da tabela de solos (antes da nota sobre a ordem dos solos)
troca("""      </div></div>
    </section>
    <p style="margin:0;font:400 12px/1.5 'IBM Plex Sans',sans-serif;color:#5d6166;text-wrap:pretty">A ordem importa:""",
      """      </div></div>
    </section>
""" + SECAO + """    <p style="margin:0;font:400 12px/1.5 'IBM Plex Sans',sans-serif;color:#5d6166;text-wrap:pretty">A ordem importa:""")

troca("""    // fundações — entradas
    const M = s.mat,""", """    // rochas da tipificação (parâmetros próprios; ainda sem cálculo)
    const rochaRows = (tipE.rochas || []).map((ro, j) => {
      const p = ['tipificacoes', teI, 'rochas', j], set = k => e => this.upd(p.concat([k]), e.target.value), v = x => (x == null ? '' : String(x));
      return { nome: v(ro.nome), desc: v(ro.descricao), gt: v(ro.gamma_t_kgf_m3), sr: v(ro.sigma_r_kgf_cm2), tar: v(ro.tau_ar_kgf_m2), tbr: v(ro.tau_br_kgf_m2), phi: v(ro.phi_arranc_graus),
        onNome: set('nome'), onDesc: set('descricao'), onGt: set('gamma_t_kgf_m3'), onSr: set('sigma_r_kgf_cm2'), onTar: set('tau_ar_kgf_m2'), onTbr: set('tau_br_kgf_m2'), onPhi: set('phi_arranc_graus'),
        onDel: () => this.setState(st => this.setIn(st, ['tipificacoes', teI, 'rochas'], (st.tipificacoes[teI].rochas || []).filter((_, k) => k !== j))) };
    });

    // fundações — entradas
    const M = s.mat,""")
troca("""      soloRows, addSolo:""", """      rochaRows, semRocha: rochaRows.length === 0,
      addRocha: () => this.setState(st => this.setIn(st, ['tipificacoes', teI, 'rochas'], (st.tipificacoes[teI].rochas || []).concat([{ nome: 'R' + ((st.tipificacoes[teI].rochas || []).length + 1), descricao: '', gamma_t_kgf_m3: '', sigma_r_kgf_cm2: '', tau_ar_kgf_m2: '', tau_br_kgf_m2: '', phi_arranc_graus: '' }]))),
      soloRows, addSolo:""")

P.write_text(s, encoding="utf-8")
print("ok")
