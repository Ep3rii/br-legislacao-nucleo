from http import HTTPStatus
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

from br_legislacao_nucleo.coleta.cliente_http import ClienteHttp
from br_legislacao_nucleo.coleta.erro_coleta import ErroColeta
from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp


class ClienteHttpComRobots:
    """Só baixa o que o robots.txt do órgão permite a programas automáticos."""

    def __init__(self, cliente_http: ClienteHttp, agente: str) -> None:
        self._cliente_http = cliente_http
        self._agente = agente
        self._regras_por_site: dict[str, RobotFileParser] = {}

    def baixar(self, url: str) -> RespostaHttp:
        partes = urlsplit(url)
        site = f"{partes.scheme}://{partes.netloc}"
        if site not in self._regras_por_site:
            self._regras_por_site[site] = self._ler_regras(f"{site}/robots.txt")
        if not self._regras_por_site[site].can_fetch(self._agente, url):
            raise ErroColeta("coleta proibida pelo robots.txt do site", url=url, temporaria=False)
        return self._cliente_http.baixar(url)

    def _ler_regras(self, url_robots: str) -> RobotFileParser:
        regras = RobotFileParser(url_robots)
        regras.parse(self._baixar_robots(url_robots).splitlines())
        return regras

    def _baixar_robots(self, url_robots: str) -> str:
        try:
            return self._cliente_http.baixar(url_robots).corpo.decode("utf-8", errors="replace")
        except ErroColeta as erro:
            # RFC 9309: robots.txt ausente (4xx) libera o site; indisponível (5xx) o bloqueia.
            if erro.status_http and erro.status_http < HTTPStatus.INTERNAL_SERVER_ERROR:
                return ""
            raise
