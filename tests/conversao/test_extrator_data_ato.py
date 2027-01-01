from datetime import date

from br_legislacao_nucleo.conversao.extrator_data_ato import extrair_data_ato


def test_le_data_por_extenso_ao_lado_do_numero() -> None:
    assert extrair_data_ato(["LEI Nº 10.406, DE 10 DE JANEIRO DE 2002"], "10.406") == date(
        2002, 1, 10
    )


def test_aceita_primeiro_dia_ordinal() -> None:
    paragrafos = ["Decreto-lei nº 5.452, de 1º de maio de 1943"]

    assert extrair_data_ato(paragrafos, "5.452") == date(1943, 5, 1)


def test_ignora_data_de_outro_ato_citado() -> None:
    nr = "NR 05 - COMISSÃO INTERNA DE PREVENÇÃO DE ACIDENTES E DE ASSÉDIO - CIPA (Portaria MTP nº"
    paragrafos = [f"{nr} 4.219, de 20 de dezembro de 2022)", "Lei nº 9, de 2 de maio de 1990"]

    assert extrair_data_ato(paragrafos, "NR") is None


def test_sem_data_ou_data_impossivel_devolve_nada() -> None:
    assert extrair_data_ato(["Sem data"], "Sem") is None
    assert extrair_data_ato(["LEI Nº 1, DE 31 DE FEVEREIRO DE 2002"], "1") is None
