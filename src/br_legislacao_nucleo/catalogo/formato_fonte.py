from enum import StrEnum


class FormatoFonte(StrEnum):
    """Como a fonte oficial entrega o texto da norma."""

    HTML = "html"
    PDF = "pdf"
    PAGINA_COM_PDF = "pagina_com_pdf"
    DADOS_ABERTOS_SENADO = "dados_abertos_senado"
    ARTICULADO_NORMAS_LEG = "articulado_normas_leg"
    # Documento digitalizado: o texto lido por OCR fica em transcricoes/<id>.txt.
    TRANSCRICAO = "transcricao"
    # Transcrição com as alterações posteriores aplicadas pelo roteiro consolidacoes/<id>.toml.
    CONSOLIDACAO = "consolidacao"
    # A fonte recusa programas ou não tem endereço estável: a norma só entra no índice.
    SOMENTE_LINK = "somente_link"
