"""Estrutura da tela (fonte_v1/tela.html): os blocos das abas do dimensionamento são irmãos, nenhum dentro do outro.

Uma aba aninhada dentro de outra só aparece quando a de fora está aberta (ex.: Verificações dentro de Esquema = aba vazia).
"""
import re
from pathlib import Path

TELA = Path(__file__).resolve().parents[2] / "fonte_v1" / "tela.html"
ABAS = ["abaResumo", "abaEsq", "abaTabelas", "abaQuant", "abaAutores", "abaCalc"]


def _pais_dos_blocos():
    """Para cada <sc-if value="{{ X }}">, a pilha de sc-if abertos no momento em que ele abre."""
    pilha, pais = [], {}
    for m in re.finditer(r'<sc-if value="\{\{ ([^}]+?) \}\}">|</sc-if>', TELA.read_text(encoding="utf-8")):
        if m.group(1) is not None:
            nome = m.group(1).strip()
            pais.setdefault(nome, list(pilha))
            pilha.append(nome)
        else:
            assert pilha, "</sc-if> sem abertura"
            pilha.pop()
    assert not pilha, f"sc-if sem fechamento: {pilha}"
    return pais


def test_abas_nao_ficam_umas_dentro_das_outras():
    pais = _pais_dos_blocos()
    for aba in ABAS:
        assert aba in pais, aba
        dentro = [p for p in pais[aba] if p in ABAS]
        assert not dentro, f"{aba} está dentro de {dentro}"


def test_planta_e_readout_estao_na_aba_esquema():
    texto = TELA.read_text(encoding="utf-8")
    ini = texto.index('<sc-if value="{{ abaEsq }}">')
    pilha, fim = 0, None
    for m in re.finditer(r"<sc-if |</sc-if>", texto[ini:]):
        pilha += 1 if m.group(0) == "<sc-if " else -1
        if pilha == 0:
            fim = ini + m.end()
            break
    bloco = texto[ini:fim]
    for marca in ("{{ esquemaSvg }}", "{{ plantaSvg }}", "{{ esqReadout }}", "{{ onArmDet }}"):
        assert marca in bloco, marca


def _metodo(nome):
    """Texto do método `nome(` da classe da tela, até a linha `  }` que o fecha."""
    texto = TELA.read_text(encoding="utf-8")
    ini = texto.index("\n  " + nome + "(") + 1
    fim = texto.index("\n  }\n", ini) + 4
    return texto[ini:fim]


def test_catalogo_novo_de_autores_vale_para_os_dois_tubuloes():
    m = _metodo("autoresCatMontar")
    gate = re.search(r"const lin = (.+?) \? this\.linhaAutores\(run\)", m)
    assert gate and "'tsb'" in gate.group(1) and "'tcb'" in gate.group(1), "catálogo novo deve valer para tsb e tcb"
    # renderizadores e P-tags emprestados do catálogo antigo DO MESMO tipo
    assert "this.autoresCatAntigo(ft).forEach" in m
    assert "this.autoresCatAntigo('tsb')" not in m
    # chips aguardando por tipo: o com base mostra só Alonso (compressão), nenhum no arrancamento, Broms modificado e P-y
    agu = re.search(r"const AGUARDANDO = \{ tsb: .*?\n.*?tcb: \{(.*?)\} \}\[ft\]", m, re.S)
    assert agu, "AGUARDANDO deve ser por tipo (tsb/tcb)"
    tcb = agu.group(1)
    assert "['alonso', 'Alonso', 'P2', 40]" in tcb and "decourt" not in tcb and "aoki" not in tcb
    assert "['broms_mod', 'Broms modificado (argila)', '', 25]" in tcb and "['py', 'Curva P-y', 'P2', 40]" in tcb


TELAS = ["isEst", "isSolos", "isMat", "isFund", "isTipif", "isCmp", "isDoc"]


def test_telas_nao_ficam_umas_dentro_das_outras():
    pais = _pais_dos_blocos()
    for tela in TELAS:
        assert tela in pais, tela
        assert not pais[tela], f"tela {tela} está dentro de {pais[tela]}"


