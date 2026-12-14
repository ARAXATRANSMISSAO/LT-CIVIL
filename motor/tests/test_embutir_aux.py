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
