from dataclasses import replace

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.organizacao.citacao_norma import CitacaoNorma
from br_legislacao_nucleo.organizacao.indice_normas import IndiceNormas


def test_mesmo_numero_em_outro_ano_e_outra_norma(ficha: FichaNorma) -> None:
    indice = IndiceNormas([ficha])

    assert indice.localizar(CitacaoNorma("lei", 6940, 2021)) == "lei-nova"
    assert indice.localizar(CitacaoNorma("lei", 6940, 1981)) is None


def test_citacao_sem_ano_so_vale_quando_o_numero_e_unico(ficha: FichaNorma) -> None:
    homonima = replace(ficha, id="lei-antiga", identificador="Lei estadual nº 6.940/1997")

    assert IndiceNormas([ficha]).localizar(CitacaoNorma("lei", 6940, None)) == "lei-nova"
    assert IndiceNormas([ficha, homonima]).localizar(CitacaoNorma("lei", 6940, None)) is None


def test_arquivo_parcial_nao_toma_o_lugar_da_norma(ficha: FichaNorma) -> None:
    partes = replace(ficha, id="partes", identificador="Lei municipal nº 6.940/2021 (promulgada)")

    assert IndiceNormas([ficha, partes]).localizar(CitacaoNorma("lei", 6940, 2021)) == "lei-nova"
