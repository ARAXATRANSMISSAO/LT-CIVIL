# =====================================================================
# MAESTRO GENÉRICO DOS AUTORES — roda os autores registrados de um tipo de fundação e escolhe o padrão.
# Concatenado (navegador) ou exec'ado (local) no mesmo espaço global dos motores, logo depois de _base.py;
# pode ser executado mais de uma vez. Não conhece nenhum tipo de fundação (montar_pacote e pesos ficam em cada motor).
# =====================================================================
import dataclasses


def _dados(o) -> dict:
    # dataclasses.asdict + todas as @property da classe (valores derivados que os autores usam).
    d = dataclasses.asdict(o)
    for nome, attr in vars(type(o)).items():
        if isinstance(attr, property):
            d[nome] = getattr(o, nome)
    return d


class ErroAutor(RuntimeError):
    # Erro do autor padrão: carrega o texto original ("Tipo: mensagem") para sair em erros[solo] sem prefixo extra.
    pass


def rodar_autores(tipo: str, esforco: str, pacote: dict, pos_n1: bool | None = None) -> dict:
    # {id: resultado} dos autores registrados do esforço; erro do autor padrão (o que padrao() escolhe) aborta o solo.
    # pos_n1=False roda só os que não precisam de dado estrutural; True, só os que precisam (depois da N1).
    resultados = {}
    for meta in autores_de(tipo, esforco):
        if pos_n1 is not None and bool(meta.get("precisa")) != pos_n1:
            continue
        resultados[meta["id"]] = executar(meta, pacote)
    escolhido = padrao(resultados, pacote.get("opcoes"))
    if escolhido and escolhido.get("erro"):
        raise ErroAutor(escolhido["erro"])
    return resultados


def padrao(resultados_esforco: dict, opcoes: dict | None = None) -> dict | None:
    # Resultado do autor padrão; para N1 (armadura_fuste), o que bate com opcoes.metodo_n1.
    metodo = (opcoes or {}).get("metodo_n1")
    if metodo:
        for r in resultados_esforco.values():
            a = r.get("autor", {})
            if a.get("esforco") == "armadura_fuste" and a.get("id", "").endswith(f".armadura_fuste.{metodo}"):
                return r
    for r in resultados_esforco.values():
        if r.get("autor", {}).get("padrao"):
            return r
    return None


# Chaves grandes do detalhe da N1 que a linha do solo já guarda: ficam só na linha (a saída vai para o autosave da tela).
_DETALHE_PESADO = ("mxmy_n1", "alternativas_n1", "envoltoria_n1")


def _guardar_autores(autores):
    # Resultado dos autores como vai na saída: sem `campos` (já copiados para a linha pelo padrão) e com o
    # detalhe da N1 sem as listas grandes. Usar só depois de todo linha.update(...["campos"]).
    for esf, res in autores.items():
        for r in res.values():
            r.pop("campos", None)
            d = r.get("detalhe")
            if esf == "armadura_fuste" and isinstance(d, dict):
                r["detalhe"] = {k: v for k, v in d.items() if k not in _DETALHE_PESADO}
    return autores
