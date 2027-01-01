from collections import defaultdict
from collections.abc import Iterable, Sequence

from br_legislacao_nucleo.organizacao.formatador_intervalos import formatar_intervalos
from br_legislacao_nucleo.organizacao.ligacao_norma import LigacaoNorma
from br_legislacao_nucleo.organizacao.qualidade_norma import QualidadeNorma
from br_legislacao_nucleo.organizacao.tipo_relacao import TipoRelacao

_APRESENTACAO = """# Pendências

O que falta ou ainda precisa de conferência em cada norma. Gerada pela coleta; não edite. Uma \
pendência não impede o uso do texto: ela diz onde olhar o original.
"""
# Quem alterou uma norma daqui já está incorporado ao texto e não é pendência.
_RELACOES_COM_NORMA_ALHEIA = {TipoRelacao.ALTERA, TipoRelacao.REVOGA, TipoRelacao.REGULAMENTA}


def gerar_pendencias(qualidades: Sequence[QualidadeNorma], ligacoes: Sequence[LigacaoNorma]) -> str:
    secoes = [_APRESENTACAO]
    for qualidade in qualidades:
        if itens := _listar_pendencias(qualidade):
            secoes.append(f"## {qualidade.ficha.titulo}\n\n" + _listar(itens))
    if ausentes := _listar_normas_ausentes(ligacoes):
        secoes.append(
            "## Normas ligadas a este acervo que ainda não estão nele\n\n"
            "São alteradas, revogadas ou regulamentadas por normas daqui.\n\n" + _listar(ausentes)
        )
    return "\n".join(secoes)


def _listar_pendencias(qualidade: QualidadeNorma) -> list[str]:
    itens = list(qualidade.ficha.pendencias)
    if qualidade.confianca is None:
        itens.append("Só o link oficial; o texto ainda não está aqui.")
    if qualidade.lacunas:
        itens.append(
            f"Artigos que não aparecem na sequência: {formatar_intervalos(qualidade.lacunas)}."
        )
    if qualidade.notas:
        itens.append(f"{qualidade.notas} nota(s) da transcrição com possível erro ou dúvida.")
    return itens


def _listar_normas_ausentes(ligacoes: Iterable[LigacaoNorma]) -> list[str]:
    origens: defaultdict[str, set[str]] = defaultdict(set)
    for ligacao in ligacoes:
        if ligacao.destino_id is None and ligacao.relacao in _RELACOES_COM_NORMA_ALHEIA:
            origens[ligacao.destino].add(f"{ligacao.origem_id} ({_descrever(ligacao.relacao)})")
    return [f"{destino}: {', '.join(sorted(origens[destino]))}" for destino in sorted(origens)]


def _descrever(relacao: TipoRelacao) -> str:
    return relacao.replace("_", " ")


def _listar(itens: Iterable[str]) -> str:
    return "\n".join(f"- {item}" for item in itens) + "\n"
