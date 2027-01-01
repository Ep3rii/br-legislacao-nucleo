from collections.abc import Iterable, Sequence


def formatar_tabela(colunas: Sequence[str], linhas: Iterable[Sequence[str]]) -> str:
    """Tabela Markdown; a barra vertical do conteúdo é escapada para não abrir coluna."""
    cabecalho = [_formatar_linha(colunas), _formatar_linha(["---"] * len(colunas))]
    return "\n".join([*cabecalho, *map(_formatar_linha, linhas)]) + "\n"


def _formatar_linha(celulas: Sequence[str]) -> str:
    return f"| {' | '.join(celula.replace('|', '\\|') for celula in celulas)} |"
