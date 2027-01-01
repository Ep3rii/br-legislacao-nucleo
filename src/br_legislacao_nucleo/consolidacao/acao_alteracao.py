from enum import StrEnum


class AcaoAlteracao(StrEnum):
    """O que a lei alteradora faz com o dispositivo."""

    SUBSTITUIR = "substituir"
    # Troca também os incisos, alíneas e parágrafos que estão dentro do dispositivo.
    SUBSTITUIR_BLOCO = "substituir_bloco"
    ACRESCENTAR = "acrescentar"
    REVOGAR = "revogar"
    ANOTAR = "anotar"
