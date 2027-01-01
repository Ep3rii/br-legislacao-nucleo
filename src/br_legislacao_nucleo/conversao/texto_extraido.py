from dataclasses import dataclass

# Ocupa o lugar do trecho riscado, para que a nota "(Revogado...)" seguinte não pareça do anterior.
MARCA_DE_OMISSAO = "[redação revogada omitida]"


@dataclass(frozen=True, slots=True)
class TextoExtraido:
    paragrafos: list[str]
    trechos_riscados_omitidos: int = 0
