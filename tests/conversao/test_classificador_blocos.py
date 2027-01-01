import pytest

from br_legislacao_nucleo.conversao.classificador_blocos import classificar_paragrafos
from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco


@pytest.mark.parametrize(
    ("paragrafo", "tipo"),
    [
        ("CAPÍTULO IV-A", TipoBloco.CAPITULO),
        ("Seção II", TipoBloco.SECAO),
        ("PARTE GERAL", TipoBloco.PARTE),
        ("LIVRO PRIMEIRO", TipoBloco.LIVRO),
        ("Art. 1.240-A. Aquele que exercer", TipoBloco.ARTIGO),
        ("SÚMULA VINCULANTE Nº 1", TipoBloco.ARTIGO),
        ("§ 2º-A O prazo", TipoBloco.PARAGRAFO),
        ("Parágrafo único. Todo o poder", TipoBloco.PARAGRAFO),
        ("XIV - é assegurado", TipoBloco.INCISO),
        ("a) soberania", TipoBloco.ALINEA),
        ("5.3.1 A CIPA tem por atribuição", TipoBloco.ITEM),
        ("| Faixa | Alíquota |", TipoBloco.LINHA_TABELA),
        ("Título de crédito é documento", TipoBloco.TEXTO),
        ("Artigo revogado", TipoBloco.TEXTO),
    ],
)
def test_reconhece_dispositivo(paragrafo: str, tipo: TipoBloco) -> None:
    assert classificar_paragrafos([paragrafo])[0].tipo is tipo


def test_une_rotulo_da_divisao_ao_seu_nome() -> None:
    blocos = classificar_paragrafos(["TÍTULO I", "Dos Princípios Fundamentais", "Art. 1º Texto"])

    assert [bloco.texto for bloco in blocos] == [
        "TÍTULO I - Dos Princípios Fundamentais",
        "Art. 1º Texto",
    ]


def test_texto_corrido_depois_da_divisao_nao_vira_nome() -> None:
    blocos = classificar_paragrafos(["CAPÍTULO I", "Este capítulo foi revogado pela lei."])

    assert [bloco.texto for bloco in blocos] == [
        "CAPÍTULO I",
        "Este capítulo foi revogado pela lei.",
    ]
