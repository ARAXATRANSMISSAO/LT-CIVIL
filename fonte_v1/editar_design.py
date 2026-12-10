"""Edição única (10/12/2026): aplica o design system Araxá (docs/DESIGN-SYSTEM.md) na tela da primeira versão.

- Cores viram variáveis CSS (--ax-*), com modo claro e escuro (preferência do sistema + botão no menu, lembrado no
  navegador).
- Verde Araxá (#13C193) como cor principal; degradê institucional (#00B2A9 → #26D07C) só na marca do menu.
- Tipografia Inter (texto) e JetBrains Mono (números e código).
- Raio: 12px nos cartões, 8px nos botões; sem sombras em cartões comuns.
Os desenhos técnicos (corte, planta, gráficos, croqui do stub) mantêm as cores próprias e ficam sobre fundo branco.
"""
import re
from pathlib import Path

P = Path(__file__).with_name("tela.html")
s = P.read_text(encoding="utf-8")


def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


TOKENS = """
:root{--ax-primaria:#13C193;--ax-primaria-texto:#087F60;--ax-primaria-suave:#E1F5EE;--ax-primaria-escura:#085041;--ax-turquesa:#00B2A9;--ax-verde-claro:#26D07C;
--ax-bg:#F8FAFC;--ax-card:#FFFFFF;--ax-cab:#F1F5F9;--ax-texto:#0F172A;--ax-texto2:#64748B;--ax-texto3:#94A3B8;--ax-borda:#E2E8F0;--ax-borda-forte:#CBD5E1;
--ax-menu:#FFFFFF;--ax-menu-texto:#334155;--ax-codigo:#0F172A;--ax-codigo-texto:#E2E8F0;
--ax-sucesso:#087F60;--ax-sucesso-suave:#E1F5EE;--ax-info:#00B2A9;--ax-aviso:#B45309;--ax-aviso-suave:#FEF3C7;--ax-erro:#DC2626;--ax-erro-suave:#FEF2F2;color-scheme:light}
[data-theme="dark"]{--ax-primaria:#13C193;--ax-primaria-texto:#26D07C;--ax-primaria-suave:rgba(38,208,124,.14);--ax-primaria-escura:#6EE7B7;
--ax-bg:#0F172A;--ax-card:#1E293B;--ax-cab:#273449;--ax-texto:#F1F5F9;--ax-texto2:#94A3B8;--ax-texto3:#64748B;--ax-borda:#334155;--ax-borda-forte:#475569;
--ax-menu:#0B1220;--ax-menu-texto:#CBD5E1;--ax-codigo:#020617;--ax-codigo-texto:#E2E8F0;
--ax-sucesso:#26D07C;--ax-sucesso-suave:rgba(38,208,124,.14);--ax-aviso:#F59E0B;--ax-aviso-suave:rgba(245,158,11,.14);--ax-erro:#F87171;--ax-erro-suave:rgba(239,68,68,.14);color-scheme:dark}
html,body{background:var(--ax-bg)!important;color:var(--ax-texto)}
input,select,textarea{background:var(--ax-card)!important;color:var(--ax-texto)!important;border-color:var(--ax-borda-forte)!important}
input:focus,select:focus,textarea:focus,button:focus-visible{outline:2px solid var(--ax-primaria);outline-offset:1px}
input:disabled{opacity:.7}
.ax-desenho svg,.ax-desenho img,[data-theme="dark"] .app-main svg{background:#fff;border-radius:8px}
"""

# ------------------------------------------------------------------ fontes e tokens
troca('<link rel="preconnect" href="https://fonts.googleapis.com">',
      '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">')
