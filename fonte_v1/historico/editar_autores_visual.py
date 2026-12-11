"""Edição única (10/12/2026): tela da fundação mais visual e com menos texto.
- Autores: um cartão por esforço, com o FS do autor do relatório em destaque e os demais autores em etiquetas
  (clicar abre o cálculo detalhado, onde também se escolhe o autor do relatório).
- Sem os parágrafos explicativos da geometria e dos autores; erros dos solos sem o prefixo técnico.
- Modelo de cargas (CSV) com a coluna Carga (Vento / Sem vento).
"""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


CHIPS = """<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><span style="font:500 11px 'JetBrains Mono',monospace;color:var(--ax-texto2);letter-spacing:.06em;margin-right:4px">SOLO</span><sc-for list="{{ soloChips }}" as="c"><button sc-camel-on-click="{{ c.onClick }}" style="height:32px;min-width:44px;padding:0 12px;border-radius:8px;border:1px solid {{ c.bd }};background:{{ c.bg }};color:{{ c.c }};font:600 13px 'JetBrains Mono',monospace">{{ c.t }}</button></sc-for></div>"""
NOVO = """<sc-if value="{{ abaAutores }}">
            <div style="display:flex;flex-direction:column;gap:14px">
              """ + CHIPS + """
              <sc-if value="{{ semSolosOk }}"><div style="padding:14px 16px;border:1px dashed var(--ax-borda-forte);border-radius:12px;font:500 13px 'Inter',sans-serif;color:var(--ax-texto2)">Nenhum solo foi calculado — veja os erros acima.</div></sc-if>
              <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px">
                <sc-for list="{{ autGrupos }}" as="g">
                  <section style="background:var(--ax-card);border:1px solid var(--ax-borda);border-left:4px solid {{ g.cor }};border-radius:12px;padding:14px 16px;display:flex;flex-direction:column;gap:10px">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px">
                      <div style="display:flex;flex-direction:column;gap:2px">
                        <span style="font:600 14px 'Inter',sans-serif;color:var(--ax-texto)">{{ g.nome }}</span>
                        <span style="font:400 12px 'Inter',sans-serif;color:var(--ax-texto2)">{{ g.relNome }}</span>
                      </div>
                      <div style="display:flex;flex-direction:column;align-items:flex-end;gap:4px">
                        <span style="font:600 24px/1 'JetBrains Mono',monospace;color:{{ g.cor }}">{{ g.relFs }}</span>
                        <span style="padding:2px 10px;border-radius:9999px;background:{{ g.badgeBg }};color:{{ g.cor }};font:600 11px 'Inter',sans-serif">{{ g.relSt }}</span>
                      </div>
                    </div>
                    <sc-if value="{{ g.temInfo }}"><span style="font:400 11.5px 'JetBrains Mono',monospace;color:var(--ax-texto2)">{{ g.relInfo }}</span></sc-if>
                    <div style="display:flex;flex-wrap:wrap;gap:6px">
                      <sc-for list="{{ g.autores }}" as="a">
                        <button sc-camel-on-click="{{ a.onVer }}" title="{{ a.dica }}" style="display:flex;align-items:center;gap:6px;height:28px;padding:0 10px;border-radius:9999px;border:1px {{ a.pillBorda }} {{ a.pillBd }};background:{{ a.pillBg }};color:{{ a.pillC }};font:500 12px 'Inter',sans-serif;cursor:{{ a.cursor }}">{{ a.nome }}<span style="font:600 11.5px 'JetBrains Mono',monospace;color:{{ a.stC }}">{{ a.fsCurto }}</span></button>
                      </sc-for>
                    </div>
                  </section>
                </sc-for>
              </div>
            </div>
          </sc-if>

          """
a = s.index('<sc-if value="{{ abaAutores }}">')
b = s.index('<sc-if value="{{ abaCalc }}">')
s = s[:a] + NOVO + s[b:]

