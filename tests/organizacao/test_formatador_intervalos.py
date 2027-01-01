from br_legislacao_nucleo.organizacao.formatador_intervalos import formatar_intervalos


def test_numeros_seguidos_viram_intervalo() -> None:
    assert formatar_intervalos(["2", "5", "6", "7", "adct 3"]) == "2, 5 a 7, adct 3"


def test_lista_vazia_vira_traco() -> None:
    assert formatar_intervalos([]) == "-"
