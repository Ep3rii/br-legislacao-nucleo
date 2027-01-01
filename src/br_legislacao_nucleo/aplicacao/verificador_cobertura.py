import re
from collections.abc import Sequence

from br_legislacao_nucleo.conversao.artigo_norma import ArtigoNorma
from br_legislacao_nucleo.conversao.bloco_norma import BlocoNorma
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao

# A divisão de trechos longos troca espaços por quebras de linha, o que não é perda.
_ESPACOS = re.compile(r"\s+")


def verificar_cobertura(
    id_norma: str, blocos: Sequence[BlocoNorma], artigos: Sequence[ArtigoNorma]
) -> None:
    """Garante que o JSONL traz todo o texto do Markdown, na mesma ordem.

    Títulos de divisão ficam de fora: eles vão para a hierarquia de cada trecho.
    """
    publicado = _ESPACOS.sub("", "".join(artigo.texto for artigo in artigos))
    posicao = 0
    for bloco in blocos:
        if bloco.tipo.eh_divisao:
            continue
        texto = _ESPACOS.sub("", bloco.texto)
        if not publicado.startswith(texto, posicao):
            raise ErroConversao(f"{id_norma}: trecho ausente do JSONL: {bloco.texto[:120]!r}")
        posicao += len(texto)
