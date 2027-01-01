import json

import pytest

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.extrator_texto_articulado import extrair_paragrafos_articulados

URN = "urn:lex:br:federal:lei:2018-08-14;13709"
Dispositivo = dict[str, object]


def versao(rotulo: str | None, texto: str, tipo: str = "Original_Version") -> Dispositivo:
    return {"name": rotulo, "text": texto, "legislationType": tipo}


def dispositivo(
    ancora: str, versoes: object, filhos: list[Dispositivo] | None = None
) -> Dispositivo:
    return {
        "legislationIdentifier": f"{URN}!{ancora}",
        "workExample": versoes,
        "hasPart": filhos or [],
    }


def extrair(*filhos: Dispositivo) -> list[str]:
    norma = {"headline": "Lei nº 13.709, de 14 de agosto de 2018", "hasPart": {"hasPart": filhos}}
    return extrair_paragrafos_articulados(json.dumps(norma).encode()).paragrafos[1:]


def test_titulo_da_norma_abre_o_texto() -> None:
    norma = {"headline": "Lei nº 1", "hasPart": {"hasPart": []}}

    assert extrair_paragrafos_articulados(json.dumps(norma).encode()).paragrafos == ["Lei nº 1"]


def test_une_rotulo_do_artigo_ao_caput() -> None:
    caput = dispositivo("art1_cpt", versao(None, "Esta Lei dispõe:"))
    inciso = dispositivo("art1_cpt_inc1", versao("I –", "a <span>privacidade</span>;"))

    assert extrair(dispositivo("art1", versao("Art. 1º", ""), [caput, inciso])) == [
        "Art. 1º Esta Lei dispõe:",
        "I – a privacidade;",
    ]


def test_divisao_e_seu_nome_ficam_em_paragrafos_proprios() -> None:
    capitulo = dispositivo("cap1", versao("CAPÍTULO I", "DISPOSIÇÕES PRELIMINARES"))

    assert extrair(capitulo) == ["CAPÍTULO I", "DISPOSIÇÕES PRELIMINARES"]


def test_usa_so_a_versao_mais_recente() -> None:
    antiga = versao("§ 1º", "Antigo.") | {"legislationLegalForce": "NotInForce"}
    atual = versao("§ 1º", "(Revogado)", "Repeal_Version")

    assert extrair(dispositivo("art7_par1", [antiga, atual])) == ["§ 1º (Revogado)"]


def test_omite_dispositivo_suprimido_com_os_filhos() -> None:
    filho = dispositivo("art55-1_cpt", versao(None, "(Suprimido)", "Suppression_Version"))

    assert (
        extrair(dispositivo("art55-1", versao("Art. 55-A.", "", "Suppression_Version"), [filho]))
        == []
    )


def test_texto_dado_a_outra_lei_fica_entre_aspas() -> None:
    alteracao = dispositivo("art60_cpt_alt1_art7", versao("Art. 7º", ""))
    caput = dispositivo("art60_cpt_alt1_art7_cpt", versao(None, "Novo texto."))

    assert extrair(alteracao | {"hasPart": [caput]}) == ["“Art. 7º Novo texto.”"]


def test_norma_sem_texto_articulado_e_recusada() -> None:
    with pytest.raises(ErroConversao, match="articulado"):
        extrair_paragrafos_articulados(b'{"headline": "Decreto"}')
