import logging
from collections.abc import Callable
from datetime import date

from br_legislacao_nucleo.aplicacao.verificador_texto import verificar_texto_da_norma
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.coleta.cliente_http import ClienteHttp
from br_legislacao_nucleo.coleta.erro_coleta import ErroColeta
from br_legislacao_nucleo.conversao.classificador_blocos import classificar_paragrafos
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.extrator_data_ato import extrair_data_ato
from br_legislacao_nucleo.conversao.extrator_texto_html import extrair_paragrafos_html
from br_legislacao_nucleo.conversao.extrator_texto_pdf import extrair_paragrafos_pdf
from br_legislacao_nucleo.conversao.normalizador_grafia import normalizar_grafia
from br_legislacao_nucleo.conversao.renderizador_markdown import renderizar_markdown
from br_legislacao_nucleo.conversao.segmentador_artigos import segmentar_artigos
from br_legislacao_nucleo.conversao.seletor_link_pdf import selecionar_link_pdf
from br_legislacao_nucleo.conversao.texto_extraido import TextoExtraido
from br_legislacao_nucleo.publicacao.repositorio_textos import RepositorioTextos
from br_legislacao_nucleo.publicacao.resultado_coleta import ResultadoColeta
from br_legislacao_nucleo.publicacao.situacao_coleta import SituacaoColeta
from br_legislacao_nucleo.publicacao.texto_convertido import TextoConvertido

_PARAGRAFOS_COM_A_DATA = 40


class ColetorNormas:
    def __init__(
        self,
        cliente_http: ClienteHttp,
        repositorio_textos: RepositorioTextos,
        data_atual: Callable[[], date],
        registrador: logging.Logger,
    ) -> None:
        self._cliente_http = cliente_http
        self._repositorio_textos = repositorio_textos
        self._data_atual = data_atual
        self._registrador = registrador

    def coletar(self, ficha: FichaNorma) -> ResultadoColeta:
        """Falha de uma norma vira resultado, para não interromper a coleta das demais."""
        try:
            gravou = self._repositorio_textos.gravar(self._converter(ficha))
        except (ErroColeta, ErroConversao) as erro:
            self._registrador.error(
                "norma_falhou", extra={"campos": {"norma_id": ficha.id, "erro": str(erro)}}
            )
            return ResultadoColeta(ficha.id, SituacaoColeta.FALHOU, str(erro))
        situacao = SituacaoColeta.ATUALIZADA if gravou else SituacaoColeta.SEM_MUDANCA
        self._registrador.info(
            "norma_coletada", extra={"campos": {"norma_id": ficha.id, "situacao": situacao}}
        )
        return ResultadoColeta(ficha.id, situacao)

    def _converter(self, ficha: FichaNorma) -> TextoConvertido:
        url_texto, extraido = self._baixar_texto(ficha)
        verificar_texto_da_norma(ficha, extraido.paragrafos)
        blocos = classificar_paragrafos(_remover_trecho_ignorado(ficha, extraido.paragrafos))
        return TextoConvertido(
            ficha=ficha,
            url_texto=url_texto,
            markdown=renderizar_markdown(blocos),
            artigos=segmentar_artigos(ficha.id, blocos),
            data_ato=extrair_data_ato(
                extraido.paragrafos[:_PARAGRAFOS_COM_A_DATA], ficha.trecho_identificador
            ),
            coletado_em=self._data_atual(),
            trechos_riscados_omitidos=extraido.trechos_riscados_omitidos,
        )

    def _baixar_texto(self, ficha: FichaNorma) -> tuple[str, TextoExtraido]:
        resposta = self._cliente_http.baixar(ficha.url_oficial)
        if ficha.formato is FormatoFonte.PDF:
            return ficha.url_oficial, extrair_paragrafos_pdf(resposta.corpo)
        if ficha.padrao_arquivo_pdf is None:
            return ficha.url_oficial, extrair_paragrafos_html(resposta.corpo, ficha.seletor_css)
        url_pdf = selecionar_link_pdf(resposta.corpo, resposta.url_final, ficha.padrao_arquivo_pdf)
        return url_pdf, extrair_paragrafos_pdf(self._cliente_http.baixar(url_pdf).corpo)


def _remover_trecho_ignorado(ficha: FichaNorma, paragrafos: list[str]) -> list[str]:
    if ficha.trecho_ignorado is None:
        return paragrafos
    limpos = (
        normalizar_grafia(paragrafo.replace(ficha.trecho_ignorado, "")) for paragrafo in paragrafos
    )
    return [paragrafo for paragrafo in limpos if paragrafo]
