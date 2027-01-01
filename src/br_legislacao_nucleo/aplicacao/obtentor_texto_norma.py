from pathlib import Path

from br_legislacao_nucleo.aplicacao.texto_obtido import TextoObtido
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.coleta.cliente_http import ClienteHttp
from br_legislacao_nucleo.consolidacao.leitor_consolidacao import ler_consolidacao
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.extrator_texto_articulado import (
    extrair_paragrafos_articulados,
)
from br_legislacao_nucleo.conversao.extrator_texto_html import extrair_paragrafos_html
from br_legislacao_nucleo.conversao.extrator_texto_pdf import extrair_paragrafos_pdf
from br_legislacao_nucleo.conversao.leitor_transcricao import ler_transcricao
from br_legislacao_nucleo.conversao.recorte_edicao import RecorteEdicao
from br_legislacao_nucleo.conversao.seletor_link_pdf import selecionar_link_pdf
from br_legislacao_nucleo.conversao.seletor_publicacao_senado import selecionar_publicacao_senado
from br_legislacao_nucleo.conversao.texto_extraido import TextoExtraido
from br_legislacao_nucleo.conversao.versao_texto import VersaoTexto

_SELETOR_TEXTO_SENADO = "#conteudoPrincipal"
_MOLDURA_DO_SENADO = {
    "[Detalhes da Norma]",
    "Este texto não substitui o original publicado no Diário Oficial.",
    "CÂMARA DOS DEPUTADOS",
    "Centro de Documentação e Informação",
}


class ObtentorTextoNorma:
    """Segue o caminho de cada formato de fonte até o texto da norma."""

    def __init__(self, cliente_http: ClienteHttp, pasta_transcricoes: Path) -> None:
        self._cliente_http = cliente_http
        self._pasta_transcricoes = pasta_transcricoes
        self._caminhos = {
            FormatoFonte.HTML: self._obter_de_html,
            FormatoFonte.PDF: self._obter_de_pdf,
            FormatoFonte.PAGINA_COM_PDF: self._obter_de_pagina_com_pdf,
            FormatoFonte.DADOS_ABERTOS_SENADO: self._obter_do_senado,
            FormatoFonte.ARTICULADO_NORMAS_LEG: self._obter_articulado,
            FormatoFonte.TRANSCRICAO: self._obter_de_transcricao,
            FormatoFonte.CONSOLIDACAO: self._obter_de_consolidacao,
        }

    def obter(self, ficha: FichaNorma) -> TextoObtido:
        caminho = self._caminhos.get(ficha.formato)
        if caminho is None:
            raise ErroConversao(f"{ficha.id}: formato {ficha.formato} não tem texto a baixar")
        return caminho(ficha)

    def _obter_de_html(self, ficha: FichaNorma) -> TextoObtido:
        corpo = self._cliente_http.baixar(ficha.url_oficial).corpo
        extraido = extrair_paragrafos_html(corpo, ficha.seletor_css)
        return TextoObtido(ficha.url_oficial, extraido, VersaoTexto.PUBLICADA_PELO_ORGAO)

    def _obter_de_pdf(self, ficha: FichaNorma) -> TextoObtido:
        return self._baixar_pdf(ficha, ficha.url_oficial)

    def _obter_de_pagina_com_pdf(self, ficha: FichaNorma) -> TextoObtido:
        pagina = self._cliente_http.baixar(ficha.url_oficial)
        padrao = ficha.padrao_arquivo_pdf or ""
        return self._baixar_pdf(ficha, selecionar_link_pdf(pagina.corpo, pagina.url_final, padrao))

    def _obter_do_senado(self, ficha: FichaNorma) -> TextoObtido:
        publicacao = selecionar_publicacao_senado(
            self._cliente_http.baixar(ficha.url_oficial).corpo
        )
        corpo = self._cliente_http.baixar(publicacao.url).corpo
        extraido = extrair_paragrafos_html(corpo, _SELETOR_TEXTO_SENADO)
        paragrafos = [
            paragrafo for paragrafo in extraido.paragrafos if paragrafo not in _MOLDURA_DO_SENADO
        ]
        limpo = TextoExtraido(paragrafos, extraido.trechos_riscados_omitidos)
        return TextoObtido(publicacao.url, limpo, publicacao.versao)

    def _obter_articulado(self, ficha: FichaNorma) -> TextoObtido:
        extraido = extrair_paragrafos_articulados(
            self._cliente_http.baixar(ficha.url_oficial).corpo
        )
        return TextoObtido(ficha.url_oficial, extraido, VersaoTexto.COMPILADA)

    def _obter_de_transcricao(self, ficha: FichaNorma) -> TextoObtido:
        extraido = ler_transcricao(self._pasta_transcricoes, ficha.id)
        return TextoObtido(ficha.url_oficial, extraido, VersaoTexto.PUBLICADA_PELO_ORGAO)

    def _obter_de_consolidacao(self, ficha: FichaNorma) -> TextoObtido:
        extraido = ler_consolidacao(self._pasta_transcricoes, ficha.id)
        return TextoObtido(ficha.url_oficial, extraido, VersaoTexto.COMPILADA)

    def _baixar_pdf(self, ficha: FichaNorma, url: str) -> TextoObtido:
        recorte = RecorteEdicao(ficha.paginas, ficha.recorte_inicio, ficha.recorte_fim)
        corpo = self._cliente_http.baixar(url).corpo
        extraido = extrair_paragrafos_pdf(corpo, recorte, ficha.paginas_com_tabelas)
        return TextoObtido(url, extraido, VersaoTexto.PUBLICADA_PELO_ORGAO)
