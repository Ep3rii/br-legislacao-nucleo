from dataclasses import dataclass
from datetime import date

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.conversao.artigo_norma import ArtigoNorma
from br_legislacao_nucleo.conversao.versao_texto import VersaoTexto


@dataclass(frozen=True, slots=True)
class TextoConvertido:
    ficha: FichaNorma
    url_texto: str
    versao_texto: VersaoTexto
    markdown: str
    artigos: list[ArtigoNorma]
    data_ato: date | None
    coletado_em: date
    trechos_riscados_omitidos: int

    @property
    def lido_por_ocr(self) -> bool:
        return self.ficha.formato is FormatoFonte.TRANSCRICAO
