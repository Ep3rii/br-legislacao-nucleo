from br_legislacao_nucleo.organizacao.lacunas_artigos import encontrar_lacunas


def test_aponta_os_artigos_que_faltam_na_sequencia() -> None:
    assert encontrar_lacunas(["lei#art-1", "lei#art-2", "lei#art-5"]) == ["3", "4"]


def test_artigo_com_letra_e_rotulo_repetido_nao_abrem_lacuna() -> None:
    assert encontrar_lacunas(["lei#art-1", "lei#art-1-a", "lei#art-2-rep2", "lei#art-2"]) == []


def test_disposicoes_transitorias_tem_numeracao_propria() -> None:
    ids = ["lei#art-1", "lei#art-2", "lei#adct-art-1", "lei#adct-art-3"]

    assert encontrar_lacunas(ids) == ["adct 2"]


def test_norma_sem_artigos_nao_tem_lacunas() -> None:
    assert encontrar_lacunas(["nr-1#item-1", "nr-1#preambulo"]) == []


def test_artigos_avulsos_de_outra_lei_nao_formam_sequencia() -> None:
    assert encontrar_lacunas(["emenda#art-1", "emenda#art-2", "emenda#art-92"]) == []


def test_artigo_com_letra_trazido_de_outra_lei_nao_estica_a_sequencia() -> None:
    assert encontrar_lacunas(["lei#art-1", "lei#art-2", "lei#art-25-a", "lei#art-3"]) == []
