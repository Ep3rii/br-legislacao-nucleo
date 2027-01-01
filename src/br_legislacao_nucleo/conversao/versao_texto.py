from enum import StrEnum


class VersaoTexto(StrEnum):
    """Diz se o texto já traz as alterações posteriores à publicação."""

    COMPILADA = "compilada"
    ORIGINAL = "original"
    PUBLICADA_PELO_ORGAO = "publicada_pelo_orgao"