def test_tipificacao_da_lt_no_menu_e_no_projeto():
    r = _metodo("renderVals0")
    assert "['fundacoes', 'Dimensionamento', ''], ['tipifLT', 'Tipificação da LT'," in r, "item logo depois de Dimensionamento"
    assert "tipifLT: [" in r, "título da tela"
    assert "isTipif: tela === 'tipifLT'" in r
    d = _metodo("dadosProjeto")
    exclui = re.search(r"const \{(.*?)\.\.\.rest \}", d).group(1)
    assert "tipifLT" not in exclui, "tipificação importada vai no projeto salvo"
    assert "tipifUi" in exclui, "estado de tela (busca/filtros) não vai no projeto"
    assert "tipifLT: {}" in _metodo("defaults"), "projeto antigo sem tipifLT abre vazio"


def test_codigo_da_fundacao_decomposto_como_no_motor_python():
    m = _metodo("codigoFund")
    assert "T: 'tsb', TB: 'tcb', TE: 'tsb', TBE: 'tcb', S: 'sap'" in m
    py = (TELA.parents[1] / "motor" / "tipificacao_lt.py").read_text(encoding="utf-8")
    assert 'FT = {"T": "tsb", "TB": "tcb", "TE": "tsb", "TBE": "tcb", "S": "sap"}' in py


def _bloco(marca):
    """Texto do <sc-if value="{{ marca }}"> até o </sc-if> que o fecha."""
    texto = TELA.read_text(encoding="utf-8")
    ini = texto.index('<sc-if value="{{ ' + marca + ' }}">')
    pilha = 0
    for m in re.finditer(r"<sc-if |</sc-if>", texto[ini:]):
        pilha += 1 if m.group(0) == "<sc-if " else -1
        if pilha == 0:
            return texto[ini:ini + m.end()]
    raise AssertionError("sc-if sem fechamento: " + marca)


def test_perfil_da_linha_e_subaba_da_tipificacao():
    pais = _pais_dos_blocos()
    for aba in ("tipifAbaTorres", "tipifAbaPerfil"):
        assert aba in pais, aba
        assert "isTipif" in pais[aba] and "tipifTem" in pais[aba], f"{aba} fora da tela Tipificação: {pais[aba]}"
        outras = [p for p in pais[aba] if p in TELAS and p != "isTipif"] + [p for p in pais[aba] if p in ("tipifAbaTorres", "tipifAbaPerfil")]
        assert not outras, f"{aba} está dentro de {outras}"
    assert "{{ tipifPerfilSvg }}" in _bloco("tipifAbaPerfil")
    assert "{{ tipifRows }}" in _bloco("tipifAbaTorres") and "{{ tipifPagTxt }}" in _bloco("tipifAbaTorres")
    assert "{{ tipifRows }}" not in _bloco("tipifAbaPerfil")
    # filtros e contadores valem para as duas sub-abas da planilha: ficam fora delas, dentro de tipifTem
    tem = _bloco("tipifTem")
    for marca in ("{{ tipifEstSel }}", "{{ tipifTipoSel }}", "{{ tipifKpis }}"):
        assert marca in tem and marca not in _bloco("tipifAbaTorres") and marca not in _bloco("tipifAbaPerfil"), marca
    # a faixa de sub-abas (Dimensionadas, Torres, Perfil) fica sempre visível com uma tipificação escolhida
    assert "{{ tipifAbas }}" in _bloco("tipifMostraAbas") and "{{ tipifAbas }}" not in tem


