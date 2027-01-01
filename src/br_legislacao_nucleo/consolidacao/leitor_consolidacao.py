import tomllib
from collections.abc import Mapping
from pathlib import Path

from br_legislacao_nucleo.consolidacao.acao_alteracao import AcaoAlteracao
from br_legislacao_nucleo.consolidacao.alteracao_dispositivo import AlteracaoDispositivo
from br_legislacao_nucleo.consolidacao.consolidador import consolidar
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.leitor_transcricao import ler_transcricao
from br_legislacao_nucleo.conversao.texto_extraido import TextoExtraido

_PASTA_ROTEIROS = "consolidacoes"


def ler_consolidacao(pasta_transcricoes: Path, id_norma: str) -> TextoExtraido:
    """Aplica o roteiro `consolidacoes/<id>.toml` sobre a transcrição que ele indica em `base`."""
    arquivo = pasta_transcricoes.parent / _PASTA_ROTEIROS / f"{id_norma}.toml"
    try:
        roteiro = tomllib.loads(arquivo.read_text(encoding="utf-8"))
        base = str(roteiro["base"])
        alteracoes = [_criar_alteracao(tabela) for tabela in roteiro["alteracao"]]
    except (OSError, KeyError, ValueError) as erro:
        raise ErroConversao(f"{id_norma}: roteiro {arquivo} inválido ({erro!r})") from erro
    return TextoExtraido(
        consolidar(ler_transcricao(pasta_transcricoes, base).paragrafos, alteracoes)
    )


def _criar_alteracao(tabela: Mapping[str, object]) -> AlteracaoDispositivo:
    caminho = tabela.get("dispositivo", [])
    if not isinstance(caminho, list):
        raise ValueError(f"dispositivo={caminho!r}; esperada uma lista")
    return AlteracaoDispositivo(
        lei=str(tabela["lei"]),
        artigo=str(tabela["artigo"]),
        acao=AcaoAlteracao(str(tabela["acao"])),
        dispositivo=tuple(str(rotulo) for rotulo in caminho),
        texto=str(tabela.get("texto", "")),
    )
