import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao

_SUFIXO_DE_VISUALIZACAO = re.compile(r"/(view|@@download/file)$")
_ANO = re.compile(r"20\d{2}")


def selecionar_link_pdf(corpo_pagina: bytes, url_pagina: str, padrao_arquivo: str) -> str:
    """Escolhe o PDF vigente: a página do órgão lista também versões antigas e portarias."""
    enderecos = (
        # O gov.br acrescenta "/view" ao endereço, que então abre uma página em vez do PDF.
        _SUFIXO_DE_VISUALIZACAO.sub("", urljoin(url_pagina, str(link["href"])))
        for link in BeautifulSoup(corpo_pagina, "html5lib").find_all("a", href=True)
    )
    candidatos = [
        endereco
        for endereco in enderecos
        if endereco.lower().endswith(".pdf") and re.search(padrao_arquivo, endereco)
    ]
    if not candidatos:
        raise ErroConversao(
            f"{url_pagina}: nenhum link de PDF corresponde ao padrão {padrao_arquivo!r}"
        )
    return max(candidatos, key=_ano_no_nome)


def _ano_no_nome(endereco: str) -> int:
    nome_arquivo = endereco.rsplit("/", 1)[-1]
    return max((int(ano) for ano in _ANO.findall(nome_arquivo)), default=0)
