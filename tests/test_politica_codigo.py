"""Cobra as regras de CLEAN_CODE.md que o ruff não verifica."""

import ast
from pathlib import Path

import pytest

LIMITE_LINHAS_ARQUIVO = 300
LIMITE_LINHAS_FUNCAO = 30
ARQUIVOS_CODIGO = sorted((Path(__file__).parents[1] / "src").rglob("*.py"))


@pytest.mark.parametrize("arquivo", ARQUIVOS_CODIGO, ids=lambda arquivo: arquivo.name)
def test_arquivo_respeita_tamanho_e_uma_classe(arquivo: Path) -> None:
    codigo = arquivo.read_text(encoding="utf-8")
    nos = list(ast.walk(ast.parse(codigo)))
    classes = [no.name for no in nos if isinstance(no, ast.ClassDef)]
    longas = [
        no.name
        for no in nos
        if isinstance(no, ast.FunctionDef)
        and (no.end_lineno or no.lineno) - no.lineno >= LIMITE_LINHAS_FUNCAO
    ]

    assert len(codigo.splitlines()) <= LIMITE_LINHAS_ARQUIVO
    assert len(classes) <= 1, f"mais de uma classe em {arquivo}: {classes}"
    assert not longas, f"funções longas em {arquivo}: {longas}"
