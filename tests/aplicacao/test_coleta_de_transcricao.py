import json
import logging
from datetime import date
from pathlib import Path

from br_legislacao_nucleo.aplicacao.coletor_normas import ColetorNormas
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp
from br_legislacao_nucleo.publicacao.repositorio_textos import RepositorioTextos
from br_legislacao_nucleo.publicacao.resultado_coleta import ResultadoColeta
from br_legislacao_nucleo.publicacao.situacao_coleta import SituacaoColeta

FICHA = FichaNorma(
    id="lei-digitalizada",
    titulo="Lei Digitalizada",
    especie="lei",
    identificador="Lei nº 55/2021",
    tema="teste",
    url_oficial="https://orgao.gov.br/lei-55.pdf",
    trecho_identificador="LEI Nº 55",
    formato=FormatoFonte.TRANSCRICAO,
    versao_texto="original",
)
TRANSCRICAO = "LEI Nº 55, DE 2 DE MARÇO DE 2021.\n\nArt. 1º " + "Dispositivo lido. " * 40 + "\n"


class ClienteHttpProibido:
    def baixar(self, url: str) -> RespostaHttp:
        raise AssertionError(f"a transcrição não deveria acessar a rede: {url}")


def coletar_transcricao(raiz: Path) -> ResultadoColeta:
    return ColetorNormas(
        cliente_http=ClienteHttpProibido(),
        pasta_transcricoes=raiz / "transcricoes",
        repositorio_textos=RepositorioTextos(raiz),
        data_atual=lambda: date(2026, 1, 1),
        registrador=logging.getLogger("teste"),
    ).coletar(FICHA)


def test_transcricao_e_publicada_com_aviso_de_ocr_e_link_do_original(tmp_path: Path) -> None:
    (tmp_path / "transcricoes").mkdir()
    arquivo = tmp_path / "transcricoes/lei-digitalizada.txt"
    arquivo.write_text(TRANSCRICAO, encoding="utf-8")

    resultado = coletar_transcricao(tmp_path)

    markdown = (tmp_path / "textos/markdown/lei-digitalizada.md").read_text(encoding="utf-8")
    linhas = (tmp_path / "textos/jsonl/lei-digitalizada.jsonl").read_text("utf-8").splitlines()
    artigo = json.loads(linhas[1])
    assert resultado.situacao is SituacaoColeta.ATUALIZADA
    assert "lido_por_ocr: true" in markdown
    assert "Texto lido por OCR" in markdown
    assert f"]({FICHA.url_oficial})" in markdown
    assert "pode ter sido alterado" in markdown
    assert artigo["lido_por_ocr"] is True
    assert artigo["fonte"] == FICHA.url_oficial


def test_transcricao_ausente_informa_o_arquivo_esperado(tmp_path: Path) -> None:
    resultado = coletar_transcricao(tmp_path)

    assert resultado.situacao is SituacaoColeta.FALHOU
    assert "lei-digitalizada.txt" in resultado.detalhe
