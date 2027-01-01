from datetime import date

from br_legislacao_nucleo.conversao.extrator_data_ato import extrair_data_ato


def test_le_data_por_extenso_do_cabecalho() -> None:
    assert extrair_data_ato(["LEI Nº 10.406, DE 10 DE JANEIRO DE 2002"]) == date(2002, 1, 10)


def test_aceita_primeiro_dia_ordinal() -> None:
    assert extrair_data_ato(["Decreto-lei nº 5.452, de 1º de maio de 1943"]) == date(1943, 5, 1)


def test_sem_data_ou_data_impossivel_devolve_nada() -> None:
    assert extrair_data_ato(["Sem data"]) is None
    assert extrair_data_ato(["LEI Nº 1, DE 31 DE FEVEREIRO DE 2002"]) is None
