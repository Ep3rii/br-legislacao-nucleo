from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.reconstrutor_paragrafos_pdf import reconstruir_paragrafos_pdf
from br_legislacao_nucleo.conversao.texto_extraido import TextoExtraido


def extrair_paragrafos_pdf(corpo: bytes) -> TextoExtraido:
    try:
        paginas = [pagina.extract_text() for pagina in PdfReader(BytesIO(corpo)).pages]
    except PyPdfError as erro:
        raise ErroConversao(f"PDF ilegível ({erro}); início: {corpo[:20]!r}") from erro
    if not any(pagina.strip() for pagina in paginas):
        raise ErroConversao(f"PDF sem texto em {len(paginas)} páginas; provável digitalização")
    return TextoExtraido(reconstruir_paragrafos_pdf(paginas))
