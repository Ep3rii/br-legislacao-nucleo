from br_legislacao_nucleo.conversao.extrator_texto_html import extrair_paragrafos_html


def test_decodifica_windows_1252_usado_pelo_planalto() -> None:
    texto = extrair_paragrafos_html("<p>Constituição</p>".encode("cp1252"))

    assert texto.paragrafos == ["Constituição"]


def test_omite_redacao_revogada_e_conta_os_trechos() -> None:
    html = (
        "<p><strike>Art. 1o Antigo.</strike></p><p>Art. 1o Vigente.</p>"
        "<p style='text-decoration:line-through'>Outro antigo.</p>"
    )
    texto = extrair_paragrafos_html(html.encode())

    assert texto.paragrafos == ["Art. 1º Vigente."]
    assert texto.trechos_riscados_omitidos == 2


def test_riscado_que_atravessa_paragrafos_e_omitido_como_no_navegador() -> None:
    html = "<strike><p>Antigo A</p><p>Antigo B</p></strike><p>Vigente</p>"

    assert extrair_paragrafos_html(html.encode()).paragrafos == ["Vigente"]


def test_quebra_de_linha_do_codigo_fonte_nao_divide_paragrafo() -> None:
    html = "<p>Art. 2<sup><u>o</u></sup>  São Poderes\n   da União<br>§ 1o Texto</p>"

    assert extrair_paragrafos_html(html.encode()).paragrafos == [
        "Art. 2º São Poderes da União",
        "§ 1º Texto",
    ]


def test_linha_de_tabela_vira_celulas_separadas() -> None:
    html = "<table><tr><td><p>Faixa</p></td><td><p>Alíquota</p></td></tr></table>"

    assert extrair_paragrafos_html(html.encode()).paragrafos == ["| Faixa | Alíquota |"]


def test_seletor_css_restringe_o_conteudo() -> None:
    html = "<div>menu</div><main><p>Norma</p></main>"

    assert extrair_paragrafos_html(html.encode(), seletor_css="main").paragrafos == ["Norma"]
