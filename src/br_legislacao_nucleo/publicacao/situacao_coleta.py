from enum import StrEnum


class SituacaoColeta(StrEnum):
    ATUALIZADA = "atualizada"
    SEM_MUDANCA = "sem_mudanca"
    FALHOU = "falhou"
