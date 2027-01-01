from pathlib import Path

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.texto_extraido import TextoExtraido


def ler_transcricao(pasta: Path, id_norma: str) -> TextoExtraido:
    """Lê o texto de um documento digitalizado, com um parágrafo por linha."""
    arquivo = pasta / f"{id_norma}.txt"
    try:
        linhas = arquivo.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as erro:
        raise ErroConversao(f"{id_norma}: transcrição {arquivo} ilegível ({erro!r})") from erro
    return TextoExtraido([linha.strip() for linha in linhas if linha.strip()])
