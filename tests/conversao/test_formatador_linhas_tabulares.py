from br_legislacao_nucleo.conversao.formatador_linhas_tabulares import formatar_linhas_tabulares


def test_linha_de_codigo_de_infracao_vira_linha_de_tabela() -> None:
    linhas = ["1.22 107272-2 3 M", '1.23, alínea "a" 107273-0 3 M', "31.3.1 231105-4"]

    assert formatar_linhas_tabulares(linhas) == [
        "| Item | Código | Infração | Tipo |",
        "| 1.22 | 107272-2 | 3 | M |",
        '| 1.23, alínea "a" | 107273-0 | 3 | M |',
        "| 31.3.1 | 231105-4 | - | - |",
    ]


def test_codigo_na_linha_seguinte_volta_para_o_seu_item() -> None:
    linhas = ['15.4, alíneas "a" e', "115237-8 4 S"]

    assert formatar_linhas_tabulares(linhas)[1:] == ['| 15.4, alíneas "a" e | 115237-8 | 4 | S |']


def test_linha_so_de_valores_vira_linha_de_tabela() -> None:
    linhas = ["I1 I2 I3 I4", "01-10 630-729 1129-1393 1691-2091", "Mais de", "1000 15 30 45"]

    assert formatar_linhas_tabulares(linhas) == [
        "| I1 | I2 | I3 | I4 |",
        "| 01-10 | 630-729 | 1129-1393 | 1691-2091 |",
        "| Mais de 1000 | 15 | 30 | 45 |",
    ]


def test_texto_comum_com_numeros_nao_muda() -> None:
    linhas = ["Portaria nº 3.214, de 08 de junho de 1978", "5.1 Objetivo", "06/07/78 12"]

    assert formatar_linhas_tabulares(linhas) == linhas
