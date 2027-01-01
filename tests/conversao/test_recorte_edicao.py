import pytest

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.recorte_edicao import RecorteEdicao

LINHAS = [
    "LEI Nº 2 13",
    "DECRETO Nº 1",
    "Art. 1º Outro ato.",
    "LEI Nº 2",
    "Art. 1º Esta lei.",
    "LEI Nº 3",
]


def test_mantem_so_as_linhas_da_norma() -> None:
    recorte = RecorteEdicao(inicio="LEI Nº 2", fim="LEI Nº 3")

    assert recorte.recortar_linhas(LINHAS) == ["LEI Nº 2", "Art. 1º Esta lei."]


def test_procura_o_fim_so_depois_do_inicio() -> None:
    linhas = ["Publique-se.", "LEI Nº 2", "Art. 1º Esta lei.", "Publique-se."]
    recorte = RecorteEdicao(inicio="LEI Nº 2", fim="Publique-se.")

    assert recorte.recortar_linhas(linhas) == ["LEI Nº 2", "Art. 1º Esta lei."]


def test_sem_marcas_devolve_tudo() -> None:
    assert RecorteEdicao().recortar_linhas(LINHAS) == LINHAS


def test_marca_ausente_interrompe_em_vez_de_publicar_outro_ato() -> None:
    with pytest.raises(ErroConversao, match="LEI Nº 9"):
        RecorteEdicao(inicio="LEI Nº 9").recortar_linhas(LINHAS)


def test_seleciona_intervalo_de_paginas() -> None:
    assert RecorteEdicao(paginas="2-3").selecionar_paginas(["a", "b", "c", "d"]) == ["b", "c"]


def test_recusa_pagina_que_o_arquivo_nao_tem() -> None:
    with pytest.raises(ErroConversao, match="2 páginas"):
        RecorteEdicao(paginas="2-3").selecionar_paginas(["a", "b"])


def test_fim_com_dois_pontos_casa_com_o_comeco_da_linha() -> None:
    recorte = RecorteEdicao(fim="Publicado por:")

    assert recorte.recortar_linhas(["Lei", "Publicado por: FULANO", "Rodapé"]) == ["Lei"]
