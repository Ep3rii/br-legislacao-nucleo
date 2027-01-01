"""Redação revogada aparece riscada no PDF; o risco é um desenho, invisível a quem só lê texto."""

from collections.abc import Iterator
from itertools import groupby
from typing import Any

from pdfplumber.page import Page

# O pdfplumber descreve cada letra e cada traço como um dicionário de medidas.
Desenho = dict[str, Any]

_ESPESSURA_MAXIMA = 2
_LARGURA_MINIMA = 3
# Frações da altura da letra, de cima para baixo: acima disso é borda; abaixo, sublinhado.
_FAIXA_DO_RISCO = (0.3, 0.78)


def localizar_letras_riscadas(pagina: Page) -> set[int]:
    """Devolve a posição de cada letra riscada em `pagina.chars`."""
    tracos = list(_listar_tracos_horizontais(pagina))
    if not tracos:
        return set()
    return {
        posicao
        for posicao, letra in enumerate(pagina.chars)
        if letra["text"].strip() and any(_atravessa(traco, letra) for traco in tracos)
    }


def contar_trechos(pagina: Page, riscadas: set[int]) -> int:
    """Letras riscadas em sequência, ignorados os espaços, formam um só trecho."""
    visiveis = (posicao for posicao, letra in enumerate(pagina.chars) if letra["text"].strip())
    return sum(eh_risco for eh_risco, _ in groupby(visiveis, key=riscadas.__contains__))


def _listar_tracos_horizontais(pagina: Page) -> Iterator[Desenho]:
    for desenho in (*pagina.rects, *pagina.lines):
        espessura = desenho["bottom"] - desenho["top"]
        if espessura < _ESPESSURA_MAXIMA and desenho["x1"] - desenho["x0"] > _LARGURA_MINIMA:
            yield desenho


def _atravessa(traco: Desenho, letra: Desenho) -> bool:
    centro = (letra["x0"] + letra["x1"]) / 2
    if not traco["x0"] <= centro <= traco["x1"]:
        return False
    altura_do_traco = (traco["top"] + traco["bottom"]) / 2
    inicio, fim = (letra["top"] + fracao * letra["height"] for fracao in _FAIXA_DO_RISCO)
    return bool(inicio < altura_do_traco < fim)
