"""Edição única (10/12/2026): croqui em planta das cotas E do stub (E real, E transversal, E longitudinal), conforme o
desenho de locação enviado pela engenheira, e a conferência E real = √(Et² + El²)."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


AZUL = "oklch(0.5 0.12 245)"
VERDE = "oklch(0.5 0.13 155)"
SVG = f"""<svg viewBox="0 0 360 250" width="340" style="flex:none;background:#fff;border:1px solid rgba(29,31,33,.1);border-radius:4px">
            <defs><marker id="sa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{AZUL}"/></marker></defs>
            <line x1="20" y1="30" x2="340" y2="30" stroke="#8a8e93" stroke-dasharray="5 4"/><line x1="300" y1="10" x2="300" y2="240" stroke="#8a8e93" stroke-dasharray="5 4"/>
            <text x="22" y="22" font-size="10" fill="#5d6166" font-family="IBM Plex Sans,sans-serif">eixo da torre (marco central fora do croqui)</text>
            <rect x="60" y="70" width="40" height="40" fill="none" stroke="#1d1f21" stroke-width="1.5"/>
            <text x="62" y="64" font-size="10" fill="#1d1f21" font-family="IBM Plex Sans,sans-serif">pé no nível de referência</text>
            <rect x="130" y="140" width="40" height="40" fill="none" stroke="#1d1f21" stroke-width="1.5" stroke-dasharray="4 3"/>
            <text x="132" y="196" font-size="10" fill="#1d1f21" font-family="IBM Plex Sans,sans-serif">pé deslocado pela inclinação do stub</text>
            <line x1="80" y1="90" x2="150" y2="160" stroke="{AZUL}" stroke-width="2" marker-end="url(#sa)"/>
            <text x="92" y="140" font-size="11" font-weight="600" fill="{AZUL}" font-family="IBM Plex Sans,sans-serif">E real</text>
            <line x1="80" y1="225" x2="150" y2="225" stroke="{VERDE}" stroke-width="1.5" marker-start="url(#sa)" marker-end="url(#sa)"/><line x1="80" y1="200" x2="80" y2="232" stroke="#8a8e93"/><line x1="150" y1="200" x2="150" y2="232" stroke="#8a8e93"/>
            <text x="86" y="242" font-size="11" font-weight="600" fill="{VERDE}" font-family="IBM Plex Sans,sans-serif">E transversal</text>
            <line x1="215" y1="90" x2="215" y2="160" stroke="{VERDE}" stroke-width="1.5" marker-start="url(#sa)" marker-end="url(#sa)"/><line x1="190" y1="90" x2="222" y2="90" stroke="#8a8e93"/><line x1="190" y1="160" x2="222" y2="160" stroke="#8a8e93"/>
            <text x="222" y="130" font-size="11" font-weight="600" fill="{VERDE}" font-family="IBM Plex Sans,sans-serif">E longitudinal</text>
          </svg>"""

troca("""          <sc-for list="{{ stubReadout }}" as="r" hint-placeholder-count="4">
            <div style="display:flex;gap:8px;align-items:baseline">
              <span style="font:400 11px 'IBM Plex Sans',sans-serif;color:#5d6166">{{ r.label }}</span>
              <span style="font:600 12.5px 'IBM Plex Mono',monospace">{{ r.val }}</span>
            </div>
          </sc-for>
        </div>
      </section>""", """          <sc-for list="{{ stubReadout }}" as="r" hint-placeholder-count="4">
            <div style="display:flex;gap:8px;align-items:baseline">
              <span style="font:400 11px 'IBM Plex Sans',sans-serif;color:#5d6166">{{ r.label }}</span>
              <span style="font:600 12.5px 'IBM Plex Mono',monospace">{{ r.val }}</span>
            </div>
          </sc-for>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:16px 22px;align-items:center;padding:14px 16px;border-top:1px dashed rgba(29,31,33,.14)">
          <img src="{{ cotasImg }}" width="340" alt="Croqui em planta das cotas E do stub" style="flex:none;background:#fff;border:1px solid rgba(29,31,33,.1);border-radius:4px">
          <div style="flex:1 1 260px;font:400 12px/1.6 'IBM Plex Sans',sans-serif;color:#3d4146;text-wrap:pretty">
            <div style="font-weight:600;margin-bottom:4px">Cotas E do stub (em planta)</div>
            <div>O stub é inclinado: ao longo da <b>altura vertical H</b>, o pé se desloca na horizontal. <b>E</b> é esse deslocamento em planta, E = H·√(sec² − 1).</div>
            <div><b>E transversal</b>: deslocamento na direção transversal à linha (face, ângulo α transversal).</div>
            <div><b>E longitudinal</b>: deslocamento na direção da linha (face, ângulo α longitudinal).</div>
            <div><b>E real</b>: deslocamento na diagonal do pé (ângulo β real), E real = √(Et² + El²).</div>
            <div style="margin-top:6px;font-family:'IBM Plex Mono',monospace;color:{{ eConfCor }}">{{ eConf }}</div>
          </div>
        </div>
      </section>""")

# conferência √(Et² + El²) com os valores usados (digitados ou calculados)
troca("""    const stubReadout = sc ? [""", """    const eDiag = sc ? Math.hypot(sc.proj_transversal, sc.proj_longitudinal) : NaN;
    const eDif = sc ? Math.abs(eDiag - sc.proj_real) : NaN;
    const eConf = sc ? '√(Et² + El²) = ' + f(eDiag, 2) + ' mm · E real = ' + f(sc.proj_real, 2) + ' mm' + (eDif > Math.max(1, 0.01 * sc.proj_real) ? ' · confira as secantes ou os E digitados' : ' · confere') : '';
    const cotasImg = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(""" + repr(SVG.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ').replace(' width="340" style="flex:none;background:#fff;border:1px solid rgba(29,31,33,.1);border-radius:4px"', '')) + """);
    const stubReadout = sc ? [""")
troca("""      stubDuplo: !!T.stub.duplo,""", """      cotasImg, eConf, eConfCor: sc && eDif > Math.max(1, 0.01 * sc.proj_real) ? 'oklch(0.5 0.15 30)' : '#5d6166',
      stubDuplo: !!T.stub.duplo,""")

P.write_text(s, encoding="utf-8")
print("ok")
