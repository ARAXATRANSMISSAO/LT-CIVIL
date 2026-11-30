"""Ponto único de entrada que a tela (Pyodide) chama."""
import contextlib
import io

from . import sapata, tubulao_com_base, tubulao_sem_base

MOTORES = {"sapata": sapata, "tubulao_sem_base": tubulao_sem_base, "tubulao_com_base": tubulao_com_base}


def verificar(entrada: dict) -> dict:
    """Modo "verificar geometria": a geometria digitada em `entrada` é só verificada (saída igual à da versão 1)."""
    with contextlib.redirect_stdout(io.StringIO()):
        return MOTORES[entrada["tipo"]].verificar(entrada)
