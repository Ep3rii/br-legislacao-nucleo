"""PDF guarda linhas impressas, não parágrafos; aqui as linhas são reunidas por dispositivo."""

import re
from collections import Counter
from collections.abc import Iterable

from br_legislacao_nucleo.conversao.classificador_blocos import identificar_tipo_bloco
from br_legislacao_nucleo.conversao.formatador_linhas_tabulares import (
    formatar_linhas_tabulares,
)
from br_legislacao_nucleo.conversao.marca_omissao import comeca_com_marca, resumir_omissoes
from br_legislacao_nucleo.conversao.normalizador_grafia import normalizar_grafia
from br_legislacao_nucleo.conversao.recorte_edicao import EDICAO_INTEIRA, RecorteEdicao
from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco

_NUMERO_DE_PAGINA = re.compile(r"(página\s+)?\d{1,4}(\s+de\s+\d{1,4})?", re.IGNORECASE)
_HIFEN_DE_QUEBRA = re.compile(r"[a-zà-ú]-$")
_MINIMO_PAGINAS_PARA_CABECALHO = 4
_LINHA_DE_SUMARIO = re.compile(r"\.{5,}\s*\d{1,4}\.?$")
_MAXIMO_PALAVRAS_DO_ROTULO = 2
_PONTUACAO_E_ESPACOS = re.compile(r"[\W_]+")
_NUMERO_NO_FIM = re.compile(r"\s+\d+$")
_ALGARISMOS = re.compile(r"\d+")
# "Capítulo III da Lei" cita; "Capítulo III Da Lei" ou "CAPÍTULO III DA LEI" é título.
_CITACAO_DE_DIVISAO = re.compile(
    r"(Livro|Título|Capítulo|Seção|Subseção|Anexo) [IVXLC]+,? (d[aeo]s?|dest[ae]|dess[ae]|e|ou) "
)
_TITULO_DA_NORMA = re.compile(r"(LEI|DECRETO|EMENDA|RESOLUÇÃO|PORTARIA)\b.*\bN[º°o]\s*\d")


def reconstruir_paragrafos_pdf(
    paginas: list[str], recorte: RecorteEdicao = EDICAO_INTEIRA
) -> list[str]:
    linhas_por_pagina = [_ler_linhas(pagina) for pagina in paginas]
    cabecalhos = _identificar_cabecalhos(linhas_por_pagina)
    linhas_de_texto = _descartar_cabecalhos(
        [linha for linhas in linhas_por_pagina for linha in linhas], cabecalhos
    )
    linhas_da_norma = recorte.recortar_linhas(linhas_de_texto)
    paragrafos = _reunir_linhas(formatar_linhas_tabulares(linhas_da_norma))
    return resumir_omissoes(_descartar_sumario(paragrafos))


def _descartar_cabecalhos(linhas: list[str], cabecalhos: set[str]) -> list[str]:
    """O título da norma pode ser o cabeçalho de toda página; a primeira vez é o próprio título."""
    titulo = next(
        (i for i, linha in enumerate(linhas) if _TITULO_DA_NORMA.match(linha)), len(linhas)
    )
    return [
        linha
        for indice, linha in enumerate(linhas)
        if indice == titulo
        or (_mascarar_numeros(linha) not in cabecalhos and not _NUMERO_DE_PAGINA.fullmatch(linha))
    ]


def _ler_linhas(pagina: str) -> list[str]:
    linhas = (normalizar_grafia(linha) for linha in pagina.splitlines())
    return [linha for linha in linhas if linha]


def _identificar_cabecalhos(linhas_por_pagina: list[list[str]]) -> set[str]:
    if len(linhas_por_pagina) < _MINIMO_PAGINAS_PARA_CABECALHO:
        return set()
    paginas_com_a_linha = Counter(
        linha
        for linhas in linhas_por_pagina
        # Só texto comum: "Súmula 1" e "Art. 1º" também se repetem quando os números são ocultos.
        for linha in {
            _mascarar_numeros(linha)
            for linha in linhas
            if identificar_tipo_bloco(linha) is TipoBloco.TEXTO and not comeca_com_marca(linha)
        }
    )
    metade = len(linhas_por_pagina) / 2
    return {linha for linha, paginas in paginas_com_a_linha.items() if paginas > metade}


def _mascarar_numeros(linha: str) -> str:
    """Iguala rodapés que só diferem no número da página, esteja ele na mesma linha ou na outra."""
    return _ALGARISMOS.sub("#", _NUMERO_NO_FIM.sub("", linha))


def _descartar_sumario(paragrafos: list[str]) -> list[str]:
    """Remove a lista inicial de itens, que se repete adiante como título de cada item."""
    chaves = [_simplificar(paragrafo) for paragrafo in paragrafos]
    itens = (
        indice
        for indice, paragrafo in enumerate(paragrafos)
        if identificar_tipo_bloco(paragrafo) is TipoBloco.ITEM
    )
    inicio = next(itens, None)
    if inicio is None or chaves[inicio] not in chaves[inicio + 1 :]:
        return paragrafos
    return paragrafos[:inicio] + paragrafos[chaves.index(chaves[inicio], inicio + 1) :]


def _simplificar(paragrafo: str) -> str:
    """O sumário e o texto divergem em maiúsculas e pontuação: "Princípios Gerais" e "gerais."."""
    return _PONTUACAO_E_ESPACOS.sub("", paragrafo).casefold()


def _reunir_linhas(linhas: Iterable[str]) -> list[str]:
    paragrafos: list[str] = []
    for linha in linhas:
        if not paragrafos or _inicia_paragrafo(linha, paragrafos[-1]):
            paragrafos.append(linha)
            continue
        paragrafos[-1] = _emendar(paragrafos[-1], linha)
    # Só depois de reunir: o título do sumário pode ocupar mais de uma linha até os pontos.
    return [
        normalizar_grafia(paragrafo)
        for paragrafo in paragrafos
        if not _LINHA_DE_SUMARIO.search(paragrafo)
    ]


def _inicia_paragrafo(linha: str, anterior: str) -> bool:
    if _CITACAO_DE_DIVISAO.match(linha) and not anterior.endswith((".", ":", ";")):
        return False
    if comeca_com_marca(linha) or identificar_tipo_bloco(linha) is not TipoBloco.TEXTO:
        return True
    if identificar_tipo_bloco(anterior).eh_divisao and _eh_so_rotulo(anterior):
        return True
    if identificar_tipo_bloco(anterior) is TipoBloco.LINHA_TABELA:
        return True
    return anterior.endswith((".", ":", ";")) and linha[0].isupper()


def _eh_so_rotulo(divisao: str) -> bool:
    """Distingue "TÍTULO I", cujo nome vem na linha seguinte, de "TÍTULO I - DOS FINS"."""
    if identificar_tipo_bloco(divisao) is TipoBloco.ANEXO:
        return True
    return len(divisao.split()) <= _MAXIMO_PALAVRAS_DO_ROTULO


def _emendar(inicio: str, continuacao: str) -> str:
    if _HIFEN_DE_QUEBRA.search(inicio) and continuacao[0].islower():
        return inicio[:-1] + continuacao
    return f"{inicio} {continuacao}"
