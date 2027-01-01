from dataclasses import dataclass

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.organizacao.grau_confianca import GrauConfianca


@dataclass(frozen=True, slots=True)
class QualidadeNorma:
    """Ficha de qualidade: de onde veio o texto, como foi lido e o que foi conferido."""

    ficha: FichaNorma
    leitura: str
    conferencia: str
    artigos: int
    tabelas: int
    notas: int
    lacunas: tuple[str, ...]
    confianca: GrauConfianca | None
