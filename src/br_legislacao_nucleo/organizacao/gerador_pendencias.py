from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence

from br_legislacao_nucleo.organizacao.formatador_tabela import formatar_tabela
from br_legislacao_nucleo.organizacao.ligacao_norma import LigacaoNorma
from br_legislacao_nucleo.organizacao.listador_pendencias import (
    listar_observacoes,
    listar_pendencias,
)
from br_legislacao_nucleo.organizacao.nomeador import contar, nomear
from br_legislacao_nucleo.organizacao.qualidade_norma import QualidadeNorma
from br_legislacao_nucleo.organizacao.situacao_categoria import SituacaoCategoria
from br_legislacao_nucleo.organizacao.situacao_ente import SituacaoEnte
from br_legislacao_nucleo.organizacao.tipo_relacao import TipoRelacao

_APRESENTACAO = """# Pendências

O que está feito e o que falta, por categoria. Gerada pela coleta; não edite.

- **Feita:** o texto está aqui e não há nada conhecido a completar.
- **Pendente:** falta uma parte, como um anexo ou uma alteração posterior, ou a norma inteira. O \
que já está publicado pode ser usado; a pendência diz onde olhar o original.
"""
# Quem alterou uma norma daqui já está incorporado ao texto e não é pendência.
_RELACOES_COM_NORMA_ALHEIA = {TipoRelacao.ALTERA, TipoRelacao.REVOGA, TipoRelacao.REGULAMENTA}


def gerar_pendencias(
    situacoes: Sequence[SituacaoEnte], ligacoes: Sequence[LigacaoNorma], nomes: Mapping[str, str]
) -> str:
    secoes = [_APRESENTACAO, *(_descrever_ente(situacao, nomes) for situacao in situacoes)]
    if observacoes := _listar_observacoes(situacoes):
        secoes.append(
            "## Observações\n\nCuidados de leitura; não há nada a fazer.\n\n"
            + formatar_tabela(("Norma", "Observação"), observacoes)
        )
    if ausentes := _listar_normas_ausentes(ligacoes):
        secoes.append(
            "## Normas ligadas a este acervo que ainda não estão nele\n\n"
            "São alteradas, revogadas ou regulamentadas por normas daqui e não entram na conta "
            "acima.\n\n" + formatar_tabela(("Norma", "Ligada por"), ausentes)
        )
    return "\n".join(secoes)


def nomear_grafico(situacao: SituacaoEnte) -> str:
    return f"grafico-{situacao.ente}.svg"


def _descrever_ente(situacao: SituacaoEnte, nomes: Mapping[str, str]) -> str:
    nome = nomear(situacao.ente, nomes)
    resumo = f"{contar(situacao.feitas, 'feita')} e {contar(situacao.pendentes, 'pendente')}"
    linhas = [
        (nomear(c.tema, nomes), str(len(c.feitas)), str(c.total_pendentes), str(c.total))
        for c in situacao.categorias
    ]
    return "\n".join([
        f"## {nome}\n",
        f"![{nome}: {resumo}]({nomear_grafico(situacao)})\n",
        formatar_tabela(("Categoria", "Feitas", "Pendentes", "Total"), linhas),
        *(_descrever_categoria(categoria, nomes) for categoria in situacao.categorias),
    ])  # fmt: skip


def _descrever_categoria(categoria: SituacaoCategoria, nomes: Mapping[str, str]) -> str:
    partes = [
        f"### {nomear(categoria.tema, nomes)}: "
        f"{len(categoria.feitas)} de {contar(categoria.total, 'feita')}\n"
    ]
    if faltas := [
        *((_ligar(q), " ".join(listar_pendencias(q))) for q in categoria.pendentes),
        *((f"{n.norma} (fora do acervo)", n.motivo) for n in categoria.a_incluir),
    ]:
        partes.append(formatar_tabela(("Pendente", "O que falta"), faltas))
    if categoria.feitas:
        itens = "\n".join(f"- {_ligar(qualidade)}" for qualidade in categoria.feitas)
        partes.append(
            f"<details><summary>{contar(len(categoria.feitas), 'feita').capitalize()}</summary>"
            f"\n\n{itens}\n\n</details>\n"
        )
    return "\n".join(partes)


def _ligar(qualidade: QualidadeNorma) -> str:
    ficha = qualidade.ficha
    if qualidade.confianca is None:
        return f"[{ficha.titulo}]({ficha.url_oficial})"
    return f"[{ficha.titulo}](../textos/markdown/{ficha.caminho.as_posix()}.md)"


def _listar_observacoes(situacoes: Iterable[SituacaoEnte]) -> list[tuple[str, str]]:
    return [
        (_ligar(qualidade), " ".join(itens))
        for situacao in situacoes
        for categoria in situacao.categorias
        for qualidade in (*categoria.feitas, *categoria.pendentes)
        if (itens := listar_observacoes(qualidade))
    ]


def _listar_normas_ausentes(ligacoes: Iterable[LigacaoNorma]) -> list[tuple[str, str]]:
    origens: defaultdict[str, set[str]] = defaultdict(set)
    for ligacao in ligacoes:
        if ligacao.destino_id is None and ligacao.relacao in _RELACOES_COM_NORMA_ALHEIA:
            relacao = ligacao.relacao.replace("_", " ")
            origens[ligacao.destino].add(f"{ligacao.origem_id} ({relacao})")
    return [(destino, ", ".join(sorted(origens[destino]))) for destino in sorted(origens)]
