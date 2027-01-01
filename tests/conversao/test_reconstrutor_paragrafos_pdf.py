from br_legislacao_nucleo.conversao.reconstrutor_paragrafos_pdf import reconstruir_paragrafos_pdf


def test_une_linhas_quebradas_ate_o_proximo_dispositivo() -> None:
    pagina = "Art. 1º O Estado do\nMaranhão é autônomo.\n§ 1º Texto do\nparágrafo."

    assert reconstruir_paragrafos_pdf([pagina]) == [
        "Art. 1º O Estado do Maranhão é autônomo.",
        "§ 1º Texto do parágrafo.",
    ]


def test_descarta_numero_de_pagina_e_cabecalho_repetido() -> None:
    paginas = [f"ASSEMBLEIA LEGISLATIVA\n{n}.1 Item da norma {n}.\n{n}" for n in range(1, 5)]

    assert reconstruir_paragrafos_pdf(paginas) == [f"{n}.1 Item da norma {n}." for n in range(1, 5)]


def test_une_palavra_hifenizada_no_fim_da_linha() -> None:
    assert reconstruir_paragrafos_pdf(["5.1 Comis-\nsão interna."]) == ["5.1 Comissão interna."]
