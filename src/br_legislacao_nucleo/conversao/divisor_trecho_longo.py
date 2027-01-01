import re
from collections.abc import Iterator, Sequence

MAXIMO_CARACTERES_TRECHO = 6000
_FIM_DE_FRASE = re.compile(r"(?<=[.;:])\s+")


def dividir_trecho_longo(linhas: Sequence[str]) -> list[str]:
    """Agrupa as linhas em trechos que cabem em um resultado de busca, sem perder texto."""
    trechos: list[str] = []
    atual = ""
    for linha in _quebrar_linhas_gigantes(linhas):
        candidato = f"{atual}\n{linha}" if atual else linha
        if len(candidato) <= MAXIMO_CARACTERES_TRECHO:
            atual = candidato
            continue
        trechos.append(atual)
        atual = linha
    return [*trechos, atual] if atual else trechos


def _quebrar_linhas_gigantes(linhas: Sequence[str]) -> Iterator[str]:
    for linha in linhas:
        if len(linha) <= MAXIMO_CARACTERES_TRECHO:
            yield linha
            continue
        yield from _quebrar_em_frases(linha)


def _quebrar_em_frases(linha: str) -> Iterator[str]:
    for frase in _FIM_DE_FRASE.split(linha):
        # Sem pontuação que ajude, resta cortar por tamanho.
        for inicio in range(0, len(frase), MAXIMO_CARACTERES_TRECHO):
            yield frase[inicio : inicio + MAXIMO_CARACTERES_TRECHO]
