"""PDF entrega tabela como texto corrido; aqui as linhas de dados voltam a ter colunas."""

import re
from collections.abc import Iterable

_CABECALHO_DE_INFRACOES = "| Item | Código | Infração | Tipo |"
# Quadro da NR-28: "1.23, alínea "a" 107273-0 3 M". Parte das linhas não traz infração e tipo.
_LINHA_DE_INFRACAO = re.compile(
    r"(?P<item>.*?)\s*\b(?P<codigo>\d{6}-\d)(?:\s+(?P<infracao>\d)\s+(?P<tipo>[SM]))?"
)
_VALOR = re.compile(r"(?=.*\d)[\d.,%/≤≥<>=~()°xX\-–]+|I\d")
_MINIMO_DE_VALORES = 4
_INICIO_DE_FAIXA = re.compile(r"(Mais|Acima|Menos|Até) de", re.IGNORECASE)


def formatar_linhas_tabulares(linhas: Iterable[str]) -> list[str]:
    formatadas: list[str] = []
    for linha in linhas:
        infracao = _LINHA_DE_INFRACAO.fullmatch(linha)
        if infracao is None:
            formatadas.append(_formatar_valores(linha, formatadas))
            continue
        # Uma linha de texto pode ser o começo do item cujo código está na linha seguinte.
        item = infracao["item"] or _retomar_linha_de_texto(formatadas)
        formatadas.extend([_CABECALHO_DE_INFRACOES, _montar_infracao(item, infracao)])
    return _remover_cabecalhos_repetidos(formatadas)


def _retomar_linha_de_texto(formatadas: list[str]) -> str:
    if formatadas and not formatadas[-1].startswith("|"):
        return formatadas.pop()
    return "-"


def _montar_infracao(item: str, infracao: re.Match[str]) -> str:
    grau, tipo = infracao["infracao"] or "-", infracao["tipo"] or "-"
    return f"| {item} | {infracao['codigo']} | {grau} | {tipo} |"


def _formatar_valores(linha: str, formatadas: list[str]) -> str:
    valores = linha.split()
    if len(valores) < _MINIMO_DE_VALORES or not all(map(_VALOR.fullmatch, valores)):
        return linha
    if formatadas and _INICIO_DE_FAIXA.fullmatch(formatadas[-1]):
        valores[0] = f"{formatadas.pop()} {valores[0]}"
    return f"| {' | '.join(valores)} |"


def _remover_cabecalhos_repetidos(linhas: list[str]) -> list[str]:
    """Mantém só o cabeçalho que abre cada tabela."""
    return [
        linha
        for indice, linha in enumerate(linhas)
        if linha != _CABECALHO_DE_INFRACOES or indice == 0 or not linhas[indice - 1].startswith("|")
    ]
