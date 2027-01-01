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
_ROTULO_SEM_ESPACO = re.compile(r"^(Art\.|§)(?=\d)")


def normalizar_grafia(texto: str) -> str:
    compacto = _ESPACOS.sub(" ", texto.translate(_LIGADURAS)).strip()
    return _ROTULO_SEM_ESPACO.sub(r"\1 ", _ORDINAL.sub(r"\1 \2º", compacto))
