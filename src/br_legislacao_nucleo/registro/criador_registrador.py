import logging
import sys

from br_legislacao_nucleo.registro.formatador_log_json import FormatadorLogJson


def criar_registrador_json(nome: str) -> logging.Logger:
    registrador = logging.getLogger(nome)
    if registrador.handlers:
        return registrador
    saida = logging.StreamHandler(sys.stderr)
    saida.setFormatter(FormatadorLogJson())
    registrador.addHandler(saida)
    registrador.setLevel(logging.INFO)
    registrador.propagate = False
    return registrador
