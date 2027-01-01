import re

_ESPACOS = re.compile(r"\s+")
# As páginas oficiais escrevem o ordinal como letra "o" sobrescrita: "Art. 1o", "§ 2 o".
_ORDINAL = re.compile(r"(Art\.|§)\s*(\d+)\s?[o°](?=[\s.,;:\-–]|$)")
_LIGADURAS = str.maketrans({
    "ﬁ": "fi",
    "ﬂ": "fl",
    "ﬀ": "ff",
    "ﬃ": "ffi",
    "ﬄ": "ffl",
    "\u00ad": None,
})
# Erros de digitação da própria fonte: "Art. l97" com a letra L e "Art 1.636" sem o ponto.
_ROTULO_MAL_DIGITADO = re.compile(r"^Art(?:\.?\s*l(?=\d)|\s+(?=\d))")
_ROTULO_SEM_ESPACO = re.compile(r"^(Art\.|§)(?=\d)")


def normalizar_grafia(texto: str) -> str:
    compacto = _ESPACOS.sub(" ", texto.translate(_LIGADURAS)).strip()
    compacto = _ROTULO_MAL_DIGITADO.sub(_corrigir_rotulo, compacto)
    return _ROTULO_SEM_ESPACO.sub(r"\1 ", _ORDINAL.sub(r"\1 \2º", compacto))


def _corrigir_rotulo(rotulo: re.Match[str]) -> str:
    return "Art. 1" if rotulo[0].endswith("l") else "Art. "
