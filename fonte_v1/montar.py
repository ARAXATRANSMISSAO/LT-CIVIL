"""Tela da primeira versão (index.html da raiz) em arquivo editável.

O index.html é um pacote exportado: a tela inteira (marcação + script da classe Component) fica num texto JSON na
linha do <script type="__bundler/template">. Este script tira esse texto para fonte_v1/tela.html e o devolve.

    python -X utf8 fonte_v1/montar.py --extrair    # index.html -> fonte_v1/tela.html
    python -X utf8 fonte_v1/montar.py              # fonte_v1/tela.html -> index.html
    python -X utf8 fonte_v1/montar.py --conferir   # sai com 1 se o index.html não corresponde à fonte
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HTML = RAIZ / "index.html"
FONTE = RAIZ / "fonte_v1" / "tela.html"
ESC = "<" + chr(92) + "u002F"          # o pacote escreve "</" como "<\u002F" dentro do JSON


def _linhas():
    texto = HTML.read_bytes().decode("utf-8")
    linhas = texto.split("\n")
    i = next(i for i, l in enumerate(linhas) if "__bundler/template" in l)
    j = next(j for j in range(i + 1, len(linhas)) if linhas[j].startswith('"'))
    return linhas, j


def codificar(template: str) -> str:
    return json.dumps(template, ensure_ascii=False).replace("</", ESC)


def extrair():
    linhas, j = _linhas()
    FONTE.write_bytes(json.loads(linhas[j].rstrip("\r")).encode("utf-8"))
    print("gravado", FONTE)


def montar(conferir=False):
    linhas, j = _linhas()
    fim = "\r" if linhas[j].endswith("\r") else ""
    nova = codificar(FONTE.read_bytes().decode("utf-8")) + fim
    if conferir:
        ok = linhas[j] == nova
        print("index.html confere com a fonte" if ok else "index.html desatualizado: rode fonte_v1/montar.py")
        sys.exit(0 if ok else 1)
    linhas[j] = nova
    HTML.write_bytes("\n".join(linhas).encode("utf-8"))
    print("gravado", HTML)


if __name__ == "__main__":
    if "--extrair" in sys.argv:
        extrair()
    else:
        montar("--conferir" in sys.argv)
