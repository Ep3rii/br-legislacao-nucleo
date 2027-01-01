from enum import StrEnum


class FormatoFonte(StrEnum):
    """Como a fonte oficial entrega o texto da norma."""

    HTML = "html"
    PDF = "pdf"
    PAGINA_COM_PDF = "pagina_com_pdf"
    # A fonte recusa programas ou não tem endereço estável: a norma só entra no índice.
    SOMENTE_LINK = "somente_link"
