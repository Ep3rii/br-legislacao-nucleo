from dataclasses import replace

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.norma_a_incluir import NormaAIncluir
from br_legislacao_nucleo.organizacao.grafico_situacao import desenhar_grafico
from br_legislacao_nucleo.organizacao.grau_confianca import GrauConfianca
from br_legislacao_nucleo.organizacao.qualidade_norma import QualidadeNorma
from br_legislacao_nucleo.organizacao.situacao_acervo import agrupar_por_ente


def avaliar(ficha: FichaNorma, notas: int = 0, lacunas: tuple[str, ...] = ()) -> QualidadeNorma:
    return QualidadeNorma(ficha, "digital", "automatica", 1, 0, notas, lacunas, GrauConfianca.ALTA)


def test_separa_entes_e_categorias_em_feitas_e_pendentes(ficha: FichaNorma) -> None:
    estado = replace(ficha, ente="maranhao", tema="servidores")
    qualidades = [
        avaliar(estado),
        avaliar(replace(estado, pendencias=("Falta o Anexo I.",))),
        avaliar(replace(ficha, ente="sao-luis", tema="servidores"), lacunas=("7",)),
    ]
    a_incluir = [NormaAIncluir("Lei nº 1/2020", "sao-luis", "servidores", "Mudou a tabela.")]

    maranhao, sao_luis = agrupar_por_ente(qualidades, a_incluir)

    (servidores,) = maranhao.categorias
    assert (maranhao.ente, servidores.tema) == ("maranhao", "servidores")
    assert (len(servidores.feitas), servidores.total_pendentes) == (1, 1)
    assert sao_luis.categorias[0].total_pendentes == 2


def test_observacao_e_nota_da_transcricao_nao_tornam_a_norma_pendente(ficha: FichaNorma) -> None:
    (acervo,) = agrupar_por_ente([avaliar(replace(ficha, observacoes=("Erro.",)), notas=3)], [])

    assert len(acervo.categorias[0].feitas) == 1


def test_grafico_traz_os_numeros_de_cada_barra_e_escapa_o_texto(ficha: FichaNorma) -> None:
    qualidades = [avaliar(ficha), avaliar(ficha), avaliar(replace(ficha, pendencias=("Falta.",)))]
    (acervo,) = agrupar_por_ente(qualidades, [])

    svg = desenhar_grafico(acervo, "A & B", {"tributario": "Tributário"}, maior_total=3)

    assert svg.startswith("<svg")
    assert "A &amp; B" in svg
    assert "Tributário" in svg
    assert "2 feitas, 1 pendente<" in svg


def test_grafico_nao_desenha_segmento_vazio(ficha: FichaNorma) -> None:
    (acervo,) = agrupar_por_ente([avaliar(ficha)], [])

    assert '<path class="pendente"' not in desenhar_grafico(acervo, "Acervo", {}, maior_total=1)
