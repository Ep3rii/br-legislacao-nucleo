"""Lê o JSON-LD do normas.leg.br, em que cada dispositivo guarda todas as suas versões."""

from collections.abc import Iterator, Mapping

from bs4 import BeautifulSoup

from br_legislacao_nucleo.conversao.classificador_blocos import identificar_tipo_bloco
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.leitor_json_ld import (
    como_lista_de_objetos,
    como_objeto,
    ler_objeto_json,
)
from br_legislacao_nucleo.conversao.normalizador_grafia import normalizar_grafia
from br_legislacao_nucleo.conversao.texto_extraido import TextoExtraido

_VERSAO_SUPRIMIDA = "Suppression_Version"
# No identificador, "_alt" marca a redação que esta norma dá a dispositivos de outra.
_MARCA_DE_ALTERACAO = "_alt"


def extrair_paragrafos_articulados(corpo: bytes) -> TextoExtraido:
    norma = ler_objeto_json(corpo, "normas.leg.br")
    if "hasPart" not in norma:
        raise ErroConversao(f"normas.leg.br: {norma.get('headline')!r} sem texto articulado")
    paragrafos = [str(norma.get("headline", ""))]
    rotulo_pendente = ""
    for dispositivo in _percorrer_vigentes(como_objeto(norma["hasPart"])):
        rotulo, texto = _ler_rotulo_e_texto(dispositivo)
        # O rótulo "Art. 1º" vem em um nó sem texto; o texto está no nó seguinte, o caput.
        if rotulo and not texto:
            rotulo_pendente = rotulo
            continue
        paragrafos.extend(_montar_paragrafos(dispositivo, rotulo or rotulo_pendente, texto))
        rotulo_pendente = ""
    return TextoExtraido(paragrafos)


def _percorrer_vigentes(pai: Mapping[str, object]) -> Iterator[Mapping[str, object]]:
    for dispositivo in como_lista_de_objetos(pai.get("hasPart")):
        if _ultima_versao(dispositivo).get("legislationType") == _VERSAO_SUPRIMIDA:
            continue
        yield dispositivo
        yield from _percorrer_vigentes(dispositivo)


def _ultima_versao(dispositivo: Mapping[str, object]) -> Mapping[str, object]:
    versoes = como_lista_de_objetos(dispositivo.get("workExample"))
    return versoes[-1] if versoes else {}


def _ler_rotulo_e_texto(dispositivo: Mapping[str, object]) -> tuple[str, str]:
    versao = _ultima_versao(dispositivo)
    # O texto traz etiquetas XML de remissão a outras normas.
    texto = BeautifulSoup(str(versao.get("text") or ""), "html.parser").get_text()
    return normalizar_grafia(str(versao.get("name") or "")), normalizar_grafia(texto)


def _montar_paragrafos(dispositivo: Mapping[str, object], rotulo: str, texto: str) -> list[str]:
    completo = f"{rotulo} {texto}".strip()
    if not completo:
        return []
    ancora = str(dispositivo.get("legislationIdentifier", "")).partition("!")[2]
    if _MARCA_DE_ALTERACAO in ancora:
        # As aspas impedem que o artigo de outra lei seja lido como artigo desta.
        return [f"“{completo}”"]
    if identificar_tipo_bloco(rotulo).eh_divisao:
        return [rotulo, texto]
    return [completo]
