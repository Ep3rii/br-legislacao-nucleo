from pdfplumber.page import Page
from pdfplumber.table import Table

from br_legislacao_nucleo.conversao.normalizador_grafia import normalizar_grafia


def montar_pagina_com_tabelas(pagina: Page) -> str:
    """Relê a página com cada quadro de bordas desenhadas em linhas `| a | b |`, na posição dele."""
    partes: list[str] = []
    topo = 0.0
    for tabela in sorted(pagina.find_tables(), key=lambda tabela: tabela.bbox[1]):
        inicio, fim = tabela.bbox[1], tabela.bbox[3]
        partes.append(_ler_faixa(pagina, topo, inicio))
        partes.extend(_formatar_tabela(tabela))
        topo = max(topo, fim)
    partes.append(_ler_faixa(pagina, topo, pagina.height))
    return "\n".join(parte for parte in partes if parte)


def _ler_faixa(pagina: Page, topo: float, base: float) -> str:
    if base <= topo:
        return ""
    return pagina.crop((0, topo, pagina.width, base), strict=False).extract_text()


def _formatar_tabela(tabela: Table) -> list[str]:
    linhas: list[str] = []
    grupo = ""
    for celulas in tabela.extract():
        # None é a continuação de uma célula mesclada; sem repetir o valor, a linha perde o sentido.
        grupo = grupo if celulas[0] is None else normalizar_grafia(celulas[0])
        demais = [normalizar_grafia(celula or "") for celula in celulas[1:]]
        linhas.append(f"| {' | '.join([grupo, *demais])} |")
    return linhas