troca("<style>*{box-sizing:border-box}body{margin:0;background:#f3f2ee;color:#1d1f21;font-family:'IBM Plex Sans',system-ui,sans-serif;font-size:13px}a{color:oklch(0.48 0.12 245)}a:hover{color:oklch(0.38 0.12 245)}",
      "<style>" + TOKENS + "*{box-sizing:border-box}body{margin:0;background:var(--ax-bg);color:var(--ax-texto);font-family:'Inter',system-ui,'Segoe UI',sans-serif;font-size:13px}a{color:var(--ax-primaria-texto)}a:hover{color:var(--ax-primaria-escura)}")

# menu lateral: claro (escuro no modo escuro), marca com o degradê institucional
troca("""<nav class="app-nav" style="flex:0 0 212px;min-width:0;background:#1f2326;color:#e9e8e4;""",
      """<nav class="app-nav" style="flex:0 0 212px;min-width:0;background:var(--ax-menu);color:var(--ax-menu-texto);border-right:1px solid var(--ax-borda);""")
troca("""    <div style="font:600 11px/1 'IBM Plex Mono',monospace;letter-spacing:.14em;color:#9aa0a5">LT · FUNDAÇÕES</div>
    <div style="font:600 16px/1.2 'IBM Plex Sans',sans-serif;color:#fff">Dimensionamento</div>""",
      """    <div style="font:600 11px/1 'JetBrains Mono',monospace;letter-spacing:.14em;background:linear-gradient(135deg,#00B2A9 0%,#26D07C 100%);-webkit-background-clip:text;background-clip:text;color:transparent">ARAXÁ · FUNDAÇÕES</div>
    <div style="font:600 16px/1.2 'Inter',sans-serif;color:var(--ax-texto)">Dimensionamento</div>""")
troca("""const nav = navDef.map(([id, label, count]) => ({ label, count: String(count), onClick: go(id), bg: tela === id ? 'rgba(255,255,255,.1)' : 'transparent', c: tela === id ? '#fff' : '#c9ccce' }));""",
      """const nav = navDef.map(([id, label, count]) => ({ label, count: String(count), onClick: go(id), bg: tela === id ? 'var(--ax-primaria-suave)' : 'transparent', c: tela === id ? 'var(--ax-primaria-texto)' : 'var(--ax-menu-texto)' }));""")
troca("""const pyMap = { idle: ['#8a8e93', 'Python —'], carregando: ['oklch(0.7 0.13 75)', 'Python carregando'], pronto: ['oklch(0.65 0.14 150)', 'Python pronto'], erro: ['oklch(0.6 0.17 30)', 'Python com erro'] };""",
      """const pyMap = { idle: ['var(--ax-texto3)', 'Python —'], carregando: ['#F59E0B', 'Python carregando'], pronto: ['var(--ax-primaria)', 'Python pronto'], erro: ['#EF4444', 'Python com erro'] };""")
# rodapé do menu: bordas e textos claros do menu escuro antigo
for a, b in (("border:1px solid rgba(255,255,255,.16);border-radius:5px;background:transparent;color:#e9e8e4", "border:1px solid var(--ax-borda);border-radius:8px;background:transparent;color:var(--ax-texto)"),
             ("border-top:1px solid rgba(255,255,255,.1)", "border-top:1px solid var(--ax-borda)"),
             ("color:#c9ccce\">", "color:var(--ax-texto2)\">"), ("color:#b9c3a8", "color:var(--ax-primaria-texto)"),
             ("border:1px solid rgba(255,255,255,.22);background:transparent;color:#e9e8e4", "border:1px solid var(--ax-borda);background:transparent;color:var(--ax-texto)")):
    s = s.replace(a, b)

# alternância claro / escuro (preferência do sistema; a escolha fica gravada no navegador)
troca("""  <div class="py-box" """, """  <button sc-camel-on-click="{{ alternarTema }}" title="Alternar tema claro / escuro" style="display:flex;align-items:center;gap:8px;width:100%;margin-bottom:10px;padding:8px 10px;border:1px solid var(--ax-borda);border-radius:8px;background:transparent;color:var(--ax-texto);font:500 12.5px/1.2 'Inter',sans-serif;text-align:left">{{ temaRotulo }}</button>
  <div class="py-box" """)
