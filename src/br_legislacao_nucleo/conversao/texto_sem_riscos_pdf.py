from collections.abc import Iterator
from itertools import groupby
from typing import Any

from pdfplumber.page import Page

from br_legislacao_nucleo.conversao.marca_omissao import (
    MARCA_DE_OMISSAO,
    criar_marca,
    termina_com_marca,
)

# O pdfplumber descreve cada palavra como um dicionário de medidas.
Palavra = dict[str, Any]

_MAIORIA = 0.5


def montar_texto_sem_riscos(pagina: Page, riscadas: set[int]) -> str:
    """Relê a página palavra por palavra, com uma marca no lugar de cada trecho riscado."""
    letras_riscadas = {id(pagina.chars[posicao]) for posicao in riscadas}
    linhas: list[str] = []
    for palavras in _agrupar_em_linhas(pagina.extract_words(return_chars=True)):
        linha = _montar_linha(palavras, letras_riscadas)
        # A continuação do mesmo trecho riscado, na linha seguinte, não precisa de outra marca.
        if linhas and termina_com_marca(linhas[-1]):
            linha = linha.removeprefix(MARCA_DE_OMISSAO).strip()
        if linha:
            linhas.append(linha)
    return "\n".join(linhas)


def _agrupar_em_linhas(palavras: list[Palavra]) -> Iterator[list[Palavra]]:
    linha: list[Palavra] = []
    for palavra in palavras:
        if linha and not _mesma_linha(linha[-1], palavra):
            yield linha
            linha = []
        linha.append(palavra)
    if linha:
        yield linha


def _mesma_linha(anterior: Palavra, palavra: Palavra) -> bool:
    centro = (palavra["top"] + palavra["bottom"]) / 2
    return bool(anterior["top"] < centro < anterior["bottom"] and palavra["x0"] >= anterior["x0"])


def _montar_linha(palavras: list[Palavra], letras_riscadas: set[int]) -> str:
    textos: list[str] = []
    for riscado, trecho in groupby(
        palavras, key=lambda palavra: _esta_riscada(palavra, letras_riscadas)
    ):
        texto = " ".join(palavra["text"] for palavra in trecho)
        textos.append(criar_marca(texto) if riscado else texto)
    return " ".join(textos)


def _esta_riscada(palavra: Palavra, letras_riscadas: set[int]) -> bool:
    """Decide pela maioria: o risco desenhado costuma invadir ou poupar uma letra da borda."""
    letras = palavra["chars"]
    return sum(id(letra) in letras_riscadas for letra in letras) > _MAIORIA * len(letras)
