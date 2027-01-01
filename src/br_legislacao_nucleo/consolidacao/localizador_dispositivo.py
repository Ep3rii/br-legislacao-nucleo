import re
from collections.abc import Sequence

from br_legislacao_nucleo.conversao.classificador_blocos import identificar_tipo_bloco
from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco

_NIVEIS = {
    TipoBloco.ARTIGO: 1,
    TipoBloco.TITULO_TABELA: 1,
    TipoBloco.PARAGRAFO: 2,
    TipoBloco.INCISO: 3,
    TipoBloco.ALINEA: 4,
    TipoBloco.ITEM: 5,
}
_NIVEL_SUBITEM = 5
_SUBITEM = re.compile(r"\d+\s*(?:[-–]|\))\s")


def medir_nivel(linha: str) -> int | None:
    """Profundidade do dispositivo na hierarquia da lei; 0 para divisões, None para continuação."""
    tipo = identificar_tipo_bloco(linha)
    if tipo.eh_divisao:
        return 0
    return _NIVEL_SUBITEM if _SUBITEM.match(linha) else _NIVEIS.get(tipo)


def localizar_artigo(linhas: Sequence[str], artigo: str) -> range | None:
    if not artigo:
        return range(len(linhas))
    padrao = re.compile(rf"Art\.\s*{re.escape(artigo)}º?(?!\w|-\w)")
    return _localizar(linhas, range(len(linhas)), padrao)


def localizar_dispositivo(
    linhas: Sequence[str], artigo: range, caminho: Sequence[str]
) -> range | None:
    """Desce pelo caminho; cada passo é procurado só dentro do bloco do anterior."""
    bloco: range | None = artigo
    for rotulo in caminho:
        if bloco is None:
            return None
        bloco = _localizar(linhas, bloco, re.compile(rf"{re.escape(rotulo)}(?!\w|\.\w|-[A-Z]\b)"))
    return bloco


def _localizar(linhas: Sequence[str], busca: range, padrao: re.Pattern[str]) -> range | None:
    inicio = next((i for i in busca if padrao.match(linhas[i])), None)
    if inicio is None:
        return None
    nivel = medir_nivel(linhas[inicio])
    if nivel is None:
        return range(inicio, inicio + 1)
    fim = next((i for i in range(inicio + 1, busca.stop) if _encerra(linhas[i], nivel)), busca.stop)
    return range(inicio, fim)


def _encerra(linha: str, nivel: int) -> bool:
    outro = medir_nivel(linha)
    return outro is not None and outro <= nivel
