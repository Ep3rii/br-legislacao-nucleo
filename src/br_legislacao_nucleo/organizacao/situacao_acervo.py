from collections.abc import Iterable, Sequence

from br_legislacao_nucleo.catalogo.norma_a_incluir import NormaAIncluir
from br_legislacao_nucleo.organizacao.listador_pendencias import listar_pendencias
from br_legislacao_nucleo.organizacao.qualidade_norma import QualidadeNorma
from br_legislacao_nucleo.organizacao.situacao_categoria import SituacaoCategoria
from br_legislacao_nucleo.organizacao.situacao_ente import SituacaoEnte

_ACERVO_SEM_ENTE = "acervo"


def agrupar_por_ente(
    qualidades: Sequence[QualidadeNorma], a_incluir: Sequence[NormaAIncluir]
) -> list[SituacaoEnte]:
    entes = {qualidade.ficha.ente for qualidade in qualidades} | {n.ente for n in a_incluir}
    return [
        SituacaoEnte(
            ente or _ACERVO_SEM_ENTE,
            _agrupar_por_categoria(
                [qualidade for qualidade in qualidades if qualidade.ficha.ente == ente],
                [norma for norma in a_incluir if norma.ente == ente],
            ),
        )
        for ente in sorted(entes, key=lambda ente: ente or "")
    ]


def _agrupar_por_categoria(
    qualidades: Sequence[QualidadeNorma], a_incluir: Sequence[NormaAIncluir]
) -> tuple[SituacaoCategoria, ...]:
    temas = {qualidade.ficha.tema for qualidade in qualidades} | {n.tema for n in a_incluir}
    categorias = (_resumir(tema, qualidades, a_incluir) for tema in temas)
    return tuple(sorted(categorias, key=lambda categoria: (-categoria.total, categoria.tema)))


def _resumir(
    tema: str, qualidades: Iterable[QualidadeNorma], a_incluir: Iterable[NormaAIncluir]
) -> SituacaoCategoria:
    do_tema = [qualidade for qualidade in qualidades if qualidade.ficha.tema == tema]
    return SituacaoCategoria(
        tema,
        feitas=tuple(q for q in do_tema if not listar_pendencias(q)),
        pendentes=tuple(q for q in do_tema if listar_pendencias(q)),
        a_incluir=tuple(norma for norma in a_incluir if norma.tema == tema),
    )
