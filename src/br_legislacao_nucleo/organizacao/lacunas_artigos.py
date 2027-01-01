import re
from collections import defaultdict
from collections.abc import Iterable

_ANCORA_DE_ARTIGO = re.compile(
    r"[^#]+#(?:(?P<escopo>.+?)-)?art-(?P<numero>\d+)(?:-rep\d+|-parte-\d+)*$"
)


def encontrar_lacunas(ids: Iterable[str]) -> list[str]:
    """Números de artigo ausentes em cada sequência da norma, como "3" ou "adct 2".

    Uma lacuna é pista de texto perdido na leitura, mas também pode estar no original.
    """
    sequencias: defaultdict[str, set[int]] = defaultdict(set)
    for identificador in ids:
        if ancora := _ANCORA_DE_ARTIGO.match(identificador):
            sequencias[ancora["escopo"] or ""].add(int(ancora["numero"]))
    return [
        f"{escopo} {numero}".strip()
        for escopo, numeros in sequencias.items()
        for numero in _listar_ausentes(numeros)
    ]


def _listar_ausentes(numeros: set[int]) -> list[int]:
    """Quem altera outra lei traz artigos avulsos dela; aí quase tudo falta, e não há sequência."""
    ausentes = [numero for numero in range(1, max(numeros)) if numero not in numeros]
    return ausentes if len(ausentes) < len(numeros) else []
