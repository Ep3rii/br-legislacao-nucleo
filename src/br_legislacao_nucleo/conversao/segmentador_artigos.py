import re
import unicodedata
from collections import Counter
from collections.abc import Sequence

from br_legislacao_nucleo.conversao.artigo_norma import ArtigoNorma
from br_legislacao_nucleo.conversao.bloco_norma import BlocoNorma
from br_legislacao_nucleo.conversao.rotulo_artigo import separar_rotulo_artigo
from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco

# Não alcança "5.1", que é o número de um item.
_PONTO_DE_MILHAR = re.compile(r"(?<=\d)\.(?=\d{3}\b)")
_ITEM_DE_PRIMEIRO_NIVEL = re.compile(r"(\d+\.\d+)\.?\s")


def segmentar_artigos(id_norma: str, blocos: Sequence[BlocoNorma]) -> list[ArtigoNorma]:
    usa_artigos = any(bloco.tipo is TipoBloco.ARTIGO for bloco in blocos)
    usos_por_ancora: Counter[str] = Counter()
    divisoes: dict[int, str] = {}
    artigos: list[ArtigoNorma] = []
    linhas: list[str] | None = None
    for bloco in [*blocos, None]:
        rotulo = _rotulo_de_inicio(bloco, usa_artigos=usa_artigos)
        encerra = bloco is None or bloco.tipo.eh_divisao or rotulo is not None
        if encerra and linhas:
            artigos.append(_criar_artigo(id_norma, linhas, divisoes, usos_por_ancora))
            linhas = None
        if bloco is None:
            break
        _atualizar_divisoes(divisoes, bloco)
        if rotulo is not None:
            linhas = [rotulo, bloco.texto]
        elif linhas is not None:
            linhas.append(bloco.texto)
    return artigos


def _rotulo_de_inicio(bloco: BlocoNorma | None, *, usa_artigos: bool) -> str | None:
    if bloco is None:
        return None
    if bloco.tipo is TipoBloco.ARTIGO:
        return separar_rotulo_artigo(bloco.texto)[0]
    # Normas Regulamentadoras não têm artigos: a unidade citável é o item "5.1".
    if usa_artigos or bloco.tipo is not TipoBloco.ITEM:
        return None
    encontrado = _ITEM_DE_PRIMEIRO_NIVEL.match(bloco.texto)
    return encontrado.group(1) if encontrado else None


def _atualizar_divisoes(divisoes: dict[int, str], bloco: BlocoNorma) -> None:
    nivel = bloco.tipo.nivel_divisao
    if nivel is None:
        return
    for inferior in [existente for existente in divisoes if existente >= nivel]:
        del divisoes[inferior]
    divisoes[nivel] = bloco.texto


def _criar_artigo(
    id_norma: str, linhas: list[str], divisoes: dict[int, str], usos_por_ancora: Counter[str]
) -> ArtigoNorma:
    rotulo, *paragrafos = linhas
    ancora = _gerar_ancora(rotulo)
    usos_por_ancora[ancora] += 1
    # Disposições transitórias recomeçam a numeração; sem sufixo haveria ids iguais.
    sufixo = f"-{usos_por_ancora[ancora]}" if usos_por_ancora[ancora] > 1 else ""
    return ArtigoNorma(
        id=f"{id_norma}#{ancora}{sufixo}",
        rotulo=rotulo,
        hierarquia=tuple(divisoes[nivel] for nivel in sorted(divisoes)),
        texto="\n".join(paragrafos),
    )


def _gerar_ancora(rotulo: str) -> str:
    sem_ordinal = _PONTO_DE_MILHAR.sub("", rotulo.replace("º", ""))
    ascii_puro = unicodedata.normalize("NFKD", sem_ordinal).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_puro.lower()).strip("-")
