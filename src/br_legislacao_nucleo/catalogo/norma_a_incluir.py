from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NormaAIncluir:
    """Norma que o acervo deve ter e ainda não tem; conta como pendente na categoria dela."""

    norma: str
    ente: str | None
    tema: str
    motivo: str
