from pathlib import Path

import pytest

from br_legislacao_nucleo.catalogo.conferencia import Conferencia
from br_legislacao_nucleo.catalogo.erro_catalogo import ErroCatalogo
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.catalogo.leitor_catalogo import ler_catalogo_normas

FICHA_VALIDA = """
[[norma]]
id = "codigo-civil"
titulo = "Código Civil"
especie = "lei"
identificador = "Lei nº 10.406/2002"
tema = "civil"
url_oficial = "https://www.planalto.gov.br/ccivil_03/leis/2002/l10406compilada.htm"
trecho_identificador = "10.406"
"""


def gravar_catalogo(raiz: Path, conteudo: str) -> Path:
    pasta = raiz / "catalogo"
    pasta.mkdir()
    (pasta / "normas.toml").write_text(conteudo, encoding="utf-8")
    return pasta


def test_le_ficha_com_formato_html_por_padrao(tmp_path: Path) -> None:
    fichas = ler_catalogo_normas(gravar_catalogo(tmp_path, FICHA_VALIDA))

    assert [ficha.id for ficha in fichas] == ["codigo-civil"]
    assert fichas[0].formato is FormatoFonte.HTML


def test_campo_ausente_informa_ficha_e_campo(tmp_path: Path) -> None:
    conteudo = FICHA_VALIDA.replace('tema = "civil"\n', "")

    with pytest.raises(ErroCatalogo, match=r"codigo-civil.*tema"):
        ler_catalogo_normas(gravar_catalogo(tmp_path, conteudo))


def test_id_repetido_e_recusado(tmp_path: Path) -> None:
    with pytest.raises(ErroCatalogo, match=r"repetido.*codigo-civil"):
        ler_catalogo_normas(gravar_catalogo(tmp_path, FICHA_VALIDA * 2))


def test_campo_desconhecido_e_recusado(tmp_path: Path) -> None:
    with pytest.raises(ErroCatalogo, match="url_ofical"):
        ler_catalogo_normas(gravar_catalogo(tmp_path, FICHA_VALIDA + 'url_ofical = "x"\n'))


@pytest.mark.parametrize(
    ("original", "invalido", "mensagem"),
    [
        ('id = "codigo-civil"', 'id = "Código Civil"', "minúsculas"),
        ("https://www.planalto.gov.br", "ftp://www.planalto.gov.br", "http"),
        ('tema = "civil"', 'tema = "civil"\nformato = "docx"', "docx"),
        ('tema = "civil"', 'tema = "civil"\nversao_texto = "antiga"', "antiga"),
    ],
)
def test_valor_invalido_informa_o_esperado(
    tmp_path: Path, original: str, invalido: str, mensagem: str
) -> None:
    conteudo = FICHA_VALIDA.replace(original, invalido)

    with pytest.raises(ErroCatalogo, match=mensagem):
        ler_catalogo_normas(gravar_catalogo(tmp_path, conteudo))


def test_pagina_com_pdf_exige_padrao_do_arquivo(tmp_path: Path) -> None:
    conteudo = FICHA_VALIDA + 'formato = "pagina_com_pdf"\n'

    with pytest.raises(ErroCatalogo, match="padrao_arquivo_pdf"):
        ler_catalogo_normas(gravar_catalogo(tmp_path, conteudo))


def test_recusa_intervalo_de_paginas_malformado(tmp_path: Path) -> None:
    (tmp_path / "normas.toml").write_text(
        FICHA_VALIDA + 'paginas = "dois a três"\n', encoding="utf-8"
    )

    with pytest.raises(ErroCatalogo, match="paginas"):
        ler_catalogo_normas(tmp_path)


def test_le_os_campos_de_organizacao(tmp_path: Path) -> None:
    extras = (
        'ente = "sao-luis"\nconferencia = "amostra"\n'
        'pendencias = ["Falta o Anexo I."]\nartigos_ausentes_no_original = ["12"]\n'
    )

    (ficha,) = ler_catalogo_normas(gravar_catalogo(tmp_path, FICHA_VALIDA + extras))

    assert ficha.conferencia is Conferencia.AMOSTRA
    assert ficha.pendencias == ("Falta o Anexo I.",)
    assert ficha.artigos_ausentes_no_original == ("12",)
    assert ficha.caminho.as_posix() == "sao-luis/civil/codigo-civil"


@pytest.mark.parametrize(
    ("linha", "mensagem"),
    [
        ('conferencia = "talvez"', "talvez"),
        ('pendencias = "texto solto"', "lista"),
        ('ente = "São Luís"', "São Luís"),
    ],
)
def test_campo_de_organizacao_invalido_e_recusado(
    tmp_path: Path, linha: str, mensagem: str
) -> None:
    with pytest.raises(ErroCatalogo, match=mensagem):
        ler_catalogo_normas(gravar_catalogo(tmp_path, FICHA_VALIDA + linha + "\n"))
