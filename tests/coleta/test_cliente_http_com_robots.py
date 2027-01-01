import pytest

from br_legislacao_nucleo.coleta.cliente_http_com_robots import ClienteHttpComRobots
from br_legislacao_nucleo.coleta.erro_coleta import ErroColeta
from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp


class ClienteHttpGravado:
    def __init__(self, paginas: dict[str, bytes | ErroColeta]) -> None:
        self.paginas = paginas
        self.pedidos: list[str] = []

    def baixar(self, url: str) -> RespostaHttp:
        self.pedidos.append(url)
        pagina = self.paginas[url]
        if isinstance(pagina, ErroColeta):
            raise pagina
        return RespostaHttp(url_final=url, corpo=pagina)


ROBOTS = "https://orgao.gov.br/robots.txt"


def erro_http(status: int) -> ErroColeta:
    return ErroColeta("falhou", url=ROBOTS, temporaria=False, status_http=status)


def test_recusa_endereco_proibido_sem_baixar() -> None:
    gravado = ClienteHttpGravado({ROBOTS: b"User-agent: *\nDisallow: /privado"})
    cliente = ClienteHttpComRobots(gravado, agente="coletor")

    with pytest.raises(ErroColeta, match=r"robots\.txt"):
        cliente.baixar("https://orgao.gov.br/privado/lei")
    assert gravado.pedidos == [ROBOTS]


def test_consulta_robots_uma_vez_por_site() -> None:
    lei = "https://orgao.gov.br/lei"
    gravado = ClienteHttpGravado({ROBOTS: b"User-agent: *\nDisallow: /privado", lei: b"texto"})
    cliente = ClienteHttpComRobots(gravado, agente="coletor")

    cliente.baixar(lei)
    cliente.baixar(lei)

    assert gravado.pedidos.count(ROBOTS) == 1


def test_robots_inexistente_libera_o_site() -> None:
    lei = "https://orgao.gov.br/lei"
    gravado = ClienteHttpGravado({ROBOTS: erro_http(404), lei: b"texto"})

    assert ClienteHttpComRobots(gravado, agente="coletor").baixar(lei).corpo == b"texto"


def test_robots_indisponivel_bloqueia_por_cautela() -> None:
    gravado = ClienteHttpGravado({ROBOTS: erro_http(503)})

    with pytest.raises(ErroColeta, match="503"):
        ClienteHttpComRobots(gravado, agente="coletor").baixar("https://orgao.gov.br/lei")


def test_site_fora_do_ar_e_consultado_uma_vez_so() -> None:
    gravado = ClienteHttpGravado({ROBOTS: erro_http(503)})
    cliente = ClienteHttpComRobots(gravado, agente="coletor")

    for caminho in ("lei-1", "lei-2"):
        with pytest.raises(ErroColeta):
            cliente.baixar(f"https://orgao.gov.br/{caminho}")
    assert gravado.pedidos == [ROBOTS]
