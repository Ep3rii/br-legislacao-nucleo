from dataclasses import dataclass

from br_legislacao_nucleo.organizacao.citacao_norma import CitacaoNorma


@dataclass(frozen=True, slots=True)
class CitacaoEmContexto:
    """Citação com o texto que a separa da citação anterior e da seguinte."""

    citacao: CitacaoNorma
    antes: str
    depois: str
