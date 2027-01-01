from collections.abc import Callable
from dataclasses import replace

import pytest

from br_legislacao_nucleo.catalogo.conferencia import Conferencia
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.organizacao.avaliador_qualidade import avaliar_qualidade
from br_legislacao_nucleo.organizacao.grau_confianca import GrauConfianca
from br_legislacao_nucleo.organizacao.trecho_publicado import TrechoPublicado

CriarTrecho = Callable[..., TrechoPublicado]


def test_texto_digital_sem_lacunas_tem_confianca_alta(
    ficha: FichaNorma, criar_trecho: CriarTrecho
) -> None:
    qualidade = avaliar_qualidade(ficha, [criar_trecho("art-1"), criar_trecho("art-2")])

    assert qualidade.confianca is GrauConfianca.ALTA
    assert qualidade.leitura == "texto digital"
    assert qualidade.artigos == 2


def test_lacuna_derruba_a_confianca_do_texto_digital(
    ficha: FichaNorma, criar_trecho: CriarTrecho
) -> None:
    qualidade = avaliar_qualidade(ficha, [criar_trecho("art-1"), criar_trecho("art-3")])

    assert qualidade.confianca is GrauConfianca.MEDIA
    assert qualidade.lacunas == ("2",)


def test_lacuna_que_ja_existe_no_original_nao_conta(
    ficha: FichaNorma, criar_trecho: CriarTrecho
) -> None:
    conferida = replace(ficha, artigos_ausentes_no_original=("2",))

    qualidade = avaliar_qualidade(conferida, [criar_trecho("art-1"), criar_trecho("art-3")])

    assert qualidade.confianca is GrauConfianca.ALTA


@pytest.mark.parametrize(
    ("conferencia", "esperado"),
    [
        (None, GrauConfianca.BAIXA),
        (Conferencia.AMOSTRA, GrauConfianca.MEDIA),
        (Conferencia.INTEGRAL, GrauConfianca.ALTA),
    ],
)
def test_confianca_do_ocr_depende_da_conferencia(
    ficha: FichaNorma,
    criar_trecho: CriarTrecho,
    conferencia: Conferencia | None,
    esperado: GrauConfianca,
) -> None:
    transcrita = replace(ficha, formato=FormatoFonte.TRANSCRICAO, conferencia=conferencia)

    assert avaliar_qualidade(transcrita, [criar_trecho("art-1")]).confianca is esperado


def test_partes_do_mesmo_artigo_contam_uma_vez_e_notas_sao_somadas(
    ficha: FichaNorma, criar_trecho: CriarTrecho
) -> None:
    parte = criar_trecho("art-1", "Art. 1º Texto.\n[nota da transcrição: dúvida]")
    tabela = criar_trecho("tabela-i", tipo="tabela")

    qualidade = avaliar_qualidade(ficha, [parte, replace(parte, id="lei-nova#art-1-p2"), tabela])

    assert (qualidade.artigos, qualidade.tabelas, qualidade.notas) == (1, 1, 2)


def test_artigo_revogado_e_omitido_com_marca_nao_e_lacuna(
    ficha: FichaNorma, criar_trecho: CriarTrecho
) -> None:
    texto = "Art. 1º Texto.\n[redação revogada omitida: Art. 2º] (Revogado)"

    qualidade = avaliar_qualidade(ficha, [criar_trecho("art-1", texto), criar_trecho("art-3")])

    assert qualidade.lacunas == ()


def test_artigos_revogados_em_bloco_nao_sao_lacuna(
    ficha: FichaNorma, criar_trecho: CriarTrecho
) -> None:
    texto = "Art. 1.001 Texto.\nArts. 1.002 a 1.004. (Revogados pela Lei nº 15.040/2024)"
    trechos = [criar_trecho(f"art-{numero}") for numero in range(1, 1001)]
    trechos += [criar_trecho("art-1001", texto), criar_trecho("art-1006")]

    assert avaliar_qualidade(ficha, trechos).lacunas == ("1005",)


def test_intervalo_citado_no_meio_da_frase_nao_explica_lacuna(
    ficha: FichaNorma, criar_trecho: CriarTrecho
) -> None:
    texto = "Art. 1º Aplicam-se os\nArts. 2º a 2º da outra lei, revogados."

    qualidade = avaliar_qualidade(ficha, [criar_trecho("art-1", texto), criar_trecho("art-3")])

    assert qualidade.lacunas == ("2",)
