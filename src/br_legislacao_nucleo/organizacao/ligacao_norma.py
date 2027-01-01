from dataclasses import dataclass

from br_legislacao_nucleo.organizacao.tipo_relacao import TipoRelacao


@dataclass(frozen=True, slots=True)
class LigacaoNorma:
    """Um artigo de uma norma que altera, revoga, regulamenta ou cita outra."""

    origem_id: str
    origem_trecho: str
    origem_rotulo: str
    relacao: TipoRelacao
    destino: str
    destino_id: str | None
    dispositivos: tuple[str, ...]
    frase: str
