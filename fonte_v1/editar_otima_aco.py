"""Edição única (11/12/2026): dimensão ótima pelo critério ARAXA — As,calc próxima de As,mín com o menor diâmetro.
A tela mostra As,calc / As,mín da adotada e das alternativas (agora todas com cálculo completo) e o critério usado."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


troca("""      return { nome, temAdot: !!ad, semAdot: !ad, motivo: b.motivo ? b.motivo.texto : '',
        adotTxt: ad ? geoTxt(ad.geometria) : '', adotVol: ad ? f(ad.volume_m3, 2) + ' m³' + (ad.volume_m3 === vmin && alts.length ? ' · menor volume' : '') : '',""",
      """      const asTxt = c => c && c.As_minima_cm2 ? 'As ' + f(c.As_calculada_cm2, 2) + ' / mín ' + f(c.As_minima_cm2, 2) + ' cm² (' + f(c.razao_As, 2) + ')' : '';
      const semSol = Object.keys(b.sem_solucao || {}).map(D => 'D ' + f(+D, 2) + ': ' + b.sem_solucao[D]).join(' · ');
      return { nome, temAdot: !!ad, semAdot: !ad, motivo: b.motivo ? b.motivo.texto : '', temSemSol: !!semSol, semSol: semSol ? 'Sem solução na grade · ' + semSol : '',
        adotTxt: ad ? geoTxt(ad.geometria) : '', adotVol: ad ? f(ad.volume_m3, 2) + ' m³' : '', adotAs: ad ? asTxt(ad.completa) : '', adotCrit: ad ? ad.criterio || '' : '',""")
troca("""        alts: alts.map(x => { const em = igual(x.geometria, nome), menor = x.volume_m3 === vmin; return { t: geoTxt(x.geometria) + ' · ' + f(x.volume_m3, 2) + ' m³' + (menor ? ' · menor volume' : ''), onUsar: usar(x.geometria),
          bd: em ? 'var(--ax-primaria)' : menor ? 'var(--ax-primaria-texto)' : 'var(--ax-borda-forte)', bg: em ? 'var(--ax-primaria-suave)' : 'var(--ax-card)', dica: em ? 'Em uso na tabela' : 'Só geotecnia verificada: calcule para conferir armaduras' }; }) };""",
      """        alts: alts.map(x => { const em = igual(x.geometria, nome), c = x.completa || {}; return { t: geoTxt(x.geometria) + ' · As/mín ' + f(c.razao_As, 2) + ' · ' + f(x.volume_m3, 2) + ' m³', onUsar: usar(x.geometria),
          bd: em ? 'var(--ax-primaria)' : 'var(--ax-borda-forte)', bg: em ? 'var(--ax-primaria-suave)' : 'var(--ax-card)', dica: (em ? 'Em uso na tabela · ' : '') + asTxt(c) + ' · N1 ' + String(c.n1 || '').replace('.', ',') }; }) };""")
troca("""<span style="font:400 11.5px 'Inter',sans-serif;color:var(--ax-texto2)">menor profundidade que atende, depois menor diâmetro</span>""",
      """<span style="font:400 11.5px 'Inter',sans-serif;color:var(--ax-texto2)">As calculada próxima da mínima, com o menor diâmetro</span>""")
troca("""                <span style="font:400 12px 'JetBrains Mono',monospace;color:var(--ax-texto2)">{{ ol.adotFs }} · {{ ol.adotArm }}</span>
                </sc-if>""", """                <span style="font:600 12.5px 'JetBrains Mono',monospace;color:var(--ax-primaria-texto)">{{ ol.adotAs }}</span>
                <span style="font:400 12px 'JetBrains Mono',monospace;color:var(--ax-texto2)">{{ ol.adotFs }} · {{ ol.adotArm }}</span>
                <span style="font:400 11.5px 'Inter',sans-serif;color:var(--ax-texto3)">{{ ol.adotCrit }}</span>
                </sc-if>""")
troca("""                <sc-if value="{{ ol.semAdot }}"><span style="font:500 12.5px 'Inter',sans-serif;color:var(--ax-erro)">{{ ol.motivo }}</span></sc-if>""",
      """                <sc-if value="{{ ol.semAdot }}"><span style="font:500 12.5px 'Inter',sans-serif;color:var(--ax-erro)">{{ ol.motivo }}</span></sc-if>
                <sc-if value="{{ ol.temSemSol }}"><span style="font:400 11.5px 'Inter',sans-serif;color:var(--ax-texto3)">{{ ol.semSol }}</span></sc-if>""")
troca("""A adotada passou pelo cálculo completo (geotecnia, N1, N2 e cisalhamento). As alternativas têm só a geotecnia verificada: ao usar uma, clique em Calcular para conferir as armaduras. Grade:""",
      """Para cada diâmetro, a menor profundidade que atende no cálculo completo (geotecnia, N1, N2 e cisalhamento). Adotada: o menor diâmetro com As calculada ≤ As mínima (a mínima governa, sem sobra de aço); se nenhum chegar lá, o de As calculada mais próxima da mínima. Os demais diâmetros ficam como alternativas. Grade:""")
P.write_text(s, encoding="utf-8")
print("ok")
