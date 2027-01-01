from enum import StrEnum


class GrauConfianca(StrEnum):
    """Fidelidade do texto à fonte oficial; não diz se a norma está em vigor."""

    ALTA = "alta"
    MEDIA = "media"
    BAIXA = "baixa"