troca("""  renderVals0() {
    this.componentDidUpdate();""", """  temaAtual() {
    if (this.state.tema) return this.state.tema;
    let t = null; try { t = localStorage.getItem('fundacoes_tema'); } catch (e) {}
    return t || (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'escuro' : 'claro');
  }
  renderVals0() {
    this.componentDidUpdate();
    const tema = this.temaAtual();
    document.documentElement.setAttribute('data-theme', tema === 'escuro' ? 'dark' : 'light');""")
troca("""      nav, titulo: titulos[tela][0],""", """      alternarTema: () => { const nt = this.temaAtual() === 'escuro' ? 'claro' : 'escuro'; try { localStorage.setItem('fundacoes_tema', nt); } catch (e) {} this.setState({ tema: nt }); },
      temaRotulo: tema === 'escuro' ? '☀  Tema claro' : '☾  Tema escuro',
      nav, titulo: titulos[tela][0],""")
troca("const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, sisCarga, autorDet, dimNivel, ...rest } = this.state;",
      "const { py, pyMsg, rodando, erro, preview, motOk, projMsg, imp, sisCarga, autorDet, dimNivel, tema, ...rest } = this.state;")

# ------------------------------------------------------------------ cores literais → variáveis
MAPA = [
    (r"oklch\(0\.9[3-6] 0\.0[3-4] 245\)|oklch\(0\.86 0\.06 245\)|oklch\(0\.55 0\.12 245 / \.18\)|oklch\(0\.5 0\.12 245 / 0\.08\)", "var(--ax-primaria-suave)"),
    (r"oklch\(0\.(?:38|42) 0\.12 245\)", "var(--ax-primaria-escura)"),
    (r"oklch\(0\.(?:45|48|5|55|6) 0\.1[12] 245\)", "var(--ax-primaria-texto)"),
    (r"oklch\(0\.9[56] 0\.03?5? 30\)|oklch\(0\.95 0\.035 30\)|oklch\(0\.96 0\.03 30\)", "var(--ax-erro-suave)"),
    (r"oklch\(0\.55 0\.15 30 / \.4\)", "var(--ax-erro)"),
    (r"oklch\(0\.(?:42|5|52|55|6) 0\.1[4-7] 30\)", "var(--ax-erro)"),
    (r"oklch\(0\.95 0\.04 150\)|oklch\(0\.55 0\.13 155 / 0\.06\)", "var(--ax-sucesso-suave)"),
    (r"oklch\(0\.(?:42|45|48|5|55|65) 0\.1[234] 15[05]\)", "var(--ax-sucesso)"),
    (r"oklch\(0\.55 0\.12 75\)|oklch\(0\.7 0\.13 75\)", "var(--ax-aviso)"),
    (r"#1d1f21\b", "var(--ax-texto)"),
    (r"#(?:5d6166|4a4e53|3d4146|6b6f74)\b", "var(--ax-texto2)"),
    (r"#(?:8a8e93|7a7e83|8d949a|9aa0a5)\b", "var(--ax-texto3)"),
    (r"#(?:fffefb|fbfaf7)\b", "var(--ax-card)"),
    (r"#(?:efede7|ecebe5|f7f6f2|f3f2ee|fafaf7|faf9f5|e9e8e4)\b", "var(--ax-cab)"),
    (r"rgba\(29,31,33,\.(?:06|07|08|1|12|14)\)", "var(--ax-borda)"),
    (r"rgba\(29,31,33,\.(?:16|18|2|22|32|35|45)\)", "var(--ax-borda-forte)"),
]