# lógica: resumo do autor do relatório por esforço e etiquetas dos autores
troca("""    return { autGrupos, calc, temCalc: !!calc, semCalc: !calc };""", """    // visual: cartão por esforço com o autor do relatório em destaque; demais autores em etiquetas
    const VERDE = 'var(--ax-sucesso)', VERM = 'var(--ax-erro)', CINZA = 'var(--ax-texto3)';
    autGrupos.forEach(g => {
      const rel = g.autores.find(x => x.relT === 'No relatório') || g.autores.find(x => x.ok) || g.autores[0];
      const atende = rel && /^atende/.test(rel.st), naoAt = rel && /^não atende/.test(rel.st);
      g.cor = atende ? VERDE : naoAt ? VERM : CINZA;
      g.badgeBg = atende ? 'var(--ax-sucesso-suave)' : naoAt ? 'var(--ax-erro-suave)' : 'var(--ax-cab)';
      g.relNome = rel ? 'no relatório: ' + rel.nome + (rel.hip ? ' · hipótese ' + rel.hip : '') : '';
      g.relFs = rel && rel.fs !== '—' ? 'FS ' + rel.fs : '—';
      g.relSt = atende ? 'atende' : naoAt ? 'não atende' : 'sem resultado';
      const extra = rel ? rel.st.replace(/^(não atende|atende)( · )?/, '').replace(/ · método novo, validar$/, '') : '';
      g.relInfo = extra; g.temInfo = !!extra;
      g.autores.forEach(x => {
        const ehRel = x === rel;
        x.fsCurto = x.ok && x.fs !== '—' ? x.fs : '';
        x.pillBorda = x.ok ? 'solid' : 'dashed';
        x.pillBd = ehRel ? 'var(--ax-primaria)' : x.ok ? 'var(--ax-borda-forte)' : 'var(--ax-borda)';
        x.pillBg = ehRel ? 'var(--ax-primaria-suave)' : 'transparent';
        x.pillC = x.ok ? 'var(--ax-texto)' : CINZA;
        x.cursor = x.ok ? 'pointer' : 'default';
        x.dica = x.ok ? x.st + ' — clique para ver o cálculo' : x.st;
      });
    });
    return { autGrupos, calc, temCalc: !!calc, semCalc: !calc };""")
troca("""        abaAutores: aba === 'autores', abaCalc: aba === 'calc', ...this.autoresVals(run, soloVis, aba),""",
      """        abaAutores: aba === 'autores', abaCalc: aba === 'calc', semSolosOk: solosOk.length === 0, ...this.autoresVals(run, soloVis, aba),""")

# menos texto: tira o parágrafo da geometria (a dica fica no botão) e o prefixo técnico dos erros
i = s.index("Geometria escolhida pelo engenheiro.")
a0 = s.rindex("<div ", 0, i); b0 = s.index("</div>", i) + len("</div>")
s = s[:a0] + s[b0:]
troca("""errosSolo: Object.keys(run.res.erros || {}).map(k => 'Solo ' + k + ' — ' + run.res.erros[k]),""",
      """errosSolo: Object.keys(run.res.erros || {}).map(k => 'Solo ' + k + ': ' + String(run.res.erros[k]).replace(/^[A-Za-z]*Error: /, '')),""")

# modelo de cargas com a coluna Carga (Vento / Sem vento)
troca(r"""    const csv = 'Unidade;kgf\nTorre;Hipótese;Tipo;V;T;L;Extensão;Pé nivelado\n' + this.torre().nome + ';1;Compressão;20500;1800;2740;+3;A\n' + this.torre().nome + ';1T;Tração;16170;2730;960;+3;A\n';""",
      r"""    const n = this.torre().nome;
    const csv = 'Unidade;kgf\nSistema;Oblíquas\nTorre;Hipótese;Tipo;V;T;L;Carga;Extensão;Pé nivelado\n'
      + n + ';1;Compressão;20500;1800;2740;Vento;+3;A\n' + n + ';A1;Compressão;15200;600;900;Sem vento;+3;A\n' + n + ';1T;Tração;16170;2730;960;Vento;+3;A\n';""")

P.write_text(s, encoding="utf-8")
print("ok")
