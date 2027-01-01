import re
from collections.abc import Sequence

from br_legislacao_nucleo.conversao.marca_omissao import comeca_com_marca, remover_marcas

_ROTULO_DE_DISPOSITIVO = (
    r"(?:Arts\.\s*\d[\d.º°,\-A-Z\sae]*"
    r"|(?:Art\.|Artigo)\s*[\d.]+[º°]?(?:-[A-Z]+)?|§\s*\d+[º°]?(?:-[A-Z]+)?|Parágrafo único"
    r"|[IVXLCDM]+(?:-[A-Z]+)?|[a-z]{1,2}\)|\d+(?:\.\d+)+)"
)
# Exige particípio: "Revogam-se as disposições em contrário" é comando vigente.
_DISPOSITIVO_REVOGADO = re.compile(
    rf"(?:{_ROTULO_DE_DISPOSITIVO})?[\s.\-–—]*\(?\s*revogad[oa]s?\b", re.IGNORECASE
)
_SO_ROTULO = re.compile(rf"(?:{_ROTULO_DE_DISPOSITIVO})?[\s.\-–—]*", re.IGNORECASE)
_SUMULA_CANCELADA = "SÚMULA CANCELADA"


def esta_revogado(linhas: Sequence[str]) -> bool:
    if any(_SUMULA_CANCELADA in linha for linha in linhas):
        return True
    # A marca no início da linha fala de outro dispositivo, que saiu do texto com o próprio rótulo.
    proprias = [linha for linha in linhas if not comeca_com_marca(linha)]
    return bool(proprias) and all(_linha_esta_revogada(linha) for linha in proprias)


def _linha_esta_revogada(linha: str) -> bool:
    restante = remover_marcas(linha)
    if restante != linha and _SO_ROTULO.fullmatch(restante):
        return True
    return _DISPOSITIVO_REVOGADO.match(restante) is not None
