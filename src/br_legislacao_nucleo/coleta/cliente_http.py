from typing import Protocol

from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp


class ClienteHttp(Protocol):
    def baixar(self, url: str) -> RespostaHttp:
        """Baixa o endereço ou lança `ErroColeta`."""
        ...
