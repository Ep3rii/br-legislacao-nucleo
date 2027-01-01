from collections.abc import Callable
from dataclasses import replace

import pytest

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.organizacao.extrator_ligacoes import extrair_ligacoes
from br_legislacao_nucleo.organizacao.indice_normas import IndiceNormas
from br_legislacao_nucleo.organizacao.ligacao_norma import LigacaoNorma
from br_legislacao_nucleo.organizacao.tipo_relacao import TipoRelacao
from br_legislacao_nucleo.organizacao.trecho_publicado import TrechoPublicado

CriarTrecho = Callable[..., TrechoPublicado]


@pytest.fixture
def indice(ficha: FichaNorma) -> IndiceNormas:
    codigo = replace(ficha, id="codigo", identificador="Lei municipal nº 6.289/2017")
    return IndiceNormas([ficha, codigo])


def extrair_uma(ficha: FichaNorma, trecho: TrechoPublicado, indice: IndiceNormas) -> LigacaoNorma:
    (ligacao,) = extrair_ligacoes(ficha, [trecho], indice)
    return ligacao


def test_alteracao_aponta_os_artigos_transcritos_entre_aspas(
    ficha: FichaNorma, criar_trecho: CriarTrecho, indice: IndiceNormas
) -> None:
    texto = (
        "Art. 1º Os dispositivos da Lei nº 6.289, de 28 de dezembro de 2017, passam a vigorar:\n"
        '"Art. 190 (...)\n§ 5º Novo prazo." (NR)\n"Art. 319 (...)" (NR)'
    )

    ligacao = extrair_uma(ficha, criar_trecho("art-1", texto), indice)

    assert ligacao.relacao is TipoRelacao.ALTERA
    assert ligacao.destino_id == "codigo"
    assert ligacao.dispositivos == ("art. 190", "art. 319")


def test_revogacao_le_a_lista_de_dispositivos(
    ficha: FichaNorma, criar_trecho: CriarTrecho, indice: IndiceNormas
) -> None:
    texto = (
        "Art. 3º Ficam revogados os seguintes dispositivos da Lei nº 6.289/2017:\n"
        "I - o inciso VIII do art. 20;\nII - o art. 245."
    )

    ligacao = extrair_uma(ficha, criar_trecho("art-3", texto), indice)

    assert ligacao.relacao is TipoRelacao.REVOGA
    assert ligacao.dispositivos == ("art. 20", "art. 245")


@pytest.mark.parametrize(
    ("texto", "relacao"),
    [
        ("Art. 2º (Redação dada pela Lei nº 9.999/2015)", TipoRelacao.ALTERADA_POR),
        ("§ 1º (Revogado pela Lei nº 9.999/2015)", TipoRelacao.REVOGADA_POR),
        ("Regulamenta a Lei nº 9.999/2015.", TipoRelacao.REGULAMENTA),
        ("Observa-se a Lei nº 9.999/2015.", TipoRelacao.CITA),
        ("Art. 2º Fica incluído o art. 80-A à Lei nº 9.999/2015:", TipoRelacao.ALTERA),
        ("O art. 2º da Lei nº 9.999/2015 e seu inc. I, passam a vigorar:", TipoRelacao.ALTERA),
        ("o) (Revogado - Lei nº 9.999/15)", TipoRelacao.REVOGADA_POR),
        ("(NR – Lei nº 9.999/2015) XIV [redação revogada omitida]", TipoRelacao.ALTERADA_POR),
        ("O Executivo deverá alterar a Lei nº 9.999/2015.", TipoRelacao.CITA),
        ("Veja a Lei nº 9.999/2015. (Redação dada pela EC nº 1)", TipoRelacao.CITA),
    ],
)
def test_classifica_a_relacao_pela_frase(
    ficha: FichaNorma,
    criar_trecho: CriarTrecho,
    indice: IndiceNormas,
    texto: str,
    relacao: TipoRelacao,
) -> None:
    ligacao = extrair_uma(ficha, criar_trecho("art-2", texto), indice)

    assert ligacao.relacao is relacao
    assert ligacao.destino_id is None
    assert ligacao.destino == "Lei nº 9.999/2015"


def test_ignora_a_propria_norma_e_as_notas_da_transcricao(
    ficha: FichaNorma, criar_trecho: CriarTrecho, indice: IndiceNormas
) -> None:
    texto = "LEI Nº 6.940, DE 27 DE DEZEMBRO DE 2021.\n[nota da transcrição: a Lei nº 1/2001]"

    assert extrair_ligacoes(ficha, [criar_trecho("preambulo", texto)], indice) == []


def test_citacao_repetida_no_mesmo_artigo_vira_uma_ligacao(
    ficha: FichaNorma, criar_trecho: CriarTrecho, indice: IndiceNormas
) -> None:
    texto = "Art. 9º Vale a Lei nº 5/2001.\n§ 1º A Lei nº 5/2001 prevalece."

    assert len(extrair_ligacoes(ficha, [criar_trecho("art-9", texto)], indice)) == 1


def test_cada_citacao_da_frase_tem_a_propria_relacao(
    ficha: FichaNorma, criar_trecho: CriarTrecho, indice: IndiceNormas
) -> None:
    texto = (
        "Altera o art. 408 da Lei nº 1/2017, e revoga o Decreto nº 5/2020 e o Decreto nº 6/2020."
    )

    ligacoes = extrair_ligacoes(ficha, [criar_trecho("preambulo", texto)], indice)

    assert [(ligacao.relacao, ligacao.dispositivos) for ligacao in ligacoes] == [
        (TipoRelacao.ALTERA, ("art. 408",)),
        (TipoRelacao.REVOGA, ()),
        (TipoRelacao.REVOGA, ()),
    ]
