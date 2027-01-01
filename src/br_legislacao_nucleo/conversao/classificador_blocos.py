import re
from collections.abc import Iterable, Sequence

from br_legislacao_nucleo.conversao.bloco_norma import BlocoNorma
from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco

# O número em maiúsculas distingue a divisão "Título I" da frase "Título de crédito é...".
_NUMERO = (
    r"(?:[IVXLCDM]+(?:-[A-Z]+)?|(?i:únic[oa]|primeir[oa]|segund[oa]|terceir[oa]|quart[oa]|quint[oa]))"
    r"(?![\wà-ú])"
)
_PADROES: tuple[tuple[TipoBloco, re.Pattern[str]], ...] = (
    (
        TipoBloco.PARTE,
        re.compile(rf"(?i:parte)\s+(?:(?:GERAL|ESPECIAL|Geral|Especial)$|{_NUMERO})"),
    ),
    (
        TipoBloco.PARTE,
        re.compile(r"ATO DAS DISPOSIÇÕES CONSTITUCIONAIS(?: E CONSTITUCIONAIS)? TRANSITÓRIAS$"),
    ),
    (TipoBloco.LIVRO, re.compile(rf"(?:LIVRO|Livro)\s+(?:COMPLEMENTAR|{_NUMERO})")),
    (TipoBloco.TITULO, re.compile(rf"(?:T[ÍI]TULO|Título)\s+{_NUMERO}")),
    (TipoBloco.CAPITULO, re.compile(rf"(?:CAP[ÍI]TULO|Capítulo)\s+{_NUMERO}")),
    (TipoBloco.SECAO, re.compile(rf"(?:SEÇÃO|Seção)\s+{_NUMERO}")),
    (TipoBloco.SUBSECAO, re.compile(rf"(?:SUBSEÇÃO|Subseção)\s+{_NUMERO}")),
    # Só em maiúsculas: "Anexo I" aparece em remissões e em sumários.
    (
        TipoBloco.ANEXO,
        re.compile(rf"ANEXO(?:$|\s+(?:N[º°]\s*)?[\"“]?(?:{_NUMERO}|\d+|[A-Z]{{1,3}}\b))"),
    ),
    (TipoBloco.ARTIGO, re.compile(r"(?:Art\.|ART\.|Artigo(?=\s+\d))\s*\d")),
    (
        TipoBloco.ARTIGO,
        re.compile(
            r"[●•]?\s*(?i:súmula)(?i:\s+vinculante)?\s*(?i:n[ºo.]*)?\s*\d+\b(?!,|\s+[a-zà-ú])"
        ),
    ),
    (TipoBloco.PARAGRAFO, re.compile(r"§|Parágrafo único", re.IGNORECASE)),
    (TipoBloco.INCISO, re.compile(r"[IVXLCDM]+(?:-[A-Z]+)?\s*[-–—]\s*")),
    (TipoBloco.ALINEA, re.compile(r"[a-z]{1,2}(?:-[A-Z])?\)")),
    # Minúscula depois do número indica remissão quebrada entre linhas: "no item / 10.10 desta NR".
    (TipoBloco.ITEM, re.compile(r"\d+(?:\.\d+)+\.?\s(?![a-zà-ú])")),
    (TipoBloco.TITULO_TABELA, re.compile(rf"TABELA\s+(?:{_NUMERO}|\d+)\s+[-–]\s")),
    (TipoBloco.LINHA_TABELA, re.compile(r"\|.*\|$")),
)
# Acima disso, o parágrafo é texto corrido que começa como uma divisão ou como o nome dela.
_MAXIMO_CARACTERES_DIVISAO = 250
_ABRE_ASPAS = ('"', "“")
_FECHA_ASPAS = re.compile(r"[\"”]\s*(?:\(NR\))?[.;]?$")
_MAXIMO_PARAGRAFOS_CITADOS = 200


def identificar_tipo_bloco(paragrafo: str) -> TipoBloco:
    tipo = next((tipo for tipo, padrao in _PADROES if padrao.match(paragrafo)), TipoBloco.TEXTO)
    if tipo.eh_divisao and len(paragrafo) > _MAXIMO_CARACTERES_DIVISAO:
        return TipoBloco.TEXTO
    return tipo


def classificar_paragrafos(paragrafos: Iterable[str]) -> list[BlocoNorma]:
    sequencia = list(paragrafos)
    citados = _localizar_citacoes(sequencia)
    blocos: list[BlocoNorma] = []
    aguarda_nome = False
    for indice, paragrafo in enumerate(sequencia):
        tipo = TipoBloco.TEXTO if indice in citados else identificar_tipo_bloco(paragrafo)
        if aguarda_nome and _eh_nome_de_divisao(tipo, paragrafo):
            divisao = blocos.pop()
            blocos.append(BlocoNorma(divisao.tipo, f"{divisao.texto} - {paragrafo}"))
            aguarda_nome = False
            continue
        blocos.append(BlocoNorma(tipo, paragrafo))
        aguarda_nome = tipo.eh_divisao
    return blocos


def _eh_nome_de_divisao(tipo: TipoBloco, paragrafo: str) -> bool:
    return (
        tipo is TipoBloco.TEXTO
        and len(paragrafo) <= _MAXIMO_CARACTERES_DIVISAO
        and not paragrafo.startswith("(")
        and not paragrafo.endswith((".", ":", ";"))
    )


def _localizar_citacoes(paragrafos: Sequence[str]) -> set[int]:
    """Acha os parágrafos entre aspas: redação dada a outra lei, não dispositivo desta."""
    citados: set[int] = set()
    for inicio, paragrafo in enumerate(paragrafos):
        if inicio not in citados and paragrafo.startswith(_ABRE_ASPAS):
            citados.update(range(inicio, _achar_fim_da_citacao(paragrafos, inicio) + 1))
    return citados


def _achar_fim_da_citacao(paragrafos: Sequence[str], inicio: int) -> int:
    """Devolve o próprio início quando as aspas não fecham, para não engolir o texto seguinte."""
    limite = min(len(paragrafos), inicio + _MAXIMO_PARAGRAFOS_CITADOS)
    for indice in range(inicio, limite):
        if indice > inicio and paragrafos[indice].startswith(_ABRE_ASPAS):
            return inicio
        if _FECHA_ASPAS.search(paragrafos[indice]):
            return indice
    return inicio
