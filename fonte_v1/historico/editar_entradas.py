"""Edição única (10/12/2026), pelo fluxograma atualizado: stub duplo, ângulo do estai, colunas Extensão e Pé nivelado
nas cargas (só texto) e NSPT inferior/superior nos solos típicos."""
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


ROTULO = "font:500 11px 'IBM Plex Sans',sans-serif;color:#5d6166"
INPUT = "height:30px;padding:0 8px;border:1px solid rgba(29,31,33,.16);border-radius:4px;background:#fff;font:400 12.5px 'IBM Plex Mono',monospace;width:100%;min-width:0"
CEL = "height:28px;padding:0 8px;border:1px solid rgba(29,31,33,.14);border-radius:4px;background:#fff;font:400 12.5px 'IBM Plex Mono',monospace;width:100%;min-width:0"

# ------------------------------------------------------------------ stub duplo: caixa de seleção; o cálculo usa 2 × espessura
troca("""<div style="padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08);font:600 13px 'IBM Plex Sans',sans-serif">Stub <span""",
      """<div style="padding:12px 16px;border-bottom:1px solid rgba(29,31,33,.08);font:600 13px 'IBM Plex Sans',sans-serif;display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:center"><span>Stub <span""")
troca("""o E digitado prevalece</span></div>""",
      """o E digitado prevalece</span></span>
          <label style="display:flex;align-items:center;gap:7px;font:500 12px 'IBM Plex Sans',sans-serif;cursor:pointer"><input type="checkbox" checked="{{ stubDuplo }}" sc-camel-on-change="{{ onStubDuplo }}"> Stub duplo <span style="font-weight:400;color:#5d6166">(o cálculo usa 2 × a espessura)</span></label></div>""")
troca("""    Object.keys(T.stub).forEach(k => { if (k === 'codigo') return;""",
      """    Object.keys(T.stub).forEach(k => { if (k === 'codigo' || k === 'duplo') return;""")
troca("""    const materiais = { fck_mpa: chk(M.fck_mpa, 'fck'),""",
      """    if (T.stub.duplo && typeof stub.espessura_mm === 'number') stub.espessura_mm *= 2;   // stub duplo: o dobro da espessura
    const materiais = { fck_mpa: chk(M.fck_mpa, 'fck'),""")

# ------------------------------------------------------------------ ângulo do estai (estaiada)
troca("""        <sc-if value="{{ ehEstaiada }}"><div style="margin:0 16px 16px;""",
      f"""        <sc-if value="{{{{ ehEstaiada }}}}"><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px 14px;padding:0 16px 12px">
          <label style="display:flex;flex-direction:column;gap:5px"><span style="{ROTULO}">Ângulo do estai <span style="font-family:'IBM Plex Mono',monospace;color:#8a8e93">°</span></span>
          <input inputmode="decimal" value="{{{{ tAnguloEstai.value }}}}" sc-camel-on-change="{{{{ tAnguloEstai.onChange }}}}" style="{INPUT};text-align:right"></label></div></sc-if>
        <sc-if value="{{{{ ehEstaiada }}}}"><div style="margin:0 16px 16px;""")

# ------------------------------------------------------------------ cargas: Extensão e Pé nivelado (só identificação)
G_A = "grid-template-columns:90px 130px repeat(3,minmax(100px,1fr)) 110px 40px"
G_N = "grid-template-columns:90px 130px 90px 100px repeat(3,minmax(96px,1fr)) 100px 40px"
troca(G_A, G_N, 2)
troca("""<span>Hipótese</span><span>Tipo de carga</span><span style="text-align:right">Vertical</span>""",
      """<span>Hipótese</span><span>Tipo de carga</span><span>Extensão</span><span>Pé nivelado</span><span style="text-align:right">Vertical</span>""")
troca("""              {{ c.tipoSel }}""",
      f"""              {{{{ c.tipoSel }}}}
              <input value="{{{{ c.ext }}}}" sc-camel-on-change="{{{{ c.onExt }}}}" title="Só identificação (não entra no cálculo)" style="{CEL}">
              <input value="{{{{ c.pe }}}}" sc-camel-on-change="{{{{ c.onPe }}}}" title="Só identificação (não entra no cálculo)" style="{CEL}">""")
troca("""        hip: String(c.hipotese), v: String(c.vertical_kgf),""",
      """        ext: c.extensao == null ? '' : String(c.extensao), pe: c.pe_nivelado == null ? '' : String(c.pe_nivelado),
        onExt: e => this.upd(p.concat(['extensao']), e.target.value), onPe: e => this.upd(p.concat(['pe_nivelado']), e.target.value),
        hip: String(c.hipotese), v: String(c.vertical_kgf),""")
