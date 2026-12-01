"""Gera 2.0/app/embutidos.js: o pacote Python, o desenho DXF e os logos dentro de um script JS.

    python 2.0/ferramentas/embutir.py              # grava
    python 2.0/ferramentas/embutir.py --conferir   # sai com 1 se o arquivo estiver desatualizado

Aberta por file://, a página não consegue buscar arquivos .py; por isso o código vai embutido
(mesmo mecanismo da versão 1). Rode depois de alterar qualquer arquivo de 2.0/motor/fundacoes/.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PACOTE = RAIZ / "2.0" / "motor" / "fundacoes"
DESTINO = RAIZ / "2.0" / "app" / "embutidos.js"


def gerar() -> str:
    py = {f"fundacoes/{p.name}": p.read_text(encoding="utf-8")
          for p in sorted(PACOTE.iterdir()) if p.suffix in (".py", ".json")}
    dados = {
        "py": py,
        "desenho_dxf": (RAIZ / "motor" / "desenho_dxf.py").read_text(encoding="utf-8"),
        "logos": json.loads((RAIZ / "2.0" / "v1_referencia" / "logos.json").read_text(encoding="utf-8")),
    }
    return ("// GERADO por 2.0/ferramentas/embutir.py — não editar à mão\n"
            "window.F2_EMBUTIDOS = " + json.dumps(dados, ensure_ascii=False, indent=0) + ";\n")


def main():
    txt = gerar()
    if "--conferir" in sys.argv:
        atual = DESTINO.read_text(encoding="utf-8") if DESTINO.exists() else ""
        normal = lambda s: s.replace(chr(13) + chr(10), chr(10))  # git no Windows pode trocar LF por CRLF
        if normal(atual) != normal(txt):
            print("embutidos.js desatualizado: rode python 2.0/ferramentas/embutir.py")
            return 1
        return 0
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(txt, encoding="utf-8", newline="\n")
    print("gravado", DESTINO, len(txt), "caracteres")
    return 0


if __name__ == "__main__":
    sys.exit(main())
