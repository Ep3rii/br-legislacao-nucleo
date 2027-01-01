from dataclasses import dataclass

from br_legislacao_nucleo.organizacao.situacao_categoria import SituacaoCategoria


@dataclass(frozen=True, slots=True)
class SituacaoEnte:
    """Estado, município ou, em repositório sem ente no catálogo, o acervo inteiro."""

    ente: str
    categorias: tuple[SituacaoCategoria, ...]

    @property
    def feitas(self) -> int:
        return sum(len(categoria.feitas) for categoria in self.categorias)

    @property
    def pendentes(self) -> int:
        return sum(categoria.total_pendentes for categoria in self.categorias)
