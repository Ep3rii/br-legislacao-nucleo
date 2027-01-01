import pytest

from br_legislacao_nucleo.consolidacao.acao_alteracao import AcaoAlteracao
from br_legislacao_nucleo.consolidacao.alteracao_dispositivo import AlteracaoDispositivo
from br_legislacao_nucleo.consolidacao.consolidador import consolidar
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao

BASE = [
    "CAPÍTULO I",
    "Art. 1º Caput um:",
    "I - primeiro:",
    "a) alínea a;",
    "b) alínea b;",
    "II - segundo.",
    "§ 1º Parágrafo um.",
    "[nota da transcrição: dúvida no § 1º]",
    "Parágrafo único. Não deveria existir.",
    "CAPÍTULO II",
    "Art. 2º Caput dois.",
]


def alterar(
    acao: str, dispositivo: tuple[str, ...] = (), texto: str = "", artigo: str = "1"
) -> list[str]:
    alteracao = AlteracaoDispositivo(
        "Lei nº 9/2020", artigo, AcaoAlteracao(acao), dispositivo, texto
    )
    return consolidar(BASE, [alteracao])


def test_substitui_o_caput_e_conserva_o_restante() -> None:
    linhas = alterar("substituir", texto="Art. 1º Novo caput:")

    assert linhas[1:3] == [
        "Art. 1º Novo caput: (Redação dada pela Lei nº 9/2020)",
        "I - primeiro:",
    ]


def test_substitui_alinea_dentro_do_inciso() -> None:
    linhas = alterar("substituir", ("I", "b)"), "b) alínea nova;")

    assert linhas[3:6] == [
        "a) alínea a;",
        "b) alínea nova; (Redação dada pela Lei nº 9/2020)",
        "II - segundo.",
    ]


def test_revoga_o_dispositivo_com_o_que_esta_dentro_dele() -> None:
    linhas = alterar("revogar", ("I",))

    assert linhas[1:4] == [
        "Art. 1º Caput um:",
        "I - (Revogado pela Lei nº 9/2020)",
        "II - segundo.",
    ]


def test_revoga_artigo_inteiro_sem_tocar_na_divisao_seguinte() -> None:
    linhas = alterar("revogar")

    assert linhas[:3] == [
        "CAPÍTULO I",
        "Art. 1º (Revogado pela Lei nº 9/2020)",
        "CAPÍTULO II",
    ]


def test_acrescenta_depois_do_dispositivo_indicado() -> None:
    linhas = alterar("acrescentar", ("II",), "III - terceiro.")

    assert linhas[5:7] == ["II - segundo.", "III - terceiro. (Incluído pela Lei nº 9/2020)"]


def test_substituir_bloco_troca_o_dispositivo_e_as_alineas() -> None:
    linhas = alterar("substituir_bloco", ("I",), "I - novo:\na) única.")

    assert linhas[2:5] == [
        "I - novo: (Redação dada pela Lei nº 9/2020)",
        "a) única. (Redação dada pela Lei nº 9/2020)",
        "II - segundo.",
    ]


def test_nota_da_transcricao_sai_com_o_dispositivo_substituido() -> None:
    linhas = alterar("substituir", ("§ 1º",), "§ 1º Novo.")

    assert not any("[nota" in linha for linha in linhas)


def test_anotar_acrescenta_nota_sem_mudar_o_texto() -> None:
    linhas = alterar("anotar", texto="prazo suspenso")

    assert linhas[2] == "[nota da consolidação: prazo suspenso (Lei nº 9/2020)]"
    assert linhas[1] == BASE[1]


def test_dispositivo_inexistente_informa_onde_procurou() -> None:
    with pytest.raises(ErroConversao, match=r"art\. 1.*IX"):
        alterar("revogar", ("IX",))
    with pytest.raises(ErroConversao, match=r"art\. 77"):
        alterar("revogar", artigo="77")


BASE_COM_TABELAS = [
    "ANEXO II",
    "TABELA 2 - VÃOS",
    "| Poço | m² |",
    "| A | 2,25 |",
    "* Nota da tabela.",
    "TABELA 3 - AFASTAMENTOS",
    "| Lateral | 1,50 |",
    "ANEXO III",
]


def test_substitui_a_tabela_inteira_e_assina_so_o_titulo() -> None:
    alteracao = AlteracaoDispositivo(
        "Lei nº 9/2020",
        "",
        AcaoAlteracao.SUBSTITUIR_BLOCO,
        ("TABELA 2",),
        "TABELA 2 - VÃOS\n| Poço | m² |\n| A | 9,00 |",
    )

    assert consolidar(BASE_COM_TABELAS, [alteracao]) == [
        "ANEXO II",
        "TABELA 2 - VÃOS (Redação dada pela Lei nº 9/2020)",
        "| Poço | m² |",
        "| A | 9,00 |",
        *BASE_COM_TABELAS[5:],
    ]


def test_revogacao_com_texto_conserva_o_nome_do_dispositivo() -> None:
    linhas = alterar("revogar", ("I",), "I - ZONA 2 (PORTO)")

    assert linhas[2] == "I - ZONA 2 (PORTO) (Revogado pela Lei nº 9/2020)"
