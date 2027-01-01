import logging
from collections.abc import Callable
from datetime import date
from pathlib import Path

from br_legislacao_nucleo.aplicacao.obtentor_texto_norma import ObtentorTextoNorma
from br_legislacao_nucleo.aplicacao.verificador_cobertura import verificar_cobertura
from br_legislacao_nucleo.aplicacao.verificador_texto import verificar_texto_da_norma
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.coleta.cliente_http import ClienteHttp
from br_legislacao_nucleo.coleta.erro_coleta import ErroColeta
from br_legislacao_nucleo.conversao.classificador_blocos import classificar_paragrafos
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.extrator_data_ato import extrair_data_ato
from br_legislacao_nucleo.conversao.normalizador_grafia import normalizar_grafia
from br_legislacao_nucleo.conversao.renderizador_markdown import renderizar_markdown
from br_legislacao_nucleo.conversao.segmentador_norma import SegmentadorNorma
from br_legislacao_nucleo.conversao.versao_texto import VersaoTexto
from br_legislacao_nucleo.publicacao.repositorio_textos import RepositorioTextos
from br_legislacao_nucleo.publicacao.resultado_coleta import ResultadoColeta
from br_legislacao_nucleo.publicacao.situacao_coleta import SituacaoColeta
from br_legislacao_nucleo.publicacao.texto_convertido import TextoConvertido

_PARAGRAFOS_COM_A_DATA = 40


class ColetorNormas:
    def __init__(
        self,
        cliente_http: ClienteHttp,
        pasta_transcricoes: Path,
        repositorio_textos: RepositorioTextos,
        data_atual: Callable[[], date],
        registrador: logging.Logger,
    ) -> None:
        self._obtentor_texto = ObtentorTextoNorma(cliente_http, pasta_transcricoes)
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
        obtido = self._obtentor_texto.obter(ficha)
        extraido = obtido.extraido
        verificar_texto_da_norma(ficha, extraido.paragrafos)
        blocos = classificar_paragrafos(_remover_trecho_ignorado(ficha, extraido.paragrafos))
        artigos = SegmentadorNorma(ficha.id, ficha.inicio_do_corpo).segmentar(blocos)
        verificar_cobertura(ficha.id, blocos, artigos)
        return TextoConvertido(
            ficha=ficha,
            url_texto=obtido.url,
            versao_texto=VersaoTexto(ficha.versao_texto or obtido.versao),
            markdown=renderizar_markdown(blocos),
            artigos=artigos,
            data_ato=extrair_data_ato(
                extraido.paragrafos[:_PARAGRAFOS_COM_A_DATA], ficha.trecho_identificador
            ),
            coletado_em=self._data_atual(),
            trechos_riscados_omitidos=extraido.trechos_riscados_omitidos,
        )


def _remover_trecho_ignorado(ficha: FichaNorma, paragrafos: list[str]) -> list[str]:
    if ficha.trecho_ignorado is None:
        return paragrafos
    limpos = (
        normalizar_grafia(paragrafo.replace(ficha.trecho_ignorado, "")) for paragrafo in paragrafos
    )
    return [paragrafo for paragrafo in limpos if paragrafo]
