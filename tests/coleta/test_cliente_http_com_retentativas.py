import pytest

from br_legislacao_nucleo.coleta.cliente_http_com_retentativas import ClienteHttpComRetentativas
from br_legislacao_nucleo.coleta.erro_coleta import ErroColeta
from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp


class ClienteHttpInstavel:
    def __init__(self, falhas: list[ErroColeta]) -> None:
        self.falhas = falhas
        self.chamadas = 0

    def baixar(self, url: str) -> RespostaHttp:
        self.chamadas += 1
        if self.falhas:
            raise self.falhas.pop(0)
        return RespostaHttp(url_final=url, corpo=b"ok")


def falha(*, temporaria: bool) -> ErroColeta:
    return ErroColeta("falhou", url="https://exemplo", temporaria=temporaria)


def test_repete_falha_temporaria_com_espera_crescente() -> None:
    esperas: list[float] = []
    instavel = ClienteHttpInstavel([falha(temporaria=True), falha(temporaria=True)])
    cliente = ClienteHttpComRetentativas(instavel, aguardar=esperas.append, tentativas=3)

    assert cliente.baixar("https://exemplo").corpo == b"ok"
    assert esperas == [2.0, 4.0]


def test_nao_repete_falha_definitiva() -> None:
    instavel = ClienteHttpInstavel([falha(temporaria=False)])
    cliente = ClienteHttpComRetentativas(instavel, aguardar=lambda _: None, tentativas=3)

    with pytest.raises(ErroColeta):
        cliente.baixar("https://exemplo")
    assert instavel.chamadas == 1


def test_desiste_depois_do_limite() -> None:
    instavel = ClienteHttpInstavel([falha(temporaria=True) for _ in range(5)])
    cliente = ClienteHttpComRetentativas(instavel, aguardar=lambda _: None, tentativas=3)

    with pytest.raises(ErroColeta):
        cliente.baixar("https://exemplo")
    assert instavel.chamadas == 3
