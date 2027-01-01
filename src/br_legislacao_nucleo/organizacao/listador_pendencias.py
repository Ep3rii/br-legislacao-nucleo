from br_legislacao_nucleo.organizacao.formatador_intervalos import formatar_intervalos
from br_legislacao_nucleo.organizacao.nomeador import contar
from br_legislacao_nucleo.organizacao.qualidade_norma import QualidadeNorma


def listar_pendencias(qualidade: QualidadeNorma) -> list[str]:
    """O que ainda há para fazer na norma; lista vazia quer dizer que ela está feita."""
    itens = list(qualidade.ficha.pendencias)
    if qualidade.confianca is None:
        itens.append("Só o link oficial; o texto ainda não está aqui.")
    if qualidade.lacunas:
        itens.append(
            f"Artigos que não aparecem na sequência: {formatar_intervalos(qualidade.lacunas)}."
        )
    return itens


def listar_observacoes(qualidade: QualidadeNorma) -> list[str]:
    """Cuidados de leitura que continuam valendo mesmo sem nada a fazer."""
    itens = list(qualidade.ficha.observacoes)
    if qualidade.notas:
        itens.append(
            f"{contar(qualidade.notas, 'nota')} da transcrição com possível erro ou dúvida."
        )
    return itens
