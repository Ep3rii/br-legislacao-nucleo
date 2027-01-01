from enum import StrEnum


class TipoRelacao(StrEnum):
    """Relação da norma de origem com a norma citada."""

    REVOGADA_POR = "revogada_por"
    ALTERADA_POR = "alterada_por"
    REVOGA = "revoga"
    ALTERA = "altera"
    REGULAMENTA = "regulamenta"
    CITA = "cita"
