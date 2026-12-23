import base64, gzip, json, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UUID = "7a1d0c55-71f0-4c1e-9b1a-71b0a1f1e0aa"


def _ler(rel):
    with open(os.path.join(RAIZ, rel), encoding="utf-8") as f:
        return f.read()


def _manifesto():
    for l in _ler("index.html").split("\n"):
        if l.startswith('{"') and '"compressed"' in l:
            return json.loads(l)
    raise AssertionError("manifesto não encontrado")


def test_entrada_do_motor_tipificacao():
    m = _manifesto()
    assert UUID in m
    js = gzip.decompress(base64.b64decode(m[UUID]["data"])).decode("utf-8")
    assert js.startswith("// Gerado a partir de tipificacao_lt.py")
    achado = re.search(r"window\.MOTOR_TIPIFICACAO_LT = (.*);\n$", js, re.S)
    assert json.loads(achado.group(1)) == _ler("motor/tipificacao_lt.py")


def test_script_no_template_uma_vez():
    assert _ler("fonte_v1/tela.html").count(f'<script src="{UUID}"></script>') == 1
    assert _ler("index.html").count(f'<script src=\\"{UUID}\\">') == 1  # template dentro de JSON


# bloco ancorado e viga L: entradas próprias no pacote (como a tipificação), com os autores juntados antes do motor
NOVOS = {"bloco_ancorado.py": ("MOTOR_BLOCO_ANCORADO", "b1a0c0a7-2d1e-4b3a-9c5e-5a7f0b1c2d01"),
         "viga_l.py": ("MOTOR_VIGA_L", "b1a0c0a7-2d1e-4b3a-9c5e-5a7f0b1c2d02")}


def _partes_do_motor(arq):
    m = re.search(r"^PARTES = (\[.*?\])", _ler("motor/" + arq), re.S | re.M)
    return json.loads(m.group(1).replace("'", '"'))


def test_entradas_dos_motores_novos():
    m = _manifesto()
    for arq, (glob, uuid) in NOVOS.items():
        js = gzip.decompress(base64.b64decode(m[uuid]["data"])).decode("utf-8")
        assert js.startswith("// Gerado a partir de " + arq)
        codigo = json.loads(re.search(r"window\." + glob + r" = (.*);\n$", js, re.S).group(1))
        esperado = "\n".join(_ler("motor/" + p) for p in _partes_do_motor(arq)) + "\nPARTES_CARREGADAS = True\n" + _ler("motor/" + arq)
        assert codigo == esperado, arq


def test_scripts_e_partes_dos_motores_novos_na_tela():
    tela = _ler("fonte_v1/tela.html")
    for arq, (glob, uuid) in NOVOS.items():
        assert tela.count(f'<script src="{uuid}"></script>') == 1
        assert _ler("index.html").count(f'<script src=\\"{uuid}\\">') == 1
        # a lista de autores da tela (MOTORES.partes) é a mesma do motor: sem isso a página roda sem algum autor
        k = {"bloco_ancorado.py": "BA", "viga_l.py": "VL"}[arq]
        lista = json.loads(re.search(r"\b" + k + r" = (\[[^\]]*\])", tela).group(1))
        assert lista == _partes_do_motor(arq), arq
        assert f"arq: '{arq}', glob: '{glob}'" in tela
