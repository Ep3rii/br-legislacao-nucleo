from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ArtigoNorma:
    """Menor trecho citável da norma, com a hierarquia que lhe dá contexto fora do documento."""

    id: str
    rotulo: str
    hierarquia: tuple[str, ...]
    texto: str
