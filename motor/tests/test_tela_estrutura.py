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
    assert "T: 'tsb', TB: 'tcb', S: 'sap'" in m
