import json

import pytest

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.seletor_publicacao_senado import selecionar_publicacao_senado
from br_legislacao_nucleo.conversao.versao_texto import VersaoTexto

ORIGINAL = {"tipo": "PUB", "idBinario": "1", "temTexto": "S"}
COMPILADA = {"tipo": "ATMVACD", "idBinario": "2", "temTexto": "S"}
TRADUZIDA = {"tipo": "ATMVATRA", "idBinario": "3", "temTexto": "S"}


def montar_resposta(publicacoes: object) -> bytes:
    documento = {"id": "552282", "publicacoes": {"publicacao": publicacoes}}
    return json.dumps({"DetalheDocumento": {"documentos": {"documento": [documento]}}}).encode()


def test_prefere_a_compilacao_vigente_em_portugues() -> None:
    publicacao = selecionar_publicacao_senado(montar_resposta([ORIGINAL, TRADUZIDA, COMPILADA]))

    assert publicacao.url == "https://legis.senado.leg.br/norma/552282/publicacao/2"
    assert publicacao.versao is VersaoTexto.COMPILADA


def test_sem_compilacao_usa_a_original_e_a_identifica() -> None:
    # A API devolve um objeto, e não uma lista, quando há uma só publicação.
    assert selecionar_publicacao_senado(montar_resposta(ORIGINAL)).versao is VersaoTexto.ORIGINAL


@pytest.mark.parametrize(
    "corpo", [b"<html>", b'{"DetalheDocumento": {}}', montar_resposta([TRADUZIDA])]
)
def test_resposta_sem_texto_utilizavel_e_recusada(corpo: bytes) -> None:
    with pytest.raises(ErroConversao, match="Senado"):
        selecionar_publicacao_senado(corpo)
