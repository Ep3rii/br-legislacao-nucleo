import re
from collections.abc import Iterable, Sequence

from br_legislacao_nucleo.organizacao.citacao_em_contexto import CitacaoEmContexto
from br_legislacao_nucleo.organizacao.tipo_relacao import TipoRelacao

Padrao = tuple[TipoRelacao, re.Pattern[str]]


def _compilar(*padroes: tuple[TipoRelacao, str]) -> Sequence[Padrao]:
    return [(relacao, re.compile(padrao, re.IGNORECASE)) for relacao, padrao in padroes]


_MARCA_DE_OMISSAO = re.compile(r"\[redação revogada omitida[^\]]*\]")
# A ordem importa: "redação dada pela Lei X" também contém palavras de alteração.
_ANTES_DA_CITACAO = _compilar(
    (TipoRelacao.REVOGADA_POR, r"revogad[oa]s?\s+(?:tacitamente\s+)?(?:pel[oa]|[-–])"),
    (
        TipoRelacao.ALTERADA_POR,
        r"(?:dad[oa]|alterad[oa]s?|modificad[oa]s?|acrescid[oa]s?|acrescentad[oa]s?"
        r"|incluíd[oa]s?|inserid[oa]s?)\s+pel[oa]|\((?:NR|AC)\b(?!\))",
    ),
    (TipoRelacao.REVOGA, r"\brevoga(?:d[oa]s?|m|-se|m-se|ndo)?\b"),
    (
        TipoRelacao.ALTERA,
        r"\baltera(?:d[oa]s?|m|-se|m-se|ção|ções)?\b|\bacresc(?:e|ent|id)\w*"
        r"|\bincluíd[oa]s?\b|nova redação|\bmodifica\b",
    ),
    (TipoRelacao.REGULAMENTA, r"\bregulament(?:a|ando)\s+(?:[oa]s?\s|dispositivos)"),
)
_DEPOIS_DA_CITACAO = _compilar(
    (TipoRelacao.ALTERA, r"passam?\s+a\s+(?:vigorar|ter|viger)|fica\w*\s+(?:alterad|acrescid)"),
    (TipoRelacao.REVOGA, r"fica\w*\s+revogad"),
)
_EM_LISTA = re.compile(r"[\s,;]*(?:e\s+)?(?:(?:[oa]s?|d[oa]s?)\s+)?$")


def classificar_relacoes(citacoes: Iterable[CitacaoEmContexto]) -> list[TipoRelacao]:
    """Lê o verbo mais próximo de cada citação; numa lista de leis, vale o verbo da primeira."""
    relacoes: list[TipoRelacao] = []
    for citacao in citacoes:
        if relacoes and _EM_LISTA.fullmatch(citacao.antes):
            relacoes.append(relacoes[-1])
        else:
            relacoes.append(_classificar(citacao))
    return relacoes


def _classificar(citacao: CitacaoEmContexto) -> TipoRelacao:
    antes = _MARCA_DE_OMISSAO.sub("", citacao.antes)
    return (
        _procurar(_ANTES_DA_CITACAO, antes)
        or _procurar(_DEPOIS_DA_CITACAO, citacao.depois)
        or TipoRelacao.CITA
    )


def _procurar(padroes: Iterable[Padrao], texto: str) -> TipoRelacao | None:
    return next((relacao for relacao, padrao in padroes if padrao.search(texto)), None)
