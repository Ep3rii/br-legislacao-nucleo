"""A marca fica no lugar da redação riscada.

Sem ela, a nota "(Revogado pela Lei...)" que vem depois pareceria do dispositivo anterior, vigente.
"""

import re
from itertools import groupby

MARCA_DE_OMISSAO = "[redação revogada omitida]"
_MAXIMO_MARCAS_SEGUIDAS = 30
_INICIO_DA_MARCA = MARCA_DE_OMISSAO.removesuffix("]")
_MARCA = re.compile(re.escape(_INICIO_DA_MARCA) + r"(?:: [^\]]+)?\]")
_ROTULO = re.compile(
    r"Art\.\s*\d[\d.]*[º°]?(?:-[A-Z]+)?|§\s*\d+[º°]?(?:-[A-Z]+)?|Parágrafo único"
    r"|ANEXO\s+[IVXLCDM\d]+|[IVXLCDM]+(?=\s*[-–—])|[a-z]{1,2}\)|\d+(?:\.\d+)+",
    re.IGNORECASE,
)


def criar_marca(texto_riscado: str) -> str:
    """Nomeia o dispositivo omitido, para que uma busca por "Art. 27" ainda o encontre."""
    rotulo = _ROTULO.match(texto_riscado)
    return f"{_INICIO_DA_MARCA}: {rotulo.group()}]" if rotulo else MARCA_DE_OMISSAO


def comeca_com_marca(linha: str) -> bool:
    return linha.startswith(_INICIO_DA_MARCA)


def termina_com_marca(linha: str) -> bool:
    return linha.endswith("]") and _MARCA.search(linha, linha.rindex("[")) is not None


def remover_marcas(linha: str) -> str:
    return _MARCA.sub("", linha).strip()


def resumir_omissoes(paragrafos: list[str]) -> list[str]:
    """Uma tabela inteira riscada viraria centenas de marcas; ficam a primeira e a última."""
    resumidos: list[str] = []
    for so_marca, grupo in groupby(paragrafos, key=lambda texto: bool(_MARCA.fullmatch(texto))):
        seguidos = list(grupo)
        if so_marca and len(seguidos) > _MAXIMO_MARCAS_SEGUIDAS:
            seguidos = [seguidos[0], seguidos[-1]]
        resumidos.extend(seguidos)
    return resumidos
