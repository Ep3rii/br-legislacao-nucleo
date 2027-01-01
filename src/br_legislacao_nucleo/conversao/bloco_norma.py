from dataclasses import dataclass

from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco


@dataclass(frozen=True, slots=True)
class BlocoNorma:
    tipo: TipoBloco
    texto: str
