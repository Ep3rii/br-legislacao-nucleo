import json
from collections.abc import Mapping

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao


def ler_objeto_json(corpo: bytes, origem: str) -> Mapping[str, object]:
    try:
        objeto: object = json.loads(corpo)
    except ValueError as erro:
        raise ErroConversao(f"{origem}: esperado JSON; recebido {corpo[:60]!r}") from erro
    return como_objeto(objeto)


def como_objeto(valor: object) -> Mapping[str, object]:
    return valor if isinstance(valor, dict) else {}


def como_lista_de_objetos(valor: object) -> list[Mapping[str, object]]:
    """As APIs do Congresso trocam a lista por um objeto quando há um único elemento."""
    elementos = valor if isinstance(valor, list) else [valor]
    return [elemento for elemento in elementos if isinstance(elemento, dict)]
