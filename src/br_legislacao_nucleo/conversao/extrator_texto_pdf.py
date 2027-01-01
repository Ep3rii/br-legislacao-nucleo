from io import BytesIO

import pdfplumber
from pdfplumber.page import Page
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.montador_pagina_com_tabelas import (
    montar_pagina_com_tabelas,
)
from br_legislacao_nucleo.conversao.reconstrutor_paragrafos_pdf import reconstruir_paragrafos_pdf
from br_legislacao_nucleo.conversao.recorte_edicao import EDICAO_INTEIRA, RecorteEdicao
from br_legislacao_nucleo.conversao.texto_extraido import TextoExtraido
from br_legislacao_nucleo.conversao.texto_sem_riscos_pdf import montar_texto_sem_riscos
from br_legislacao_nucleo.conversao.trechos_riscados_pdf import (
    contar_trechos,
    localizar_letras_riscadas,
)


def extrair_paragrafos_pdf(
    corpo: bytes,
    recorte: RecorteEdicao = EDICAO_INTEIRA,
    paginas_com_tabelas: str | None = None,
) -> TextoExtraido:
    """`paginas_com_tabelas` conta as páginas a partir da primeira do recorte, como em "6-6"."""
    try:
        selecionadas = recorte.selecionar_paginas(PdfReader(BytesIO(corpo)).pages)
        paginas = [pagina.extract_text() for pagina in selecionadas]
    except PyPdfError as erro:
        raise ErroConversao(f"PDF ilegível ({erro}); início: {corpo[:20]!r}") from erro
    if not any(pagina.strip() for pagina in paginas):
        raise ErroConversao(f"PDF sem texto em {len(paginas)} páginas; provável digitalização")
    trechos_omitidos = _substituir_paginas_riscadas(corpo, recorte, paginas)
    if paginas_com_tabelas is not None:
        _reler_tabelas(corpo, recorte, RecorteEdicao(paginas_com_tabelas), paginas)
    return TextoExtraido(reconstruir_paragrafos_pdf(paginas, recorte), trechos_omitidos)


def _reler_tabelas(
    corpo: bytes, recorte: RecorteEdicao, com_tabelas: RecorteEdicao, paginas: list[str]
) -> None:
    with pdfplumber.open(BytesIO(corpo)) as documento:
        da_norma = list(enumerate(recorte.selecionar_paginas(documento.pages)))
        for indice, pagina in com_tabelas.selecionar_paginas(da_norma):
            paginas[indice] = montar_pagina_com_tabelas(pagina)


def _substituir_paginas_riscadas(corpo: bytes, recorte: RecorteEdicao, paginas: list[str]) -> int:
    """Relê só as páginas com riscos: o pypdf lê melhor as demais, mas não enxerga desenhos."""
    with pdfplumber.open(BytesIO(corpo)) as documento:
        return sum(
            _reler_sem_riscos(pagina, paginas, indice)
            for indice, pagina in enumerate(recorte.selecionar_paginas(documento.pages))
        )


def _reler_sem_riscos(pagina: Page, paginas: list[str], indice: int) -> int:
    riscadas = localizar_letras_riscadas(pagina)
    trechos = contar_trechos(pagina, riscadas)
    if riscadas:
        paginas[indice] = montar_texto_sem_riscos(pagina, riscadas)
    pagina.close()
    return trechos
