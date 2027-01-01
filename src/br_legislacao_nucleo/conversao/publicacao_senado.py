from dataclasses import dataclass

from br_legislacao_nucleo.conversao.versao_texto import VersaoTexto


@dataclass(frozen=True, slots=True)
class PublicacaoSenado:
    url: str
    versao: VersaoTexto
