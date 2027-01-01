from enum import StrEnum


class Conferencia(StrEnum):
    """Quanto do texto uma pessoa ou IA comparou com a imagem do original."""

    AUTOMATICA = "automatica"
    AMOSTRA = "amostra"
    INTEGRAL = "integral"
