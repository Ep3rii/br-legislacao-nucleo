import re
from collections.abc import Iterable
from datetime import date

_MESES = (
    *("janeiro", "fevereiro", "março", "abril", "maio", "junho"),
    *("julho", "agosto", "setembro", "outubro", "novembro", "dezembro"),
)
_DATA_POR_EXTENSO = re.compile(
    rf"\bde\s+(\d{{1,2}})[ºo°]?\s+de\s+({'|'.join(_MESES)})\s+de\s+(\d{{4}})", re.IGNORECASE
)


def extrair_data_ato(paragrafos_iniciais: Iterable[str]) -> date | None:
    encontrada = _DATA_POR_EXTENSO.search("\n".join(paragrafos_iniciais))
    if encontrada is None:
        return None
    dia, mes, ano = encontrada.groups()
    try:
        return date(int(ano), _MESES.index(mes.lower()) + 1, int(dia))
    except ValueError:
        return None
