from http import HTTPStatus
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import OpenerDirector, Request

from br_legislacao_nucleo.coleta.erro_coleta import ErroColeta
from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp

_STATUS_TEMPORARIOS = {HTTPStatus.REQUEST_TIMEOUT, HTTPStatus.TOO_MANY_REQUESTS}


class ClienteHttpUrllib:
    def __init__(self, abridor: OpenerDirector, agente: str, limite_segundos: float = 60) -> None:
        self._abridor = abridor
        self._agente = agente
        self._limite_segundos = limite_segundos

    def baixar(self, url: str) -> RespostaHttp:
        requisicao = Request(url, headers={"User-Agent": self._agente})
        try:
            with self._abridor.open(requisicao, timeout=self._limite_segundos) as resposta:
                return RespostaHttp(url_final=resposta.url, corpo=resposta.read())
        except HTTPError as erro:
            temporaria = (
                erro.code >= HTTPStatus.INTERNAL_SERVER_ERROR or erro.code in _STATUS_TEMPORARIOS
            )
            raise ErroColeta(
                "o site recusou o pedido", url=url, temporaria=temporaria, status_http=erro.code
            ) from erro
        # OSError cobre URLError, tempo esgotado, falha de certificado e conexão derrubada.
        except (OSError, HTTPException) as erro:
            raise ErroColeta(f"falha de conexão ({erro})", url=url, temporaria=True) from erro
