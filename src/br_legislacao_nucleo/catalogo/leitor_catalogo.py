import tomllib
from collections import Counter
from collections.abc import Mapping
from dataclasses import MISSING, fields
from pathlib import Path

from br_legislacao_nucleo.catalogo.erro_catalogo import ErroCatalogo
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte

_CAMPOS = {campo.name for campo in fields(FichaNorma)}
_OBRIGATORIOS = {campo.name for campo in fields(FichaNorma) if campo.default is MISSING}


def ler_catalogo_normas(pasta_catalogo: Path) -> list[FichaNorma]:
    """Lê todas as tabelas `[[norma]]` dos arquivos TOML da pasta."""
    fichas = [
        _criar_ficha(tabela, arquivo)
        for arquivo in sorted(pasta_catalogo.glob("*.toml"))
        for tabela in _ler_tabelas_norma(arquivo)
    ]
    _recusar_ids_repetidos(fichas, pasta_catalogo)
    return fichas


def _ler_tabelas_norma(arquivo: Path) -> list[Mapping[str, object]]:
    try:
        tabelas: object = tomllib.loads(arquivo.read_text(encoding="utf-8")).get("norma", [])
    except tomllib.TOMLDecodeError as erro:
        raise ErroCatalogo(f"{arquivo}: TOML inválido ({erro})") from erro
    if not isinstance(tabelas, list):
        raise ErroCatalogo(f"{arquivo}: 'norma' deve ser uma lista de tabelas [[norma]]")
    return tabelas


def _criar_ficha(tabela: Mapping[str, object], arquivo: Path) -> FichaNorma:
    contexto = f"{arquivo.name}, ficha {tabela.get('id', '(sem id)')}"
    if ausentes := sorted(_OBRIGATORIOS - tabela.keys()):
        raise ErroCatalogo(f"{contexto}: campos obrigatórios ausentes: {', '.join(ausentes)}")
    if desconhecidos := sorted(tabela.keys() - _CAMPOS):
        raise ErroCatalogo(f"{contexto}: campos desconhecidos: {', '.join(desconhecidos)}")
    textos = {nome: _exigir_texto(valor, nome, contexto) for nome, valor in tabela.items()}
    formato = _ler_formato(textos.pop("formato", FormatoFonte.HTML), contexto)
    return FichaNorma(**textos, formato=formato)


def _exigir_texto(valor: object, nome_campo: str, contexto: str) -> str:
    if isinstance(valor, str) and valor.strip():
        return valor
    raise ErroCatalogo(f"{contexto}: {nome_campo}={valor!r}; esperado texto não vazio")


def _ler_formato(valor: str, contexto: str) -> FormatoFonte:
    try:
        return FormatoFonte(valor)
    except ValueError as erro:
        aceitos = ", ".join(FormatoFonte)
        raise ErroCatalogo(f"{contexto}: formato {valor!r}; aceitos: {aceitos}") from erro


def _recusar_ids_repetidos(fichas: list[FichaNorma], pasta_catalogo: Path) -> None:
    contagem = Counter(ficha.id for ficha in fichas)
    repetidos = sorted(id_norma for id_norma, vezes in contagem.items() if vezes > 1)
    if repetidos:
        raise ErroCatalogo(f"{pasta_catalogo}: id repetido: {', '.join(repetidos)}")
