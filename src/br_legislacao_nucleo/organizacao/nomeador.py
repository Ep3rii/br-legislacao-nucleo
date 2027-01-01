from collections.abc import Mapping


def nomear(chave: str, nomes: Mapping[str, str]) -> str:
    """Nome declarado em repositorio.toml ou, na falta dele, a própria chave legível."""
    return nomes.get(chave) or chave.replace("-", " ").capitalize()


def contar(quantidade: int, singular: str) -> str:
    return f"{quantidade} {singular}{'' if quantidade == 1 else 's'}"
