import re
from dataclasses import dataclass

from br_legislacao_nucleo.catalogo.erro_catalogo import ErroCatalogo
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte

_VERSOES_DECLARAVEIS = ("compilada", "original")
_PADRAO_PAGINAS = re.compile(r"[1-9]\d*-[1-9]\d*")
_PADRAO_ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


@dataclass(frozen=True, slots=True)
class FichaNorma:
    """Identifica uma norma e onde buscá-la.

    `trecho_identificador` precisa aparecer no início do texto baixado. É o que impede publicar,
    sob o nome de uma lei, a página de outra lei ou uma página de erro do órgão.
    """

    id: str
    titulo: str
    especie: str
    identificador: str
    tema: str
    url_oficial: str
    trecho_identificador: str
    formato: FormatoFonte = FormatoFonte.HTML
    padrao_arquivo_pdf: str | None = None
    seletor_css: str | None = None
    trecho_ignorado: str | None = None
    versao_texto: str | None = None
    inicio_do_corpo: str | None = None
    paginas: str | None = None
    recorte_inicio: str | None = None
    recorte_fim: str | None = None

    def __post_init__(self) -> None:
        # O id vira nome de arquivo e âncora de URL, daí o alfabeto restrito.
        if not _PADRAO_ID.fullmatch(self.id):
            raise ErroCatalogo(
                f"id inválido: {self.id!r}; esperado minúsculas sem acento, números e hífens"
            )
        if not self.url_oficial.startswith(("https://", "http://")):
            raise ErroCatalogo(
                f"ficha {self.id}: url_oficial {self.url_oficial!r}; esperado endereço http(s)"
            )
        if self.versao_texto not in (None, *_VERSOES_DECLARAVEIS):
            raise ErroCatalogo(
                f"ficha {self.id}: versao_texto {self.versao_texto!r}; "
                f"aceitos: {', '.join(_VERSOES_DECLARAVEIS)}"
            )
        if self.paginas is not None and not _PADRAO_PAGINAS.fullmatch(self.paginas):
            raise ErroCatalogo(f"ficha {self.id}: paginas {self.paginas!r}; esperado como 2-37")
        if self.formato is FormatoFonte.PAGINA_COM_PDF and not self.padrao_arquivo_pdf:
            raise ErroCatalogo(
                f"ficha {self.id}: formato {self.formato} exige o campo padrao_arquivo_pdf"
            )
