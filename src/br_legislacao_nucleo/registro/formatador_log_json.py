import json
import logging
from datetime import UTC, datetime


class FormatadorLogJson(logging.Formatter):
    """Uma linha JSON por evento; o contexto chega por `extra={"campos": {...}}`."""

    def format(self, record: logging.LogRecord) -> str:
        linha: dict[str, object] = {
            "instante": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "nivel": record.levelname,
            "evento": record.getMessage(),
            **getattr(record, "campos", {}),
        }
        return json.dumps(linha, ensure_ascii=False, default=str)
