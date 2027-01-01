from br_legislacao_nucleo.conversao.marca_omissao import MARCA_DE_OMISSAO
from br_legislacao_nucleo.conversao.reconstrutor_paragrafos_pdf import reconstruir_paragrafos_pdf
from br_legislacao_nucleo.conversao.recorte_edicao import RecorteEdicao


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


def test_linhas_de_tabela_nao_sao_emendadas_ao_texto() -> None:
    pagina = "Valores em reais\n1 20 30 40\n2 50 60 70\nobservação final"

    assert reconstruir_paragrafos_pdf([pagina]) == [
        "Valores em reais",
        "| 1 | 20 | 30 | 40 |",
        "| 2 | 50 | 60 | 70 |",
        "observação final",
    ]


def test_titulo_de_anexo_nao_absorve_a_linha_seguinte() -> None:
    pagina = "ANEXO I da NR-12\nREQUISITOS PARA O USO\nDE DETECTORES\n1.1 Distâncias"

    assert reconstruir_paragrafos_pdf([pagina]) == [
        "ANEXO I da NR-12",
        "REQUISITOS PARA O USO DE DETECTORES",
        "1.1 Distâncias",
    ]


def test_reconhece_sumario_escrito_com_outra_grafia() -> None:
    pagina = "12.1 Princípios Gerais\n12.2 Arranjo físico\n12.1 Princípios gerais.\n12.1.1 Esta NR."

    assert reconstruir_paragrafos_pdf([pagina]) == ["12.1 Princípios gerais.", "12.1.1 Esta NR."]


def test_rodape_e_reconhecido_na_edicao_inteira_antes_do_recorte() -> None:
    paginas = [f"ATO {letra}\nTexto do ato {letra}.\nDiário * Nº 348" for letra in "ABCDE"]

    paragrafos = reconstruir_paragrafos_pdf(paginas, RecorteEdicao(inicio="ATO B", fim="ATO C"))

    assert paragrafos == ["ATO B Texto do ato B."]


def test_marca_de_omissao_em_varias_paginas_nao_e_cabecalho() -> None:
    paginas = [f"{letra}) item vigente;\n{MARCA_DE_OMISSAO}" for letra in "abcd"]

    assert reconstruir_paragrafos_pdf(paginas).count(MARCA_DE_OMISSAO) == len(paginas)


def test_rodape_com_numero_na_mesma_linha_em_parte_das_paginas() -> None:
    paginas = [f"{letra}) item;\nTexto sem valor oficial\n1" for letra in "abc"]
    paginas.append("d) item;\nTexto sem valor oficial 4")

    assert reconstruir_paragrafos_pdf(paginas) == ["a) item;", "b) item;", "c) item;", "d) item;"]


def test_tabela_inteira_riscada_deixa_so_a_primeira_e_a_ultima_marca() -> None:
    marcas = [f"[redação revogada omitida: 1.{numero}]" for numero in range(1, 41)]

    paragrafos = reconstruir_paragrafos_pdf(["\n".join(["Tabela vigente.", *marcas])])

    assert paragrafos == ["Tabela vigente.", marcas[0], marcas[-1]]


def test_titulo_da_norma_repetido_em_toda_pagina_fica_uma_vez() -> None:
    paginas = [
        f"CÂMARA MUNICIPAL\nLEI Nº 8.129, DE 5 DE OUTUBRO DE 2026.\nArt. {numero}º Texto."
        for numero in range(1, 5)
    ]

    assert reconstruir_paragrafos_pdf(paginas) == [
        "LEI Nº 8.129, DE 5 DE OUTUBRO DE 2026.",
        *(f"Art. {numero}º Texto." for numero in range(1, 5)),
    ]


def test_citacao_de_capitulo_no_comeco_da_linha_nao_vira_titulo() -> None:
    pagina = "Art. 1º Conforme o\nCapítulo III da Lei nº 10.257.\nCapítulo II Das Zonas"

    assert reconstruir_paragrafos_pdf([pagina]) == [
        "Art. 1º Conforme o Capítulo III da Lei nº 10.257.",
        "Capítulo II Das Zonas",
    ]
