from collections.abc import Callable

import pytest

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.organizacao.trecho_publicado import TrechoPublicado

CriarTrecho = Callable[..., TrechoPublicado]


@pytest.fixture
def ficha() -> FichaNorma:
    return FichaNorma(
        id="lei-nova",
        titulo="Lei Nova",
        especie="lei",
        identificador="Lei municipal nº 6.940/2021",
        tema="tributario",
        url_oficial="https://orgao.invalid/lei",
        trecho_identificador="6.940",
    )


@pytest.fixture
def criar_trecho() -> CriarTrecho:
    def criar(ancora: str, texto: str = "Texto.", tipo: str = "artigo") -> TrechoPublicado:
        identificador = f"lei-nova#{ancora}"
        return TrechoPublicado(identificador, identificador, tipo, ancora, texto)

    return criar
