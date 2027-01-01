from enum import Enum


class TipoBloco(Enum):
    """Papel de um parágrafo no texto legal; o nível ordena as divisões, da maior à menor."""

    ANEXO = ("anexo", 1)
    PARTE = ("parte", 1)
    LIVRO = ("livro", 2)
    TITULO = ("titulo", 3)
    CAPITULO = ("capitulo", 4)
    SECAO = ("secao", 5)
    SUBSECAO = ("subsecao", 6)
    ARTIGO = ("artigo", None)
    PARAGRAFO = ("paragrafo", None)
    INCISO = ("inciso", None)
    ALINEA = ("alinea", None)
    ITEM = ("item", None)
    TITULO_TABELA = ("titulo_tabela", None)
    LINHA_TABELA = ("linha_tabela", None)
    TEXTO = ("texto", None)

    @property
    def nivel_divisao(self) -> int | None:
        nivel: int | None = self.value[1]
        return nivel

    @property
    def eh_divisao(self) -> bool:
        return self.nivel_divisao is not None
