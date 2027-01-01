from br_legislacao_nucleo.conversao.classificador_blocos import classificar_paragrafos
from br_legislacao_nucleo.conversao.renderizador_markdown import renderizar_markdown


def test_estrutura_vira_titulos_e_listas() -> None:
    blocos = classificar_paragrafos([
        "TÍTULO I",
        "Dos Princípios",
        "Art. 1º Fundamentos:",
        "I - a soberania;",
        "a) una;",
    ])

    assert renderizar_markdown(blocos) == (
        "#### TÍTULO I - Dos Princípios\n\n"
        "###### Art. 1º\n\nFundamentos:\n\n- I - a soberania;\n\n  - a) una;\n"
    )


def test_tabela_recebe_linha_de_cabecalho() -> None:
    blocos = classificar_paragrafos(["| Faixa | Alíquota |", "| 1ª | 4% |"])

    assert renderizar_markdown(blocos) == "| Faixa | Alíquota |\n| --- | --- |\n| 1ª | 4% |\n"


def test_asterisco_do_texto_legal_nao_vira_formatacao() -> None:
    assert renderizar_markdown(classificar_paragrafos(["(*) Nota"])) == "(\\*) Nota\n"


def test_item_de_primeiro_nivel_sem_frase_vira_titulo() -> None:
    blocos = classificar_paragrafos(["5.1 Objetivo", "5.1.1 Esta norma estabelece requisitos."])

    assert renderizar_markdown(blocos) == (
        "### 5.1 Objetivo\n\n5.1.1 Esta norma estabelece requisitos.\n"
    )
