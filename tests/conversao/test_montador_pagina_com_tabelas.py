from io import BytesIO

import pdfplumber
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from br_legislacao_nucleo.conversao.extrator_texto_pdf import extrair_paragrafos_pdf
from br_legislacao_nucleo.conversao.montador_pagina_com_tabelas import (
    montar_pagina_com_tabelas,
)


def montar_pdf_com_tabela() -> bytes:
    """Uma frase, um quadro de 3 x 2 com a primeira coluna mesclada no fim, e outra frase."""
    textos = [
        ("Antes do quadro.", 72, 700),
        ("Cargo", 80, 655),
        ("Valor", 205, 655),
        ("Guarda", 80, 635),
        ("10,00", 205, 635),
        ("20,00", 205, 615),
        ("Depois do quadro.", 72, 560),
    ]
    comandos = [f"BT /F1 12 Tf {x} {y} Td ({texto}) Tj ET" for texto, x, y in textos]
    horizontais = [(72, 670, 328), (72, 650, 328), (200, 630, 200), (72, 610, 328)]
    comandos += [f"{x} {y} m {x + largura} {y} l S" for x, y, largura in horizontais]
    comandos += [f"{x} 610 m {x} 670 l S" for x in (72, 200, 400)]
    escritor = PdfWriter()
    pagina = escritor.add_blank_page(width=595, height=842)
    fonte = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })
    fontes = DictionaryObject({NameObject("/F1"): fonte})
    pagina[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): fontes})
    conteudo = DecodedStreamObject()
    conteudo.set_data("\n".join(comandos).encode())
    pagina[NameObject("/Contents")] = escritor._add_object(conteudo)
    saida = BytesIO()
    escritor.write(saida)
    return saida.getvalue()


ESPERADO = [
    "Antes do quadro.",
    "| Cargo | Valor |",
    "| Guarda | 10,00 |",
    "| Guarda | 20,00 |",
    "Depois do quadro.",
]


def test_quadro_mantem_colunas_posicao_e_celula_mesclada() -> None:
    with pdfplumber.open(BytesIO(montar_pdf_com_tabela())) as documento:
        assert montar_pagina_com_tabelas(documento.pages[0]).splitlines() == ESPERADO


def test_extrator_so_le_quadros_nas_paginas_pedidas() -> None:
    corpo = montar_pdf_com_tabela()

    assert extrair_paragrafos_pdf(corpo, paginas_com_tabelas="1-1").paragrafos == ESPERADO
    assert "| Cargo | Valor |" not in extrair_paragrafos_pdf(corpo).paragrafos
