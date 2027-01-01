from collections.abc import Mapping
from pathlib import Path

from br_legislacao_nucleo.coleta.cliente_http import ClienteHttp
from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp


class ClienteHttpComArquivosLocais:
    """Entrega o arquivo que uma pessoa salvou pelo navegador, quando o site não aceita programas.

    O endereço devolvido continua a ser o oficial, porque é ele a fonte do texto publicado.
    """

    def __init__(self, cliente_http: ClienteHttp, arquivos_por_url: Mapping[str, Path]) -> None:
        self._cliente_http = cliente_http
        self._arquivos_por_url = arquivos_por_url

    def baixar(self, url: str) -> RespostaHttp:
        arquivo = self._arquivos_por_url.get(url)
        if arquivo is None:
            return self._cliente_http.baixar(url)
        return RespostaHttp(url_final=url, corpo=arquivo.read_bytes())
