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


def test_descarta_sumario_que_antecede_o_texto() -> None:
    pagina = "SUMÁRIO\n5.1 Objetivo\n5.2 Campo\n5.1 Objetivo\n5.1.1 Esta norma.\n5.2 Campo"

    assert reconstruir_paragrafos_pdf([pagina]) == [
        "SUMÁRIO",
        "5.1 Objetivo",
        "5.1.1 Esta norma.",
        "5.2 Campo",
    ]


def test_descarta_rodape_que_so_muda_o_numero_da_pagina() -> None:
    paginas = [f"● SÚMULA {n}\nEnunciado {'x' * n}.\nscon.stj.jus.br/ {n}" for n in range(1, 6)]

    paragrafos = reconstruir_paragrafos_pdf(paginas)

    assert len(paragrafos) == 5
    assert not any("scon" in paragrafo for paragrafo in paragrafos)


def test_descarta_linhas_pontilhadas_de_sumario() -> None:
    pagina = "Capítulo I - Do Meio\nAmbiente (arts. 1º a 9º) ..........157\nTÍTULO I\nDOS FINS"

    assert reconstruir_paragrafos_pdf([pagina]) == ["TÍTULO I", "DOS FINS"]


def test_desfaz_ligadura_tipografica() -> None:
    assert reconstruir_paragrafos_pdf(["5.1 Veriﬁcar ﬂuxo."]) == ["5.1 Verificar fluxo."]
