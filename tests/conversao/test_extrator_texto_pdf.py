from io import BytesIO

import pytest
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.extrator_texto_pdf import extrair_paragrafos_pdf
from br_legislacao_nucleo.conversao.marca_omissao import MARCA_DE_OMISSAO

MARGEM_DO_TEXTO = 72
LARGURA_DO_RISCO = 300
LARGURA_DE_PARTE_DA_LINHA = 90


def montar_pdf(
    *linhas: tuple[str, float | None],
    inicio: int = MARGEM_DO_TEXTO,
    largura: int = LARGURA_DO_RISCO,
) -> bytes:
    """Cada linha traz o texto e a altura do traço acima da base; None não desenha traço."""
    comandos = []
    for indice, (texto, altura_do_traco) in enumerate(linhas):
        base = 700 - 20 * indice
        comandos.append(f"BT /F1 12 Tf {MARGEM_DO_TEXTO} {base} Td ({texto}) Tj ET")
        if altura_do_traco is not None:
            comandos.append(f"{inicio} {base + altura_do_traco} {largura} 0.6 re f")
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


def test_omite_e_conta_a_redacao_riscada() -> None:
    corpo = montar_pdf(
        ("Art. 1 Redacao antiga.", 3.5), ("Art. 1 Redacao vigente.", None), ("Art. 2 Fim.", None)
    )

    extraido = extrair_paragrafos_pdf(corpo)

    assert extraido.paragrafos == [
        "[redação revogada omitida: Art. 1]",
        "Art. 1 Redacao vigente.",
        "Art. 2 Fim.",
    ]
    assert extraido.trechos_riscados_omitidos == 1


def test_nota_de_revogacao_nao_gruda_no_dispositivo_anterior_vigente() -> None:
    corpo = montar_pdf(
        ("b\\) item vigente;", None),
        ("c\\) item revogado, em mais", 3.5),
        ("de uma linha;", 3.5),
        ("\\(Revogado - Lei 1/22\\)", None),
        ("d\\) outro item vigente;", None),
    )

    assert extrair_paragrafos_pdf(corpo).paragrafos == [
        "b) item vigente;",
        "[redação revogada omitida: c)] (Revogado - Lei 1/22)",
        "d) outro item vigente;",
    ]


def test_risco_so_no_comeco_da_linha_tambem_separa_a_nota() -> None:
    corpo = montar_pdf(
        ("Item vigente.", None),
        ("Item excluido. \\(Nota da portaria\\)", 3.5),
        largura=LARGURA_DE_PARTE_DA_LINHA,
    )

    assert extrair_paragrafos_pdf(corpo).paragrafos == [
        "Item vigente.",
        f"{MARCA_DE_OMISSAO} (Nota da portaria)",
    ]


def test_numero_sem_risco_continua_a_abrir_o_proprio_item() -> None:
    corpo = montar_pdf(
        ("6.2 Item vigente.", None),
        ("6.3 Item revogado.", 3.5),
        ("\\(Revogado - Portaria 1\\)", None),
        inicio=MARGEM_DO_TEXTO + 20,
    )

    assert extrair_paragrafos_pdf(corpo).paragrafos == [
        "6.2 Item vigente.",
        f"6.3 {MARCA_DE_OMISSAO} (Revogado - Portaria 1)",
    ]


def test_sublinhado_nao_e_risco() -> None:
    extraido = extrair_paragrafos_pdf(montar_pdf(("Art. 1 Texto sublinhado.", -1.5)))

    assert extraido.paragrafos == ["Art. 1 Texto sublinhado."]
    assert extraido.trechos_riscados_omitidos == 0


def test_pdf_digitalizado_e_recusado() -> None:
    with pytest.raises(ErroConversao, match="sem texto"):
        extrair_paragrafos_pdf(montar_pdf())


def test_arquivo_que_nao_e_pdf_e_recusado() -> None:
    with pytest.raises(ErroConversao, match="ilegível"):
        extrair_paragrafos_pdf(b"<html>Acesso negado</html>")


def test_pagina_em_branco_entre_as_demais_nao_interrompe() -> None:
    escritor = PdfWriter()
    escritor.append(PdfReader(BytesIO(montar_pdf(("Art. 1 Texto.", None)))))
    escritor.add_blank_page()
    saida = BytesIO()
    escritor.write(saida)

    assert extrair_paragrafos_pdf(saida.getvalue()).paragrafos == ["Art. 1 Texto."]
