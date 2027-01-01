import re

_ROTULO = re.compile(
    r"(?:(?:Art\.|ART\.|Artigo)\s*\d[\d.]*\d?|[●•]?\s*(?i:súmula)(?i:\s+vinculante)?\s*(?i:n[ºo.]*)?\s*\d+)"
    r"(?:º)?(?:-[A-Z]+\b)?"
)
_SEPARADOR_DO_TEXTO = " .-–—"


def separar_rotulo_artigo(texto: str) -> tuple[str, str]:
    """Divide "Art. 5º Todos são iguais" em ("Art. 5º", "Todos são iguais")."""
    encontrado = _ROTULO.match(texto)
    if encontrado is None:
        return texto, ""
    rotulo = encontrado.group().strip("●•. ")
    return rotulo, texto[encontrado.end() :].lstrip(_SEPARADOR_DO_TEXTO)
