from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RespostaHttp:
    url_final: str
    corpo: bytes
