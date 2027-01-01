import re
from collections.abc import Iterable
from datetime import date

_MESES = (
    *("janeiro", "fevereiro", "março", "abril", "maio", "junho"),
    *("julho", "agosto", "setembro", "outubro", "novembro", "dezembro"),
)
_DATA_POR_EXTENSO = rf"\bde\s+(\d{{1,2}})[ºo°]?\s+de\s+({'|'.join(_MESES)})\s+de\s+(\d{{4}})"
# A data do ato vem logo após o seu número; mais longe, costuma ser a de outro ato citado.
_MAXIMO_CARACTERES_ATE_A_DATA = 15


def extrair_data_ato(paragrafos_iniciais: Iterable[str], numero_do_ato: str) -> date | None:
    padrao = re.compile(
        rf"{re.escape(numero_do_ato)}.{{0,{_MAXIMO_CARACTERES_ATE_A_DATA}}}?{_DATA_POR_EXTENSO}",
        re.IGNORECASE,
    )
    encontrada = padrao.search("\n".join(paragrafos_iniciais))
    if encontrada is None:
        return None
    dia, mes, ano = encontrada.groups()
    try:
        return date(int(ano), _MESES.index(mes.lower()) + 1, int(dia))
    except ValueError:
        return None
