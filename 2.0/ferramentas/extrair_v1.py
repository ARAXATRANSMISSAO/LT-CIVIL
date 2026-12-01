"""Decodifica a tela da versão 1 (index.html, exportado e compactado) para consulta.

    python 2.0/ferramentas/extrair_v1.py

Grava em 2.0/v1_referencia/:
  - ui.js       o script da tela (class Component extends DCLogic …), legível
  - logos.json  window.LOGOS_RELATORIO (eletrobras, ccee, araxa — PNG em data-URL)
Só lê o index.html; nada é alterado.
"""
import base64
import gzip
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "2.0" / "v1_referencia"


def main():
    linhas = (RAIZ / "index.html").read_text(encoding="utf-8").split("\n")
    i_tpl = next(i for i, l in enumerate(linhas) if "__bundler/template" in l)
    j = next(j for j in range(i_tpl, len(linhas)) if linhas[j].startswith('"'))
    template = json.loads(linhas[j])
    ini = template.index("class Component extends DCLogic")
    fim = template.index("</script>", ini)
    SAIDA.mkdir(parents=True, exist_ok=True)
    (SAIDA / "ui.js").write_text("// Decodificado de index.html (v1) por 2.0/ferramentas/extrair_v1.py — só consulta\n"
                                 + template[ini:fim], encoding="utf-8")
    manifesto = json.loads(next(l for l in linhas if l.startswith('{"') and '"compressed"' in l))
    for v in manifesto.values():
        dado = base64.b64decode(v["data"])
        if v.get("compressed"):
            dado = gzip.decompress(dado)
        txt = dado.decode("utf-8", "ignore")
        if "LOGOS_RELATORIO" in txt:
            m = re.search(r"LOGOS_RELATORIO\s*=\s*(\{.*\})\s*;?\s*$", txt.strip(), re.S)
            logos = json.loads(m.group(1))
            (SAIDA / "logos.json").write_text(json.dumps(logos, ensure_ascii=False), encoding="utf-8")
            break
    else:
        raise SystemExit("LOGOS_RELATORIO não encontrado no manifesto")
    print("ui.js e logos.json gravados em", SAIDA)


if __name__ == "__main__":
    main()
