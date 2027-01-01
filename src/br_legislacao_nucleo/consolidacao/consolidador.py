import re
from collections.abc import Iterable, Sequence

from br_legislacao_nucleo.consolidacao.acao_alteracao import AcaoAlteracao
from br_legislacao_nucleo.consolidacao.alteracao_dispositivo import AlteracaoDispositivo
from br_legislacao_nucleo.consolidacao.localizador_dispositivo import (
    localizar_artigo,
    localizar_dispositivo,
    medir_nivel,
)
from br_legislacao_nucleo.conversao.classificador_blocos import identificar_tipo_bloco
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco

_ROTULO = re.compile(
    r"Art\. ?[\d.]+º?(?:-[A-Z])?\.?|§ ?\d+º?(?:-[A-Z])?|Parágrafo único\.?"
    r"|[IVXLCDM]+ ?-|[a-z]\)|\d+ -"
)
_NOTA_DA_TRANSCRICAO = "[nota da transcrição:"


def consolidar(linhas: Sequence[str], alteracoes: Iterable[AlteracaoDispositivo]) -> list[str]:
    """Aplica as alterações na ordem do roteiro, que deve ser a ordem das leis."""
    texto = list(linhas)
    for alteracao in alteracoes:
        bloco = _localizar(texto, alteracao)
        texto[bloco.start : bloco.stop] = _reescrever(texto[bloco.start : bloco.stop], alteracao)
    return texto


def _localizar(linhas: Sequence[str], alteracao: AlteracaoDispositivo) -> range:
    artigo = localizar_artigo(linhas, alteracao.artigo)
    bloco = artigo and localizar_dispositivo(linhas, artigo, alteracao.dispositivo)
    if not bloco:
        raise ErroConversao(f"dispositivo não encontrado no texto-base: {alteracao}")
    return bloco


def _reescrever(bloco: list[str], alteracao: AlteracaoDispositivo) -> list[str]:
    novas = alteracao.texto.strip().splitlines()
    match alteracao.acao:
        case AcaoAlteracao.SUBSTITUIR:
            return [
                *_assinar(novas, "Redação dada", alteracao.lei),
                *bloco[_contar_linhas_proprias(bloco) :],
            ]
        case AcaoAlteracao.SUBSTITUIR_BLOCO:
            return _assinar(novas, "Redação dada", alteracao.lei)
        case AcaoAlteracao.ACRESCENTAR:
            return [*bloco, *_assinar(novas, "Incluído", alteracao.lei)]
        case AcaoAlteracao.REVOGAR:
            nome = alteracao.texto.strip() or _ler_rotulo(bloco[0])
            return [f"{nome} (Revogado pela {alteracao.lei})"]
        case AcaoAlteracao.ANOTAR:
            nota = f"[nota da consolidação: {alteracao.texto.strip()} ({alteracao.lei})]"
            return [bloco[0], nota, *bloco[1:]]


def _assinar(linhas: Iterable[str], verbo: str, lei: str) -> list[str]:
    # Uma assinatura depois da última barra faria a linha deixar de ser da tabela.
    return [
        linha
        if identificar_tipo_bloco(linha) is TipoBloco.LINHA_TABELA
        else f"{linha} ({verbo} pela {lei})"
        for linha in linhas
    ]


def _contar_linhas_proprias(bloco: Sequence[str]) -> int:
    """O dispositivo e as notas da transcrição sobre ele, sem os incisos e alíneas de dentro."""
    proprias = 1
    while proprias < len(bloco) and _continua_o_dispositivo(bloco[proprias]):
        proprias += 1
    return proprias


def _continua_o_dispositivo(linha: str) -> bool:
    return linha.startswith(_NOTA_DA_TRANSCRICAO) or medir_nivel(linha) is None


def _ler_rotulo(linha: str) -> str:
    encontrado = _ROTULO.match(linha)
    if encontrado is None:
        raise ErroConversao(f"sem rótulo para marcar a revogação: {linha[:80]!r}")
    return encontrado.group()
