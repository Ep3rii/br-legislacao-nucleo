import json
from dataclasses import fields
from pathlib import Path

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.organizacao.trecho_publicado import TrechoPublicado
from br_legislacao_nucleo.publicacao.repositorio_textos import PASTA_JSONL

_CAMPOS = [campo.name for campo in fields(TrechoPublicado)]


def ler_trechos(raiz: Path, ficha: FichaNorma) -> list[TrechoPublicado]:
    """Devolve lista vazia quando a norma só tem link ou ainda não foi coletada."""
    arquivo = raiz / PASTA_JSONL / f"{ficha.caminho}.jsonl"
    if not arquivo.exists():
        return []
    linhas = arquivo.read_text(encoding="utf-8").split("\n")
    registros = [json.loads(linha) for linha in linhas if linha]
    return [TrechoPublicado(*(str(registro[campo]) for campo in _CAMPOS)) for registro in registros]
