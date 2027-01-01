from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TextoExtraido:
    paragrafos: list[str]
    trechos_riscados_omitidos: int = 0
