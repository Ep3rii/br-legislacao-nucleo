from dataclasses import dataclass

from br_legislacao_nucleo.catalogo.norma_a_incluir import NormaAIncluir
from br_legislacao_nucleo.organizacao.qualidade_norma import QualidadeNorma


@dataclass(frozen=True, slots=True)
class SituacaoCategoria:
    tema: str
    feitas: tuple[QualidadeNorma, ...]
    pendentes: tuple[QualidadeNorma, ...]
    a_incluir: tuple[NormaAIncluir, ...]

    @property
    def total_pendentes(self) -> int:
        return len(self.pendentes) + len(self.a_incluir)

    @property
    def total(self) -> int:
        return len(self.feitas) + self.total_pendentes