troca("""<span style="font:400 11px 'IBM Plex Sans',sans-serif;color:#5d6166">· um arquivo CSV por vez; cada arquivo é de vento ou sem vento e soma às hipóteses existentes</span>""",
      """<span style="font:400 11px 'IBM Plex Sans',sans-serif;color:#5d6166">· um arquivo CSV por vez; cada arquivo é de vento ou sem vento e soma às hipóteses existentes; Extensão e Pé nivelado são opcionais (só identificação)</span>""")
troca(r"""    const csv = 'Unidade;kgf\nTorre;Hipótese;Tipo;V;T;L\n' + this.torre().nome + ';1;Compressão;20500;1800;2740\n' + this.torre().nome + ';1T;Tração;16170;2730;960\n';""",
      r"""    const csv = 'Unidade;kgf\nTorre;Hipótese;Tipo;V;T;L;Extensão;Pé nivelado\n' + this.torre().nome + ';1;Compressão;20500;1800;2740;+3;A\n' + this.torre().nome + ';1T;Tração;16170;2730;960;+3;A\n';""")
troca("""      out.push({ torre, hip, lado, v, t, l: lv });""",
      """      const ext = cab.indexOf('extensao') >= 0 ? col('extensao') : '', pe = cab.indexOf('pe nivelado') >= 0 ? col('pe nivelado') : '';
      out.push({ torre, hip, lado, v, t, l: lv, extensao: ext || '', pe_nivelado: pe || '' });""")
troca("""        const novo = { hipotese: x.hip, vertical_kgf: r(x.v), transversal_kgf: r(x.t), longitudinal_kgf: r(x.l), tipo_carga: imp.tipo };""",
      """        const novo = { hipotese: x.hip, vertical_kgf: r(x.v), transversal_kgf: r(x.t), longitudinal_kgf: r(x.l), tipo_carga: imp.tipo, extensao: x.extensao || '', pe_nivelado: x.pe_nivelado || '' };""")

# ------------------------------------------------------------------ solos: NSPT inferior e superior
G_SA = "grid-template-columns:80px repeat(4,minmax(100px,1fr)) 90px 40px"
G_SN = "grid-template-columns:80px repeat(4,minmax(96px,1fr)) 80px 80px 90px 40px"
troca(G_SA, G_SN, 2)
troca("""<span style="text-align:right">Aderência <span style="font-weight:400">kgf/cm²</span></span><span style="text-align:center">Submerso</span>""",
      """<span style="text-align:right">Aderência <span style="font-weight:400">kgf/cm²</span></span><span style="text-align:right">NSPT inf.</span><span style="text-align:right">NSPT sup.</span><span style="text-align:center">Submerso</span>""")
troca("""            <input inputmode="decimal" value="{{ s.ad }}" sc-camel-on-change="{{ s.onAd }}" style="height:28px;padding:0 8px;border:1px solid rgba(29,31,33,.14);border-radius:4px;background:#fff;font:400 12.5px 'IBM Plex Mono',monospace;text-align:right;width:100%;min-width:0">""",
      f"""            <input inputmode="decimal" value="{{{{ s.ad }}}}" sc-camel-on-change="{{{{ s.onAd }}}}" style="height:28px;padding:0 8px;border:1px solid rgba(29,31,33,.14);border-radius:4px;background:#fff;font:400 12.5px 'IBM Plex Mono',monospace;text-align:right;width:100%;min-width:0">
            <input inputmode="decimal" value="{{{{ s.nInf }}}}" sc-camel-on-change="{{{{ s.onNInf }}}}" title="NSPT inferior da faixa deste solo" style="{CEL};text-align:right">
            <input inputmode="decimal" value="{{{{ s.nSup }}}}" sc-camel-on-change="{{{{ s.onNSup }}}}" title="NSPT superior da faixa deste solo" style="{CEL};text-align:right">""")
troca("""        nome: String(so.nome), gamma: String(so.gamma_kgf_m3), phi: String(so.phi_graus), c: String(so.coesao_kgf_m2), ad: String(so.aderencia_kgf_cm2),""",
      """        nome: String(so.nome), gamma: String(so.gamma_kgf_m3), phi: String(so.phi_graus), c: String(so.coesao_kgf_m2), ad: String(so.aderencia_kgf_cm2),
        nInf: so.nspt_inf == null ? '' : String(so.nspt_inf), nSup: so.nspt_sup == null ? '' : String(so.nspt_sup), onNInf: set('nspt_inf'), onNSup: set('nspt_sup'),""")

# ------------------------------------------------------------------ propriedades novas
troca("""      ehEstaiada: T.tipoEstrutura === 'estaiada',""",
      """      ehEstaiada: T.tipoEstrutura === 'estaiada',
      tAnguloEstai: this.fld(T.angulo_estai_graus == null ? '' : T.angulo_estai_graus, v => this.upd(tp.concat(['angulo_estai_graus']), v)),
      stubDuplo: !!T.stub.duplo, onStubDuplo: e => this.upd(tp.concat(['stub', 'duplo']), !!e.target.checked),""")

P.write_text(s, encoding="utf-8")
print("ok")
