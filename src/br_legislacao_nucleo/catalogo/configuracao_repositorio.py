import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Self

from br_legislacao_nucleo.catalogo.erro_catalogo import ErroCatalogo
from br_legislacao_nucleo.catalogo.norma_a_incluir import NormaAIncluir


@dataclass(frozen=True, slots=True)
class ConfiguracaoRepositorio:
    """Conteúdo de catalogo/repositorio.toml.

    `nomes` diz como escrever cada ente e tema, que no catálogo não têm acento nem espaço.
    """

    titulo: str
    resumo: str
    organizar: bool
    nomes: Mapping[str, str] = field(default_factory=dict)
    a_incluir: tuple[NormaAIncluir, ...] = ()

    @classmethod
    def ler(cls, arquivo: Path) -> Self:
        try:
            campos = tomllib.loads(arquivo.read_text(encoding="utf-8"))
            return cls(
                titulo=str(campos["titulo"]),
                resumo=str(campos["resumo"]),
                organizar=campos.get("organizar", False) is True,
                nomes={chave: str(nome) for chave, nome in campos.get("nomes", {}).items()},
                a_incluir=tuple(map(_criar_norma_a_incluir, campos.get("a_incluir", []))),
            )
        except (OSError, KeyError, tomllib.TOMLDecodeError) as erro:
            raise ErroCatalogo(
                f"{arquivo}: esperados titulo e resumo, e norma, tema e motivo em cada "
                f"[[a_incluir]] ({erro!r})"
            ) from erro


def _criar_norma_a_incluir(campos: Mapping[str, str]) -> NormaAIncluir:
    return NormaAIncluir(campos["norma"], campos.get("ente"), campos["tema"], campos["motivo"])
