from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao

_MINIMO_CARACTERES = 500
# Cobre capa, brasão e sumário, que antecedem o nome da norma nos PDFs.
_CARACTERES_INICIAIS = 6000


def verificar_texto_da_norma(ficha: FichaNorma, paragrafos: list[str]) -> None:
    texto = "\n".join(paragrafos)
    if len(texto) < _MINIMO_CARACTERES:
        raise ErroConversao(
            f"{ficha.id}: texto com {len(texto)} caracteres; mínimo {_MINIMO_CARACTERES}"
        )
    inicio = texto[:_CARACTERES_INICIAIS]
    if ficha.trecho_identificador.casefold() not in inicio.casefold():
        raise ErroConversao(
            f"{ficha.id}: trecho {ficha.trecho_identificador!r} ausente do início do texto; "
            f"recebido {inicio[:120]!r}"
        )
