import re
from collections.abc import Sequence

from br_legislacao_nucleo.conversao.bloco_norma import BlocoNorma
from br_legislacao_nucleo.conversao.rotulo_artigo import separar_rotulo_artigo
from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco

_NIVEL_MAXIMO_TITULO = 6
_CARACTERES_DE_FORMATACAO = re.compile(r"([*_`<])")
# "5.1 Objetivo" intitula os itens seguintes; "5.1 A CIPA deve..." já é o próprio comando.
_TITULO_DE_ITEM = re.compile(r"\d+\.\d+\.? [^.;:]{1,100}")
_PREFIXOS = {TipoBloco.INCISO: "- ", TipoBloco.ALINEA: "  - "}


def renderizar_markdown(blocos: Sequence[BlocoNorma]) -> str:
    partes: list[str] = []
    tipo_anterior: TipoBloco | None = None
    for bloco in blocos:
        continua_tabela = bloco.tipo is TipoBloco.LINHA_TABELA is tipo_anterior
        if partes:
            partes.append("\n" if continua_tabela else "\n\n")
        partes.append(bloco.texto if continua_tabela else _renderizar_bloco(bloco))
        tipo_anterior = bloco.tipo
    return "".join(partes) + "\n"


def _renderizar_bloco(bloco: BlocoNorma) -> str:
    if bloco.tipo is TipoBloco.LINHA_TABELA:
        separador = "| --- " * (bloco.texto.count("|") - 1) + "|"
        return f"{bloco.texto}\n{separador}"
    texto = _CARACTERES_DE_FORMATACAO.sub(r"\\\1", bloco.texto)
    if bloco.tipo.nivel_divisao is not None:
        # O nível 1 é reservado ao título da norma.
        nivel = min(bloco.tipo.nivel_divisao + 1, _NIVEL_MAXIMO_TITULO)
        return f"{'#' * nivel} {texto}"
    if bloco.tipo is TipoBloco.ARTIGO:
        rotulo, conteudo = separar_rotulo_artigo(texto)
        titulo = f"{'#' * _NIVEL_MAXIMO_TITULO} {rotulo}"
        return f"{titulo}\n\n{conteudo}" if conteudo else titulo
    if bloco.tipo is TipoBloco.TITULO_TABELA:
        return f"### {texto}"
    if bloco.tipo is TipoBloco.ITEM and _TITULO_DE_ITEM.fullmatch(bloco.texto):
        return f"### {texto}"
    return _PREFIXOS.get(bloco.tipo, "") + texto
