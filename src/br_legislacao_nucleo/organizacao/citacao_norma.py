from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CitacaoNorma:
    """Norma citada por espécie, número e ano, como ("lei", 6289, 2017)."""

    especie: str
    numero: int
    ano: int | None

    def __str__(self) -> str:
        numero = f"{self.numero:,}".replace(",", ".")
        especie = self.especie.capitalize() if " " not in self.especie else self.especie.title()
        return f"{especie} nº {numero}" + (f"/{self.ano}" if self.ano else "")