def test_tipificacao_da_lt_escolhe_a_tipificacao_e_agrupa_as_dimensionadas():
    """Linha → Tipificação → Estrutura (23/12): a aba escolhe a tipificação; a planilha é guardada por tipificação."""
    v = _metodo("tipifVals")
    assert "tipifTipSel: this.sel(TP.id" in v and "(s.tipifLT || {})[TP.id]" in v
    assert "this.tipifImportar(e, TP.id)" in v and "this.tipifRemover(TP.id)" in v
    assert "{{ tipifTipSel }}" in TELA.read_text(encoding="utf-8")
    d = _metodo("tipifDimensionadas")
    assert "(t.tips || []).indexOf(TP.id) >= 0" in d and "r.tipId === TP.id" in d
    assert "{{ dimRows }}" in _bloco("tipifAbaDim")
    m = _metodo("migrarTipLinha")
    assert "linhaId" in m and "m.tipifLT = o" in m
    assert "this.migrarTipLinha(m)" in _metodo("restaurar")


def test_perfil_so_e_montado_com_a_subaba_visivel():
    v = _metodo("tipifVals")
    stub = v[:v.index("const ui = s.tipifUi")]
    for chave in ("tipifAbas: []", "tipifAbaTorres: false", "tipifAbaPerfil: false", "tipifPerfilSvg: null"):
        assert chave in stub, chave
    assert "ui.aba === 'perfil'" in v, "sub-aba guardada em tipifUi (estado de tela, não salvo)"
    assert re.search(r"abaPerfil \? this\.tipifPerfil\(", v), "SVG do perfil só quando a sub-aba Perfil está aberta"
    p = _metodo("tipifPerfil")
    for cor in ("#2563EB", "#7C3AED", "#D97706"):
        assert cor in p, cor
    assert "'data-dica'" in p and "z_terreno_m" in p and "<= 6" in p


def test_radar_na_tela_comparar():
    pais = _pais_dos_blocos()
    assert "temRadar" in pais and "isCmp" in pais["temRadar"], "radar fica na tela Comparar"
    bloco = _bloco("temRadar")
    for marca in ("{{ radarSvg }}", "{{ radarSolos }}", "{{ radarLeg }}", "{{ radarRows }}", "{{ radarEixosRows }}"):
        assert marca in bloco, marca
    v = _metodo("radarVals")
    # fora da tela Comparar (ou sem cálculo marcado) nada é montado
    stub = v[:v.index("const h = React.createElement")]
    assert "s.tela !== 'comparar'" in stub and "!sruns.length" in stub and "radarSvg: null" in stub
    for eixo in ("'Compressão'", "'Arrancamento'", "'Tombamento'", "'Cisalhamento (N2)'", "'Folga do stub'", "'Economia'"):
        assert eixo in v, eixo
    for cor in ("#2563EB", "#7C3AED", "#D97706", "#0EA5E9"):
        assert cor in v, cor
    assert "VMAX = 2" in v and "'data-dica'" in v and "strokeDasharray" in v
    assert "sigma_admissivel_kgf_cm2, r.sigma_solicitante_kgf_cm2" in v, "compressão do tubulão = σ adm ÷ σ sol"
    assert "r.N2_Vc_kgf + r.N2_Vsw_kgf, r.N2_Vd_kgf" in v, "cisalhamento da sapata = (Vc + Vsw) ÷ Vd"
    assert "this.stubRecob(run, solo)" in v and "stub / 100" in v
    assert "this.fsMinSolo(" in v and "this.geralSolo(" in v
    # valor ausente nunca vira NaN: ponto no centro e "—"
    assert "num(val) ? val : 0" in v and "x == null ? '—'" in v
    # solo escolhido é estado de tela: não vai no projeto salvo
    exclui = re.search(r"const \{(.*?)\.\.\.rest \}", _metodo("dadosProjeto")).group(1)
    assert "cmpSolo" in exclui
    assert "'cmpSolo'" in _metodo("restaurar")
    assert "const radar = this.radarVals(s, sruns, solosCmp)" in _metodo("renderVals0")


def test_bloco_chumbadores_por_furo_na_tela():
    """Como a planilha: mais de um chumbador por furo; em branco o motor escolhe (23/12)."""
    m = _metodo("montarEntradaNova")
    assert "geometrias[nome].barras_por_furo = Math.round(nb)" in m
    assert "'nb'" in _metodo("gradesNovas") and "Chumb./furo" in _metodo("gradesNovas")
