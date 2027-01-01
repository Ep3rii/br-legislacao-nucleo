from dataclasses import dataclass
from datetime import date

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.conversao.artigo_norma import ArtigoNorma


@dataclass(frozen=True, slots=True)
class TextoConvertido:
    ficha: FichaNorma
    url_texto: str
    markdown: str
    artigos: list[ArtigoNorma]
    data_ato: date | None
    coletado_em: date
    trechos_riscados_omitidos: int
