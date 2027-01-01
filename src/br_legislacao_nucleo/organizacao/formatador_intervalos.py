from collections.abc import Sequence

_MENOR_INTERVALO = 3


def formatar_intervalos(artigos: Sequence[str]) -> str:
    """Resume "5, 6, 7" em "5 a 7" para a lista de artigos ausentes caber na tabela."""
    grupos: list[list[str]] = []
    for artigo in artigos:
        if grupos and _segue(grupos[-1][-1], artigo):
            grupos[-1].append(artigo)
        else:
            grupos.append([artigo])
    return ", ".join(map(_descrever, grupos)) or "-"


def _segue(anterior: str, artigo: str) -> bool:
    return anterior.isdigit() and artigo.isdigit() and int(artigo) == int(anterior) + 1


def _descrever(grupo: list[str]) -> str:
    return f"{grupo[0]} a {grupo[-1]}" if len(grupo) >= _MENOR_INTERVALO else ", ".join(grupo)
