import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def test_embutidos_atualizado():
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "2.0/ferramentas/embutir.py", "--conferir"], cwd=RAIZ)
    assert r.returncode == 0


def test_embutidos_tem_pacote_e_logos():
    txt = (RAIZ / "2.0/app/embutidos.js").read_text(encoding="utf-8")
    for arq in ("fundacoes/api.py", "fundacoes/busca.py", "fundacoes/padrao_araxa.json"):
        assert f'"{arq}"' in txt
    assert '"araxa"' in txt and "def rodar" in txt   # logos + desenho_dxf


def test_referencia_v1_decodificada():
    ui = (RAIZ / "2.0/v1_referencia/ui.js").read_text(encoding="utf-8")
    assert "montarEntrada" in ui and "figurasRelatorio" in ui
