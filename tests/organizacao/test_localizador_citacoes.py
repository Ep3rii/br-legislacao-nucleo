import pytest

from br_legislacao_nucleo.organizacao.localizador_citacoes import localizar_citacoes


@pytest.mark.parametrize(
    ("frase", "esperado"),
    [
        ("Altera a Lei nº 6.289, de 28 de dezembro de 2017.", ("lei", 6289, 2017)),
        ("conforme a Lei Municipal n° 4.615/2006", ("lei", 4615, 2006)),
        ("a Lei Complementar nº 123/2006", ("lei complementar", 123, 2006)),
        ("o Decreto nº 55.733, de 11 de setembro de 2020", ("decreto", 55733, 2020)),
        ("a Lei n. 8.666, de 21.06.93", ("lei", 8666, 1993)),
        ("a Lei nº 6.107", ("lei", 6107, None)),
        ("(Redação dada pela LEI Nº 10.416 DE 07/03/2016)", ("lei", 10416, 2016)),
    ],
)
def test_le_especie_numero_e_ano(frase: str, esperado: tuple[str, int, int | None]) -> None:
    (citacao,) = localizar_citacoes(frase)

    assert (citacao.especie, citacao.numero, citacao.ano) == esperado


def test_projeto_de_lei_e_lei_sem_numero_nao_sao_citacoes() -> None:
    frase = "Originária do Projeto de Lei nº 374/2021; nos termos desta Lei e da Lei Orgânica."

    assert localizar_citacoes(frase) == []
