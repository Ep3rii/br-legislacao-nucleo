import re

from bs4 import BeautifulSoup, Tag

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.normalizador_grafia import normalizar_grafia
from br_legislacao_nucleo.conversao.texto_extraido import TextoExtraido

_SEPARADOR = "\x1e"
_ETIQUETAS_SEM_TEXTO_LEGAL = ["script", "style", "head", "title", "noscript", "nav", "button"]
_ETIQUETAS_DE_BLOCO = [
    *("p", "div", "li", "tr", "td", "th", "table", "blockquote", "center", "pre", "dd", "dt"),
    *("h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "main"),
]
_ETIQUETAS_RISCADAS = ["strike", "s", "del"]
_ESTILO_RISCADO = re.compile(r"line-through")
_MINIMO_CELULAS_TABELA = 2
# Páginas antigas diagramam o texto inteiro dentro de células; essas não são tabelas de dados.
_MAXIMO_CARACTERES_CELULA = 800


def extrair_paragrafos_html(corpo: bytes, seletor_css: str | None = None) -> TextoExtraido:
    # html5lib reproduz a correção de etiquetas mal fechadas dos navegadores. Sem isso, um
    # <strike> que atravessa parágrafos deixaria passar redação revogada como se fosse vigente.
    pagina = BeautifulSoup(_decodificar(corpo), "html5lib")
    conteudo = _selecionar_conteudo(pagina, seletor_css)
    for etiqueta in conteudo.find_all(_ETIQUETAS_SEM_TEXTO_LEGAL):
        etiqueta.decompose()
    omitidos = _remover_texto_riscado(conteudo)
    _achatar_linhas_de_tabela(conteudo)
    _marcar_limites_de_paragrafo(conteudo)
    trechos = (normalizar_grafia(trecho) for trecho in conteudo.get_text().split(_SEPARADOR))
    return TextoExtraido([trecho for trecho in trechos if trecho], omitidos)


def _decodificar(corpo: bytes) -> str:
    # O Planalto mistura UTF-8 e Windows-1252 sem declarar. UTF-8 estrito quase nunca aceita
    # texto acentuado de outra codificação, então serve de teste.
    try:
        return corpo.decode("utf-8")
    except UnicodeDecodeError:
        return corpo.decode("cp1252", errors="replace")


def _selecionar_conteudo(pagina: BeautifulSoup, seletor_css: str | None) -> Tag:
    if seletor_css is None:
        return pagina
    selecionado = pagina.select_one(seletor_css)
    if selecionado is None:
        raise ErroConversao(f"seletor_css {seletor_css!r} não encontrado na página")
    return selecionado


def _remover_texto_riscado(conteudo: Tag) -> int:
    riscados = [
        *conteudo.find_all(_ETIQUETAS_RISCADAS),
        *conteudo.find_all(style=_ESTILO_RISCADO),
    ]
    omitidos = 0
    for riscado in riscados:
        if riscado.decomposed:
            continue
        omitidos += bool(riscado.get_text(strip=True))
        riscado.decompose()
    return omitidos


def _achatar_linhas_de_tabela(conteudo: Tag) -> None:
    for linha in conteudo.find_all("tr"):
        celulas = [
            normalizar_grafia(celula.get_text(" ")).replace("|", "/")
            for celula in linha.find_all(["td", "th"])
        ]
        if _eh_linha_de_dados(linha, celulas):
            linha.string = f"{_SEPARADOR}| {' | '.join(celulas)} |{_SEPARADOR}"


def _eh_linha_de_dados(linha: Tag, celulas: list[str]) -> bool:
    return (
        len(celulas) >= _MINIMO_CELULAS_TABELA
        and any(celulas)
        and linha.find("table") is None
        and all(len(celula) <= _MAXIMO_CARACTERES_CELULA for celula in celulas)
    )


def _marcar_limites_de_paragrafo(conteudo: Tag) -> None:
    for quebra in conteudo.find_all("br"):
        quebra.replace_with(_SEPARADOR)
    for bloco in conteudo.find_all(_ETIQUETAS_DE_BLOCO):
        bloco.insert(0, _SEPARADOR)
        bloco.append(_SEPARADOR)
