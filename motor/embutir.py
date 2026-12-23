"""Copia os motores de motor/*.py (inclusive o do desenho DXF), o relatório modelo/relatorio.js e o
gerador de DXF modelo/dxf.js para dentro do index.html.

O site busca primeiro motor/<arquivo>.py (quando está publicado ou servido
por um servidor local); se não conseguir (por exemplo, index.html aberto
direto do disco), usa a cópia embutida no próprio index.html. Rode este
script depois de alterar qualquer motor para manter as duas cópias iguais:

    python motor/embutir.py
"""
import base64
import gzip
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTORES = {
    "tubulao_sem_base.py": "MOTOR_TUBULAO_SEM_BASE",
    "tubulao_com_base.py": "MOTOR_TUBULAO_COM_BASE",
    "sapata.py": "MOTOR_SAPATA",
    "desenho_dxf.py": "MOTOR_DESENHO_DXF",
}
UUID_TIPIF = "7a1d0c55-71f0-4c1e-9b1a-71b0a1f1e0aa"
# motores com entrada própria no pacote (criada se não existir), como a tipificação: a tela os carrega por <script src="uuid">
MOTORES_NOVOS = {
    "bloco_ancorado.py": ("MOTOR_BLOCO_ANCORADO", "b1a0c0a7-2d1e-4b3a-9c5e-5a7f0b1c2d01"),
    "viga_l.py": ("MOTOR_VIGA_L", "b1a0c0a7-2d1e-4b3a-9c5e-5a7f0b1c2d02"),
}
# mesma lista de MOTORES.partes na tela (fonte_v1/tela.html)
PARTES = {
    "sapata.py": [
        "autores/_base.py",
        "autores/_maestro.py",
        "autores/sapata/compressao_terzaghi/calculo.py",
        "autores/sapata/deslizamento_sapata/calculo.py",
        "autores/sapata/arrancamento_biarez/calculo.py",
        "autores/sapata/tombamento_sapata/calculo.py",
        "autores/sapata/compressao_alonso/calculo.py"
    ],
    "tubulao_sem_base.py": [
        "autores/_base.py",
        "autores/_maestro.py",
        "autores/tubulao/estrutura_comum/calculo.py",
        "autores/tubulao_sem_base/compressao_terzaghi/calculo.py",
        "autores/tubulao_sem_base/tombamento_broms_planilha/calculo.py",
        "autores/tubulao_sem_base/arrancamento_biarez/calculo.py",
        "autores/tubulao/estribos_n2/calculo.py",
        "autores/tubulao/armadura_fuste_envoltoria/calculo.py",
        "autores/tubulao_sem_base/armadura_fuste_abaco/calculo.py",
        "autores/tombamento_cap15/comum/calculo.py",
        "autores/tombamento_cap15/broms_livro/calculo.py",
        "autores/tubulao/tombamento_broms_modificado/calculo.py",
        "autores/tubulao/compressao_alonso/calculo.py",
        "autores/tombamento_cap15/winkler/calculo.py",
        "busca/tubulao.py"
    ],
    "tubulao_com_base.py": [
        "autores/_base.py",
        "autores/_maestro.py",
        "autores/tubulao/estrutura_comum/calculo.py",
        "autores/tubulao_com_base/compressao_terzaghi/calculo.py",
        "autores/tubulao_com_base/tombamento_broms_planilha/calculo.py",
        "autores/tubulao_com_base/arrancamento_biarez/calculo.py",
        "autores/tubulao/estribos_n2/calculo.py",
        "autores/tubulao/armadura_fuste_envoltoria/calculo.py",
        "autores/tubulao_com_base/armadura_fuste_abaco/calculo.py",
        "autores/tombamento_cap15/comum/calculo.py",
        "autores/tombamento_cap15/broms_livro/calculo.py",
        "autores/tubulao/tombamento_broms_modificado/calculo.py",
        "autores/tubulao/compressao_alonso/calculo.py",
        "autores/tombamento_cap15/winkler/calculo.py",
        "busca/tubulao.py"
    ],
    "bloco_ancorado.py": [
        "autores/_base.py",
        "autores/_maestro.py",
        "autores/bloco_ancorado/compressao_rocha/calculo.py",
        "autores/bloco_ancorado/arrancamento_chumbadores/calculo.py",
        "autores/bloco_ancorado/deslizamento_atrito/calculo.py"
    ],
    "viga_l.py": [
        "autores/_base.py",
        "autores/_maestro.py",
        "autores/viga_l/arrancamento_grenoble/calculo.py",
        "autores/viga_l/lateral_rankine/calculo.py",
        "autores/viga_l/lateral_tensao_admissivel/calculo.py"
    ],
}