def converter(txt, script=False):
    for a, b in MAPA:
        txt = re.sub(a, b, txt)
    # fundo escuro dos elementos selecionados / blocos de código
    txt = re.sub(r"(<pre [^>]*?)background:#1f2326;color:#d9dcde", r"\1background:var(--ax-codigo);color:var(--ax-codigo-texto)", txt)
    txt = txt.replace("#1f2326", "var(--ax-primaria)")
    # branco: como fundo vira o fundo do cartão; como cor de texto (sobre verde) continua branco
    txt = re.sub(r"background:#fff\b", "background:var(--ax-card)", txt)
    if script:
        txt = re.sub(r"((?:\b\w*[bB]g|background)\s*:\s*(?:[^,}'\n]|'(?!#fff')[^']*')*?)'#fff'", r"\1'var(--ax-card)'", txt)
        txt = re.sub(r"((?:\b\w*[bB]g|background)\s*:\s*(?:[^,}'\n]|'(?!#fff')[^']*')*?)'#fff'", r"\1'var(--ax-card)'", txt)
    # fontes
    txt = txt.replace("'IBM Plex Sans'", "'Inter'").replace("'IBM Plex Mono'", "'JetBrains Mono'")
    return txt


ini = s.index("class Component extends DCLogic")
marc, js = s[:ini], s[ini:]
cab_fim = marc.index("<style>" + TOKENS)          # a parte de @font-face do pacote fica como está
marc = marc[:cab_fim] + converter(marc[cab_fim:])

# no script, só os métodos de tela (os desenhos técnicos mantêm as cores próprias)
DESENHOS = {"mxmyGraf", "envoltoriaGraf", "plantaArm", "esquema", "esquemaSap", "corteKit", "planta", "plantaSap", "htmlRelatorio", "figurasRelatorio"}
partes = re.split(r"(\n  (?:async )?(?:get )?[A-Za-z0-9_]+\([^)]*\) \{)", js)
saida = [partes[0]]
nome = None
for k in range(1, len(partes), 2):
    cab, corpo = partes[k], partes[k + 1]
    nome = re.search(r"([A-Za-z0-9_]+)\(", cab).group(1)
    if nome in DESENHOS:
        saida.append(cab + corpo)
        continue
    if nome == "renderVals0":   # o croqui do stub (imagem SVG) mantém as cores
        a = corpo.index("const cotasImg = (() => {"); b = corpo.index("})();", a) + 5
        corpo = converter(corpo[:a], True) + corpo[a:b] + converter(corpo[b:], True)
    else:
        corpo = converter(corpo, True)
    saida.append(cab + corpo)
js = "".join(saida)
s = marc + js

# ------------------------------------------------------------------ raios e cartões
s = re.sub(r'(<section [^>]*?border-radius:)6px', r"\g<1>12px", s)
s = re.sub(r'(<button [^>]*?style="[^"]*?border-radius:)[45]px', r"\g<1>8px", s)
s = re.sub(r'(<label [^>]*?style="[^"]*?border-radius:)[45]px', r"\g<1>8px", s)
# botões de ação principal: verde Araxá, texto branco
s = s.replace("calcBg: pronto && motorOk && !s.rodando && tipF ? 'var(--ax-primaria-texto)' : 'var(--ax-texto3)'",
              "calcBg: pronto && motorOk && !s.rodando && tipF ? 'var(--ax-primaria)' : 'var(--ax-texto3)'")
s = s.replace("prevBg: this.runAtual() ? 'var(--ax-primaria-texto)' : 'var(--ax-texto3)'", "prevBg: this.runAtual() ? 'var(--ax-primaria)' : 'var(--ax-texto3)'")
s = s.replace("border:0;background:var(--ax-primaria-texto);color:#fff", "border:0;background:var(--ax-primaria);color:#fff")
# o croqui do stub é uma imagem com fundo branco próprio
s = s.replace('alt="Croqui em planta das cotas E do stub" style="flex:none;max-width:100%;background:var(--ax-card)', 'alt="Croqui em planta das cotas E do stub" style="flex:none;max-width:100%;background:#fff')

P.write_text(s, encoding="utf-8")
print("ok")
