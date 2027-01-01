from collections.abc import Sequence
from dataclasses import dataclass
from typing import TypeVar

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao

_Pagina = TypeVar("_Pagina")


@dataclass(frozen=True, slots=True)
class RecorteEdicao:
    """Delimita uma norma dentro de uma edição de Diário Oficial.

    As marcas são linhas inteiras: o índice da edição repete o título da norma, mas seguido do
    número da página. `fim` é a primeira linha do ato seguinte e não entra no recorte; quando
    termina em dois-pontos, como "Publicado por:", basta o começo da linha.
    """

    paginas: str | None = None
    inicio: str | None = None
    fim: str | None = None

    def selecionar_paginas(self, paginas: Sequence[_Pagina]) -> Sequence[_Pagina]:
        if self.paginas is None:
            return paginas
        primeira, ultima = (int(numero) for numero in self.paginas.split("-"))
        if ultima > len(paginas):
            raise ErroConversao(
                f"recorte pede as páginas {self.paginas}, mas o PDF tem {len(paginas)} páginas"
            )
        return paginas[primeira - 1 : ultima]

    def recortar_linhas(self, linhas: list[str]) -> list[str]:
        inicio = 0 if self.inicio is None else _achar(self.inicio, linhas, 0)
        fim = len(linhas) if self.fim is None else _achar_fim(self.fim, linhas, inicio + 1)
        return linhas[inicio:fim]


def _achar_fim(marca: str, linhas: list[str], a_partir_de: int) -> int:
    if not marca.endswith(":"):
        return _achar(marca, linhas, a_partir_de)
    inteira = next((linha for linha in linhas[a_partir_de:] if linha.startswith(marca)), marca)
    return _achar(inteira, linhas, a_partir_de)


def _achar(marca: str, linhas: list[str], a_partir_de: int) -> int:
    try:
        return linhas.index(marca, a_partir_de)
    except ValueError as erro:
        raise ErroConversao(f"linha {marca!r} do recorte não encontrada no PDF") from erro


EDICAO_INTEIRA = RecorteEdicao()
