from collections.abc import Iterable
from pathlib import Path

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte

_EXTENSOES = {FormatoFonte.HTML: "html", FormatoFonte.PDF: "pdf"}


def localizar_arquivos_entrada(
    pasta_entrada: Path | None, fichas: Iterable[FichaNorma]
) -> dict[str, Path]:
    """Associa o endereço oficial de cada norma ao arquivo `<id>.pdf` ou `<id>.html` salvo."""
    if pasta_entrada is None:
        return {}
    candidatos = {
        ficha.url_oficial: pasta_entrada / f"{ficha.id}.{_EXTENSOES[ficha.formato]}"
        for ficha in fichas
        if ficha.formato in _EXTENSOES
    }
    return {url: arquivo for url, arquivo in candidatos.items() if arquivo.is_file()}
