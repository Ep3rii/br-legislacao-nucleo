from pathlib import Path

from br_legislacao_nucleo.aplicacao.linha_comando import executar_linha_comando

FICHA_SOMENTE_LINK = """
[[norma]]
id = "sumulas-stf"
titulo = "Súmulas do STF"
especie = "sumula"
identificador = "Súmulas do STF"
tema = "stf"
url_oficial = "https://portal.stf.jus.br/"
trecho_identificador = "Súmula"
formato = "somente_link"
"""


def montar_repositorio(raiz: Path) -> None:
    pasta = raiz / "catalogo"
    pasta.mkdir()
    (pasta / "normas.toml").write_text(FICHA_SOMENTE_LINK, encoding="utf-8")
    (pasta / "repositorio.toml").write_text('titulo = "T"\nresumo = "R"\n', encoding="utf-8")


def test_norma_somente_link_entra_no_indice_sem_ser_baixada(tmp_path: Path) -> None:
    montar_repositorio(tmp_path)

    assert executar_linha_comando(["coletar", "--raiz", str(tmp_path)]) == 0
    assert "(só na fonte oficial)" in (tmp_path / "llms.txt").read_text(encoding="utf-8")
    assert not (tmp_path / "textos").exists()


def test_catalogo_ausente_devolve_erro(tmp_path: Path) -> None:
    assert executar_linha_comando(["validar", "--raiz", str(tmp_path)]) == 1
