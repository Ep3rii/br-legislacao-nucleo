from pathlib import Path

import pytest

from br_legislacao_nucleo.catalogo.configuracao_repositorio import ConfiguracaoRepositorio
from br_legislacao_nucleo.catalogo.erro_catalogo import ErroCatalogo

BASE = 'titulo = "T"\nresumo = "R"\n'


def ler(pasta: Path, texto: str) -> ConfiguracaoRepositorio:
    arquivo = pasta / "repositorio.toml"
    arquivo.write_text(texto, encoding="utf-8")
    return ConfiguracaoRepositorio.ler(arquivo)


def test_le_nomes_e_normas_a_incluir(tmp_path: Path) -> None:
    configuracao = ler(
        tmp_path,
        BASE
        + '[nomes]\nsao-luis = "Município de São Luís"\n'
        + '[[a_incluir]]\nnorma = "Lei nº 1/2020"\nente = "sao-luis"\n'
        + 'tema = "servidores"\nmotivo = "Mudou a tabela."\n',
    )

    assert configuracao.nomes == {"sao-luis": "Município de São Luís"}
    assert configuracao.a_incluir[0].norma == "Lei nº 1/2020"


def test_norma_a_incluir_sem_motivo_interrompe(tmp_path: Path) -> None:
    with pytest.raises(ErroCatalogo, match="motivo"):
        ler(tmp_path, BASE + '[[a_incluir]]\nnorma = "L"\ntema = "t"\n')
