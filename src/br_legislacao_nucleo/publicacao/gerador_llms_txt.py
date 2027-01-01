from collections.abc import Sequence
from pathlib import Path

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.publicacao.repositorio_textos import PASTA_MARKDOWN


def gerar_llms_txt(raiz: Path, titulo: str, resumo: str, fichas: Sequence[FichaNorma]) -> str:
    """Monta o índice no padrão llmstxt.org, que as IAs usam para achar o arquivo certo."""
    secoes = [f"# {titulo}\n\n> {resumo}\n"]
    for secao in sorted({ficha.secao for ficha in fichas}):
        itens = [_descrever_ficha(raiz, ficha) for ficha in fichas if ficha.secao == secao]
        secoes.append(f"## {secao}\n\n" + "\n".join(itens) + "\n")
    return "\n".join(secoes)


def _descrever_ficha(raiz: Path, ficha: FichaNorma) -> str:
    caminho = PASTA_MARKDOWN / f"{ficha.caminho}.md"
    vigencia = f". Atenção: {ficha.aviso_vigencia}" if ficha.aviso_vigencia else ""
    if (raiz / caminho).exists():
        return f"- [{ficha.titulo}]({caminho.as_posix()}): {ficha.identificador}{vigencia}"
    return (
        f"- [{ficha.titulo}]({ficha.url_oficial}): {ficha.identificador} "
        f"(só na fonte oficial){vigencia}"
    )
