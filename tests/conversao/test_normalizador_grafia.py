import pytest

from br_legislacao_nucleo.conversao.normalizador_grafia import normalizar_grafia


@pytest.mark.parametrize(
    ("na_fonte", "normalizado"),
    [
        ("Art. l97. Constranger alguém", "Art. 197. Constranger alguém"),
        ("Art 1.636. O pai ou a mãe", "Art. 1.636. O pai ou a mãe"),
        ("Art. 1o Esta Lei", "Art. 1º Esta Lei"),
        ("Arte 1 e técnica", "Arte 1 e técnica"),
        ("Conforme o art 5 da lei", "Conforme o art 5 da lei"),
    ],
)
def test_rotulo_do_artigo_digitado_com_erro_na_fonte(na_fonte: str, normalizado: str) -> None:
    assert normalizar_grafia(na_fonte) == normalizado
