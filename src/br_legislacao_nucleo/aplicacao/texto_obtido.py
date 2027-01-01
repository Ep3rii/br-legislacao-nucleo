from dataclasses import dataclass

from br_legislacao_nucleo.conversao.texto_extraido import TextoExtraido
from br_legislacao_nucleo.conversao.versao_texto import VersaoTexto


@dataclass(frozen=True, slots=True)
class TextoObtido:
    url: str
    extraido: TextoExtraido
    versao: VersaoTexto
