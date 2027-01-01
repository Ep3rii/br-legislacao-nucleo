import json
from collections import Counter
from collections.abc import Sequence
from datetime import date

from br_legislacao_nucleo.publicacao.resultado_coleta import ResultadoColeta
from br_legislacao_nucleo.publicacao.situacao_coleta import SituacaoColeta


def montar_relatorio_coleta(resultados: Sequence[ResultadoColeta], verificado_em: date) -> str:
    contagem = Counter(resultado.situacao for resultado in resultados)
    relatorio = {
        "verificado_em": verificado_em.isoformat(),
        "totais": {situacao.value: contagem[situacao] for situacao in SituacaoColeta},
        "falhas": {
            resultado.norma_id: resultado.detalhe
            for resultado in resultados
            if resultado.situacao is SituacaoColeta.FALHOU
        },
    }
    return json.dumps(relatorio, ensure_ascii=False, indent=2) + "\n"
