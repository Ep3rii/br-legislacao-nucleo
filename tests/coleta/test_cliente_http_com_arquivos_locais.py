from pathlib import Path

from br_legislacao_nucleo.coleta.cliente_http_com_arquivos_locais import (
    ClienteHttpComArquivosLocais,
)
from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp


class ClienteHttpDaRede:
    def baixar(self, url: str) -> RespostaHttp:
        return RespostaHttp(url_final=url, corpo=b"rede")


def test_usa_o_arquivo_salvo_e_mantem_o_endereco_oficial(tmp_path: Path) -> None:
    arquivo = tmp_path / "lei.pdf"
    arquivo.write_bytes(b"local")
    cliente = ClienteHttpComArquivosLocais(ClienteHttpDaRede(), {"https://a.gov.br/1": arquivo})

    assert cliente.baixar("https://a.gov.br/1") == RespostaHttp("https://a.gov.br/1", b"local")


def test_endereco_sem_arquivo_vai_para_a_rede() -> None:
    cliente = ClienteHttpComArquivosLocais(ClienteHttpDaRede(), {})

    assert cliente.baixar("https://a.gov.br/2").corpo == b"rede"
