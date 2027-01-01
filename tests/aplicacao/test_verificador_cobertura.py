from dataclasses import replace

import pytest

from br_legislacao_nucleo.aplicacao.verificador_cobertura import verificar_cobertura
from br_legislacao_nucleo.conversao.classificador_blocos import classificar_paragrafos
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.segmentador_norma import SegmentadorNorma

BLOCOS = classificar_paragrafos(["Art. 1º Texto.", "ANEXO I", "a) capacete;"])


def test_segmentacao_completa_e_aceita() -> None:
    verificar_cobertura("nr-06", BLOCOS, SegmentadorNorma("nr-06").segmentar(BLOCOS))


def test_texto_perdido_interrompe_a_publicacao() -> None:
    artigos = SegmentadorNorma("nr-06").segmentar(BLOCOS)
    artigos[-1] = replace(artigos[-1], texto="")

    with pytest.raises(ErroConversao, match=r"nr-06.*capacete"):
        verificar_cobertura("nr-06", BLOCOS, artigos)
