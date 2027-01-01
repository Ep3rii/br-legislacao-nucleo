from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ArtigoNorma:
    """Trecho citável da norma, com o que é preciso para entendê-lo fora do documento.

    `unidade` é comum às partes de um artigo longo; `contexto` repete nelas o início do artigo.
    """

    id: str
    unidade: str
    tipo: str
    rotulo: str
    hierarquia: tuple[str, ...]
    texto: str
    parte: int = 1
    total_partes: int = 1
    contexto: str | None = None
    revogado: bool = False