def _codigo(arq):
    with open(os.path.join(RAIZ, "motor", arq), encoding="utf-8") as f:
        codigo = f.read()
    # autores em arquivos próprios (cada autor um código): entram antes do motor, como faz a página
    if PARTES.get(arq):
        partes = []
        for p in PARTES[arq]:
            with open(os.path.join(RAIZ, "motor", p), encoding="utf-8") as f:
                partes.append(f.read())
        codigo = chr(10).join(partes) + chr(10) + "PARTES_CARREGADAS = True" + chr(10) + codigo
    return codigo


def main():
    caminho = os.path.join(RAIZ, "index.html")
    with open(caminho, encoding="utf-8") as f:
        linhas = f.read().split("\n")
    i = next(n for n, l in enumerate(linhas) if l.startswith('{"') and '"compressed"' in l)
    manifesto = json.loads(linhas[i])
    for arq, glob in MOTORES.items():
        chave = next(k for k, v in manifesto.items() if v["mime"].endswith("javascript")
                     and gzip.decompress(base64.b64decode(v["data"])).startswith(f"// Gerado a partir de {arq}".encode()))
        codigo = _codigo(arq)
        js = f"// Gerado a partir de {arq} — não editar à mão\nwindow.{glob} = {json.dumps(codigo, ensure_ascii=False)};\n"
        manifesto[chave]["data"] = base64.b64encode(gzip.compress(js.encode("utf-8"), mtime=0)).decode()
        print(f"{arq} -> {chave}")
    # relatório (memória de cálculo): o arquivo inteiro é o script
    chave = next(k for k, v in manifesto.items() if v["mime"].endswith("javascript")
                 and gzip.decompress(base64.b64decode(v["data"])).startswith("// Memória de cálculo".encode()))
    with open(os.path.join(RAIZ, "modelo", "relatorio.js"), encoding="utf-8") as f:
        manifesto[chave]["data"] = base64.b64encode(gzip.compress(f.read().encode("utf-8"), mtime=0)).decode()
    print(f"relatorio.js -> {chave}")
    # desenhos em DXF: o gerador em JavaScript (a geração do arquivo fica no motor Python, com a ezdxf)
    chave = next(k for k, v in manifesto.items() if v["mime"].endswith("javascript")
                 and gzip.decompress(base64.b64decode(v["data"])).startswith(("// dxf-writer".encode(), "// Desenhos de fundação".encode())))
    with open(os.path.join(RAIZ, "modelo", "dxf.js"), encoding="utf-8") as f:
        manifesto[chave]["data"] = base64.b64encode(gzip.compress(f.read().encode("utf-8"), mtime=0)).decode()
    print(f"dxf.js -> {chave}")
    # motor auxiliar da tipificação da LT: entrada própria (criada se não existir)
    arq = "tipificacao_lt.py"
    with open(os.path.join(RAIZ, "motor", arq), encoding="utf-8") as f:
        codigo = f.read()
    js = f"// Gerado a partir de {arq} — não editar à mão\nwindow.MOTOR_TIPIFICACAO_LT = {json.dumps(codigo, ensure_ascii=False)};\n"
    manifesto.setdefault(UUID_TIPIF, {"mime": "application/javascript", "compressed": True})
    manifesto[UUID_TIPIF]["data"] = base64.b64encode(gzip.compress(js.encode("utf-8"), mtime=0)).decode()
    print(f"{arq} -> {UUID_TIPIF}")
    for arq, (glob, uuid) in MOTORES_NOVOS.items():
        js = f"// Gerado a partir de {arq} — não editar à mão\nwindow.{glob} = {json.dumps(_codigo(arq), ensure_ascii=False)};\n"
        manifesto.setdefault(uuid, {"mime": "application/javascript", "compressed": True})
        manifesto[uuid]["data"] = base64.b64encode(gzip.compress(js.encode("utf-8"), mtime=0)).decode()
        print(f"{arq} -> {uuid}")
    linhas[i] = json.dumps(manifesto)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))


if __name__ == "__main__":
    main()
