"""Edição única (10/12/2026): botão "Calcular dimensão ótima" dos tubulões (sem base e com base).
Roda a busca do motor (motor/busca/tubulao.py, modo "busca" do rodar) solo a solo e mostra, por solo, a geometria adotada
(já verificada pelo cálculo completo), as alternativas com outros diâmetros e o volume de concreto de cada uma; "Usar"
copia a geometria para a tabela "Geometria por solo". Sapata: próxima etapa."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ---------- lógica ----------
troca("""  // ---------- resultados ----------
  runAtual() {""", """  // ---------- dimensão ótima (tubulões): busca do motor, solo a solo ----------
  chaveOtima() { return this.torre().id + '|' + this.ft() + '|' + ((this.tipFund() || {}).id || ''); }
  async buscarOtima() {
    const ft = this.ft(), o0 = this.state.otima;
    if (ft === 'sap' || this.state.rodando || (o0 && o0.status === 'rodando') || !this._worker || !this.motores || !this.motores[ft]) return;
    const entrada = this.montarEntrada();
    if (entrada.__erro) { this.setState({ erro: entrada.__erro }); return; }
    const nomes = entrada.solos.map(x => x.nome), res = {}, erros = {}, chave = this.chaveOtima();
    const por = o => this.setState(st => ({ otima: Object.assign({}, st.otima, o) }));
    this.setState({ erro: null, otima: { chave, status: 'rodando', prog: '', res: {}, erros: {} } });
    for (let i = 0; i < nomes.length; i++) {
      por({ prog: 'Solo ' + nomes[i] + ' (' + (i + 1) + ' de ' + nomes.length + ')' });
      const m = await this.rodarMotor(ft, JSON.stringify(Object.assign({}, entrada, { modo: 'busca', solos_busca: [nomes[i]] })));
      if (m.timeout) { this.initPy(); erros[nomes[i]] = m.erro; break; }
      if (m.erro) { erros[nomes[i]] = String(m.erro).split('\\n').filter(Boolean).slice(-1)[0]; continue; }
      const o = JSON.parse(m.out);
      Object.assign(res, o.busca); Object.keys(o.erros || {}).forEach(k => { erros[k] = String(o.erros[k]).replace(/^[A-Za-z]*Error: /, ''); });
      por({ res: Object.assign({}, res), erros: Object.assign({}, erros) });
    }
    por({ status: 'pronto', prog: '' });
  }
  // copia as geometrias escolhidas ([[solo, geometria], ...]) para a tabela "Geometria por solo"
  usarGeos(lista) {
    const tip = this.tipFund(); if (!tip || !lista.length) return;
    const ft = this.ft(), idx = nome => Math.max(0, (tip.solos || []).findIndex(x => String(x.nome) === String(nome)));
    this.setState(st => {
      const id = st.torreId, F = st.fund[id] || this.defFund();
      let F2 = F;
      for (const [nome, g] of lista) {
        if (ft === 'tcb') {
          const tb = this.tbDe(F2), cur = Object.assign(this.defGeoTB(nome, idx(nome)), (tb.geoT[tip.id] || {})[nome] || {});
          F2 = this.setIn(F2, ['tb'], this.setIn(tb, ['geoT', tip.id, nome], Object.assign({}, cur, { diametro_m: g.diametro_m, diametro_base_m: g.diametro_base_m, comprimento_enterrado_m: g.comprimento_enterrado_m })));
        } else {
          const cur = this.geoDe(F2, nome, tip.id);
          F2 = this.setIn(F2, ['geoT', tip.id, nome], Object.assign({}, cur, { diametro_m: g.diametro_m, comprimento_enterrado_m: g.comprimento_enterrado_m }));
        }
      }
      return { fund: Object.assign({}, st.fund, { [id]: F2 }) };
    });
  }
  otimaVals(s, FT, F, tipF, pronto, motorOk) {
    const f = this.fmt.bind(this), o = s.otima && s.otima.chave === this.chaveOtima() ? s.otima : null, rod = !!(o && o.status === 'rodando');
    const btn = FT === 'sap' ? { t: 'Dimensão ótima da sapata · em breve', dis: true, dica: 'A busca da sapata é a próxima etapa' }
      : { t: rod ? 'Buscando… ' + o.prog : 'Calcular dimensão ótima', dis: !pronto || !motorOk || s.rodando || rod || !tipF, dica: 'Procura, em cada solo, a menor profundidade (e o menor diâmetro) que atende' };
    const geoTxt = g => (FT === 'tcb' ? 'Df ' + f(g.diametro_m, 2) + ' · Db ' + f(g.diametro_base_m, 2) : 'D ' + f(g.diametro_m, 2)) + ' · L ' + f(g.comprimento_enterrado_m, 2) + ' m';
    const igual = (g, nome) => { const a = FT === 'tcb' ? this.geoTB(F, nome, tipF.id, Math.max(0, tipF.solos.findIndex(x => String(x.nome) === String(nome)))) : this.geoDe(F, nome, tipF.id), n = x => this.num(x);
      return n(a.diametro_m) === g.diametro_m && n(a.comprimento_enterrado_m) === g.comprimento_enterrado_m && (FT !== 'tcb' || n(a.diametro_base_m) === g.diametro_base_m); };
    const linhas = !o || !tipF ? [] : Object.keys(o.res).map(nome => {
      const b = o.res[nome], ad = b.adotada, alts = b.alternativas || [];
      const vols = [ad].concat(alts).filter(Boolean).map(x => x.volume_m3), vmin = vols.length ? Math.min.apply(null, vols) : null;
      const fsC = ad ? ad.completa.fs : {}, fsTxt = ['compressao', 'tombamento', 'arrancamento'].filter(k => fsC[k] != null).map(k => ({ compressao: 'comp.', tombamento: 'tomb.', arrancamento: 'arr.' })[k] + ' ' + f(fsC[k], 2)).join(' · ');
      const usar = g => () => this.usarGeos([[nome, g]]);
      return { nome, temAdot: !!ad, semAdot: !ad, motivo: b.motivo ? b.motivo.texto : '',
        adotTxt: ad ? geoTxt(ad.geometria) : '', adotVol: ad ? f(ad.volume_m3, 2) + ' m³' + (ad.volume_m3 === vmin && alts.length ? ' · menor volume' : '') : '',
        adotFs: ad ? 'FS ' + fsTxt : '', adotArm: ad ? 'N1 ' + String(ad.completa.n1).replace('.', ',') + ' · N2 ' + String(ad.completa.n2).replace(/\\./g, ',') : '',
        adotUsada: ad ? igual(ad.geometria, nome) : false, adotUsarT: ad && igual(ad.geometria, nome) ? 'Em uso' : 'Usar', onUsar: ad ? usar(ad.geometria) : () => {},
        temAlts: alts.length > 0,
        alts: alts.map(x => { const em = igual(x.geometria, nome), menor = x.volume_m3 === vmin; return { t: geoTxt(x.geometria) + ' · ' + f(x.volume_m3, 2) + ' m³' + (menor ? ' · menor volume' : ''), onUsar: usar(x.geometria),
          bd: em ? 'var(--ax-primaria)' : menor ? 'var(--ax-primaria-texto)' : 'var(--ax-borda-forte)', bg: em ? 'var(--ax-primaria-suave)' : 'var(--ax-card)', dica: em ? 'Em uso na tabela' : 'Só geotecnia verificada: calcule para conferir armaduras' }; }) };
    });
    const erros = o ? Object.keys(o.erros || {}).map(k => 'Solo ' + k + ': ' + o.erros[k]) : [];
    const adotadas = !o ? [] : Object.keys(o.res).filter(n => o.res[n].adotada).map(n => [n, o.res[n].adotada.geometria]);
    return { otimaBtnT: btn.t, otimaBtnDis: btn.dis, otimaBtnDica: btn.dica, onOtima: () => this.buscarOtima(),
      temOtima: !!o, otimaRodando: rod, otimaProg: rod ? 'Buscando… ' + o.prog : '', otimaLinhas: linhas, otimaErros: erros, temOtimaErros: erros.length > 0,
      otimaTemAdot: adotadas.length > 0, onOtimaTodas: () => this.usarGeos(adotadas), onOtimaFechar: () => this.setState({ otima: null }) };
  }

  // ---------- resultados ----------
  runAtual() {""")

troca("""    const pronto = s.py === 'pronto';
    const motorOk = !!(s.motOk && s.motOk[FT]);""", """    const pronto = s.py === 'pronto';
    const motorOk = !!(s.motOk && s.motOk[FT]);
    const otimaV = this.otimaVals(s, FT, F, tipF, pronto, motorOk);""")
troca("""      irEst: go('estruturas'), daEstrutura, geoRows,""", """      irEst: go('estruturas'), daEstrutura, geoRows, ...otimaV,""")
# a busca não é salva no projeto
troca("""    const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, sisCarga, autorDet, dimNivel, tema, ...rest } = this.state;""",
      """    const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, sisCarga, autorDet, dimNivel, tema, otima, ...rest } = this.state;""")

# ---------- tela: botão ativo e cartão de resultados logo abaixo da geometria ----------
troca("""<button disabled title="Busca automática da menor geometria que atende: próxima etapa" style="height:26px;padding:0 10px;border:1px dashed rgba(29,31,33,.25);border-radius:8px;background:transparent;color:var(--ax-texto3);font:500 11.5px 'Inter',sans-serif">Calcular dimensão ótima · em breve</button>""",
      """<button sc-camel-on-click="{{ onOtima }}" disabled="{{ otimaBtnDis }}" title="{{ otimaBtnDica }}" style="height:28px;padding:0 12px;border:1px solid var(--ax-primaria);border-radius:8px;background:var(--ax-primaria-suave);color:var(--ax-primaria-texto);font:600 12px 'Inter',sans-serif">{{ otimaBtnT }}</button>""")
CARTAO = """
        <sc-if value="{{ temOtima }}">
        <section style="background:var(--ax-card);border:1px solid var(--ax-borda);border-left:4px solid var(--ax-primaria);border-radius:12px;overflow:hidden">
          <div style="padding:11px 14px;border-bottom:1px solid var(--ax-borda);display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px">
            <span style="font:600 13px 'Inter',sans-serif">Dimensão ótima <span style="font:400 11.5px 'Inter',sans-serif;color:var(--ax-texto2)">menor profundidade que atende, depois menor diâmetro</span></span>
            <span style="display:flex;gap:8px;align-items:center">
              <sc-if value="{{ otimaTemAdot }}"><button sc-camel-on-click="{{ onOtimaTodas }}" style="height:28px;padding:0 12px;border:0;border-radius:8px;background:var(--ax-primaria);color:#fff;font:600 12px 'Inter',sans-serif">Usar todas as adotadas</button></sc-if>
              <button sc-camel-on-click="{{ onOtimaFechar }}" title="Fechar" style="height:28px;width:28px;border:1px solid var(--ax-borda-forte);border-radius:8px;background:var(--ax-card);color:var(--ax-texto2);font:500 14px/1 'Inter',sans-serif">×</button>
            </span>
          </div>
          <sc-if value="{{ otimaRodando }}"><div style="padding:10px 14px;font:500 12px 'Inter',sans-serif;color:var(--ax-texto2);border-bottom:1px solid var(--ax-borda)">{{ otimaProg }}</div></sc-if>
          <sc-for list="{{ otimaLinhas }}" as="ol">
            <div style="display:grid;grid-template-columns:44px 1fr;gap:10px;padding:12px 14px;border-bottom:1px solid var(--ax-borda)">
              <span style="font:700 14px 'JetBrains Mono',monospace;color:var(--ax-texto)">{{ ol.nome }}</span>
              <div style="display:flex;flex-direction:column;gap:8px;min-width:0">
                <sc-if value="{{ ol.temAdot }}">
                <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px">
                  <span style="font:600 14px 'JetBrains Mono',monospace;color:var(--ax-texto)">{{ ol.adotTxt }}</span>
                  <span style="padding:2px 10px;border-radius:9999px;background:var(--ax-sucesso-suave);color:var(--ax-sucesso);font:600 11px 'Inter',sans-serif">atende · cálculo completo</span>
                  <span style="font:500 12px 'JetBrains Mono',monospace;color:var(--ax-texto2)">{{ ol.adotVol }}</span>
                  <button sc-camel-on-click="{{ ol.onUsar }}" style="margin-left:auto;height:28px;padding:0 12px;border:1px solid var(--ax-primaria);border-radius:8px;background:var(--ax-card);color:var(--ax-primaria-texto);font:600 12px 'Inter',sans-serif">{{ ol.adotUsarT }}</button>
                </div>
                <span style="font:400 12px 'JetBrains Mono',monospace;color:var(--ax-texto2)">{{ ol.adotFs }} · {{ ol.adotArm }}</span>
                </sc-if>
                <sc-if value="{{ ol.semAdot }}"><span style="font:500 12.5px 'Inter',sans-serif;color:var(--ax-erro)">{{ ol.motivo }}</span></sc-if>
                <sc-if value="{{ ol.temAlts }}">
                <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px">
                  <span style="font:500 11px 'Inter',sans-serif;color:var(--ax-texto2);margin-right:2px">Alternativas</span>
                  <sc-for list="{{ ol.alts }}" as="al"><button sc-camel-on-click="{{ al.onUsar }}" title="{{ al.dica }}" style="height:28px;padding:0 10px;border-radius:9999px;border:1px solid {{ al.bd }};background:{{ al.bg }};color:var(--ax-texto);font:500 12px 'JetBrains Mono',monospace">{{ al.t }}</button></sc-for>
                </div>
                </sc-if>
              </div>
            </div>
          </sc-for>
          <sc-if value="{{ temOtimaErros }}"><div style="padding:10px 14px;font:400 12px/1.5 'Inter',sans-serif;color:var(--ax-erro)"><sc-for list="{{ otimaErros }}" as="oe"><div>{{ oe }}</div></sc-for></div></sc-if>
          <div style="padding:8px 14px 10px;font:400 11px/1.45 'Inter',sans-serif;color:var(--ax-texto3);text-wrap:pretty">A adotada passou pelo cálculo completo (geotecnia, N1, N2 e cisalhamento). As alternativas têm só a geotecnia verificada: ao usar uma, clique em Calcular para conferir as armaduras. Grade: L de 2 a 12 m (passo 0,5), D 0,6 · 0,8 · 1,0 · 1,2 m{{ otimaGradeDb }}.</div>
        </section>
        </sc-if>
"""
a = s.index("<span>Geometria por solo <span")
b = s.index("        </section>\n", a) + len("        </section>\n")
s = s[:b] + CARTAO + s[b:]
troca("""      otimaTemAdot: adotadas.length > 0,""", """      otimaTemAdot: adotadas.length > 0, otimaGradeDb: FT === 'tcb' ? '; Db a partir de Df + 0,5 m, passo 0,5, até 3,0 m' : '',""")

P.write_text(s, encoding="utf-8")
print("ok")
