from dataclasses import dataclass

from br_legislacao_nucleo.publicacao.situacao_coleta import SituacaoColeta


@dataclass(frozen=True, slots=True)
class ResultadoColeta:
    norma_id: str
    situacao: SituacaoColeta
    detalhe: str = ""
