import pytest

from br_legislacao_nucleo.conversao.classificador_blocos import classificar_paragrafos
from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco


@pytest.mark.parametrize(
    ("paragrafo", "tipo"),
    [
        ("CAPÍTULO IV-A", TipoBloco.CAPITULO),
        ("Seção II", TipoBloco.SECAO),
        ("PARTE GERAL", TipoBloco.PARTE),
        ("ANEXO I da NR-12", TipoBloco.ANEXO),
        ("ANEXO Nº 13", TipoBloco.ANEXO),
        ("ANEXO IA", TipoBloco.ANEXO),
        ("ANEXO “A”", TipoBloco.ANEXO),
        ("Anexo I desta Lei", TipoBloco.TEXTO),
        ("LIVRO PRIMEIRO", TipoBloco.LIVRO),
        ("Art. 1.240-A. Aquele que exercer", TipoBloco.ARTIGO),
        ("SÚMULA VINCULANTE Nº 1", TipoBloco.ARTIGO),
        ("§ 2º-A O prazo", TipoBloco.PARAGRAFO),
        ("Parágrafo único. Todo o poder", TipoBloco.PARAGRAFO),
        ("XIV - é assegurado", TipoBloco.INCISO),
        ("a) soberania", TipoBloco.ALINEA),
        ("5.3.1 A CIPA tem por atribuição", TipoBloco.ITEM),
        ("10.10 desta NR.", TipoBloco.TEXTO),
        ("Súmula 469 do STJ (DJe 17/04/2018).", TipoBloco.TEXTO),
        ("Súmula n. 560, deliberou pela modificação", TipoBloco.TEXTO),
        ("●SÚMULA 61 (SÚMULA CANCELADA)", TipoBloco.ARTIGO),
        ("● SÚMULA 676 VEJA MAIS", TipoBloco.ARTIGO),
        ("| Faixa | Alíquota |", TipoBloco.LINHA_TABELA),
        ("TABELA II-A - TAXAS", TipoBloco.TITULO_TABELA),
        ("TABELA 5 - DE USO DAS ZONAS", TipoBloco.TITULO_TABELA),
        ("TABELA 5 da lei anterior", TipoBloco.TEXTO),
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


def test_nota_entre_parenteses_nao_vira_nome_da_divisao() -> None:
    blocos = classificar_paragrafos(["PARTE ESPECIAL", "(Vide Lei nº 7.209)", "TÍTULO I", "DOS"])

    assert [bloco.texto for bloco in blocos] == [
        "PARTE ESPECIAL",
        "(Vide Lei nº 7.209)",
        "TÍTULO I - DOS",
    ]


def test_artigo_de_outra_lei_dentro_de_aspas_e_texto() -> None:
    paragrafos = ['"TÍTULO IV', "CAPÍTULO III", "Art. 1.783-A. Novo.", '§ 1º Fim." (NR)', "Art. 9º"]

    assert [bloco.tipo for bloco in classificar_paragrafos(paragrafos)] == [
        *[TipoBloco.TEXTO] * 4,
        TipoBloco.ARTIGO,
    ]


def test_aspas_sem_fechamento_nao_escondem_os_artigos_seguintes() -> None:
    blocos = classificar_paragrafos(['"Art. 5º Aberto', "Art. 10. Próprio", '"Art. 6º Fechado."'])

    assert blocos[1].tipo is TipoBloco.ARTIGO
