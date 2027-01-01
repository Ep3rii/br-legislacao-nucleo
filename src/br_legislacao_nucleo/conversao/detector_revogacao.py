import re
from collections.abc import Sequence

_ROTULO_DE_DISPOSITIVO = (
    r"(?:Arts\.\s*\d[\d.º°,\-A-Z\sae]*"
    r"|(?:Art\.|Artigo)\s*[\d.]+[º°]?(?:-[A-Z]+)?|§\s*\d+[º°]?(?:-[A-Z]+)?|Parágrafo único"
    r"|[IVXLCDM]+(?:-[A-Z]+)?|[a-z]{1,2}\)|\d+(?:\.\d+)+)"
)
# Exige particípio: "Revogam-se as disposições em contrário" é comando vigente.
_DISPOSITIVO_REVOGADO = re.compile(
    rf"(?:{_ROTULO_DE_DISPOSITIVO})?[\s.\-–—]*\(?\s*revogad[oa]s?\b", re.IGNORECASE
)
_SUMULA_CANCELADA = "SÚMULA CANCELADA"


def esta_revogado(linhas: Sequence[str]) -> bool:
    if any(_SUMULA_CANCELADA in linha for linha in linhas):
        return True
    return bool(linhas) and all(_DISPOSITIVO_REVOGADO.match(linha) for linha in linhas)
