import json
import logging

from br_legislacao_nucleo.registro.formatador_log_json import FormatadorLogJson


def test_log_sai_em_json_com_campos_de_contexto() -> None:
    registro = logging.makeLogRecord({
        "msg": "norma_coletada",
        "levelname": "INFO",
        "campos": {"norma_id": "clt"},
    })

    linha = json.loads(FormatadorLogJson().format(registro))

    assert linha["evento"] == "norma_coletada"
    assert linha["nivel"] == "INFO"
    assert linha["norma_id"] == "clt"
