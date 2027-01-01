from collections.abc import Callable

from br_legislacao_nucleo.coleta.cliente_http import ClienteHttp
from br_legislacao_nucleo.coleta.erro_coleta import ErroColeta
from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp

_ESPERA_INICIAL_SEGUNDOS = 2.0


class ClienteHttpComRetentativas:
    """Repete apenas falhas temporárias, dobrando a espera para não sobrecarregar o órgão."""

    def __init__(
        self, cliente_http: ClienteHttp, aguardar: Callable[[float], None], tentativas: int = 3
    ) -> None:
        self._cliente_http = cliente_http
        self._aguardar = aguardar
        self._tentativas = tentativas

    def baixar(self, url: str) -> RespostaHttp:
        for tentativa in range(1, self._tentativas):
            try:
                return self._cliente_http.baixar(url)
            except ErroColeta as erro:
                self._aguardar_ou_desistir(erro, tentativa)
        return self._cliente_http.baixar(url)

    def _aguardar_ou_desistir(self, erro: ErroColeta, tentativa: int) -> None:
        if not erro.temporaria:
            raise erro
        self._aguardar(_ESPERA_INICIAL_SEGUNDOS * 2 ** (tentativa - 1))
