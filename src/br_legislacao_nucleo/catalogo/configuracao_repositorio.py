import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Self

from br_legislacao_nucleo.catalogo.erro_catalogo import ErroCatalogo


@dataclass(frozen=True, slots=True)
class ConfiguracaoRepositorio:
    """Conteúdo de catalogo/repositorio.toml."""

    titulo: str
    resumo: str
    organizar: bool

    @classmethod
    def ler(cls, arquivo: Path) -> Self:
        try:
            campos = tomllib.loads(arquivo.read_text(encoding="utf-8"))
            return cls(
                titulo=str(campos["titulo"]),
                resumo=str(campos["resumo"]),
                organizar=campos.get("organizar", False) is True,
            )
        except (OSError, KeyError, tomllib.TOMLDecodeError) as erro:
            raise ErroCatalogo(
                f"{arquivo}: esperados os campos titulo e resumo ({erro!r})"
            ) from erro
