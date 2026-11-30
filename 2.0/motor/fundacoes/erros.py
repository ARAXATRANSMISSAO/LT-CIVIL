"""Situações de cálculo em que uma geometria não pode ser aceita.

`NaoAtende` herda de ValueError para que o modo "verificar geometria" continue
mostrando a mesma mensagem da versão 1 ("ValueError: ...").
"""

CODIGOS = {
    "fora_abaco",            # ponto fora do ábaco de flexo-compressão / contato
    "as_maior_8",            # armadura longitudinal acima de 8 % da seção
    "esbeltez_90",           # λ > 90 sem método de 2ª ordem habilitado
    "estribo_nao_atende",    # nenhuma combinação de estribos atende
    "metodo_nao_disponivel", # caso fora do modelo implementado (solo coesivo, D ≥ Dc, L < 1,5 Db…)
    "fora_tabela_contato",   # excentricidade fora da tabela de contato parcial
    "fora_tabela_kc",        # seção fora da tabela kc/ks
    "geometria_invalida",    # geometria incoerente (base menor que o fuste, borda sem cobrimento…)
    "fuste_curto",           # fuste menor que os trechos fixos de estribos
}


class NaoAtende(ValueError):
    def __init__(self, codigo: str, mensagem: str, detalhe: dict | None = None):
        if codigo not in CODIGOS:
            raise KeyError(f"código desconhecido: {codigo}")
        super().__init__(mensagem)
        self.codigo = codigo
        self.detalhe = detalhe or {}


def nome_do_erro(ex: Exception) -> str:
    """Nome mostrado em `erros` no modo verificar (igual ao da versão 1)."""
    return "ValueError" if isinstance(ex, NaoAtende) else type(ex).__name__
