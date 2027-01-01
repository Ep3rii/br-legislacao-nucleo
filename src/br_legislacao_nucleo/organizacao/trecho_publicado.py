from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TrechoPublicado:
    """Linha do JSONL já publicado, com os campos que a organização usa."""

    id: str
    unidade: str
    tipo: str
    rotulo: str
    texto: str
