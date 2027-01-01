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


FICHA_HTML = (
    FICHA_SOMENTE_LINK
    + """
[[norma]]
id = "lei-local"
titulo = "Lei Local"
especie = "lei"
identificador = "Lei nº 7/2020"
tema = "teste"
url_oficial = "https://orgao.invalid/lei"
trecho_identificador = "LEI Nº 7"
"""
)


def montar_lei_local(raiz: Path, conteudo: str) -> Path:
    montar_repositorio(raiz)
    (raiz / "catalogo" / "normas.toml").write_text(FICHA_HTML, encoding="utf-8")
    entrada = raiz / "entrada"
    entrada.mkdir()
    (entrada / "lei-local.html").write_text(conteudo, encoding="utf-8")
    return entrada


def test_coleta_arquivo_salvo_na_pasta_de_entrada(tmp_path: Path) -> None:
    artigo = "<p>LEI Nº 7, DE 2 DE MARÇO DE 2020</p><p>Art. 1º " + "Texto da lei. " * 40 + "</p>"
    entrada = montar_lei_local(tmp_path, artigo)

    codigo = executar_linha_comando([
        "coletar", "--raiz", str(tmp_path), "--entrada", str(entrada), "--exigir-todas",
    ])  # fmt: skip

    assert codigo == 0
    markdown = (tmp_path / "textos/markdown/lei-local.md").read_text(encoding="utf-8")
    assert "https://orgao.invalid/lei" in markdown


def test_exigir_todas_devolve_erro_quando_uma_norma_falha(tmp_path: Path) -> None:
    entrada = montar_lei_local(tmp_path, "<p>Página de outra norma</p>")

    codigo = executar_linha_comando([
        "coletar", "--raiz", str(tmp_path), "--entrada", str(entrada), "--exigir-todas",
    ])  # fmt: skip

    assert codigo == 1


def test_coleta_organiza_o_repositorio_que_pede(tmp_path: Path) -> None:
    montar_repositorio(tmp_path)
    with (tmp_path / "catalogo/repositorio.toml").open("a", encoding="utf-8") as arquivo:
        arquivo.write("organizar = true\n")

    assert executar_linha_comando(["coletar", "--raiz", str(tmp_path)]) == 0
    assert (tmp_path / "organizacao/PENDENCIAS.md").exists()


def test_coleta_nao_organiza_sem_pedido(tmp_path: Path) -> None:
    montar_repositorio(tmp_path)

    assert executar_linha_comando(["coletar", "--raiz", str(tmp_path)]) == 0
    assert not (tmp_path / "organizacao").exists()


def test_comando_organizar_dispensa_a_coleta(tmp_path: Path) -> None:
    montar_repositorio(tmp_path)

    assert executar_linha_comando(["organizar", "--raiz", str(tmp_path)]) == 0
    assert (tmp_path / "organizacao/qualidade.json").exists()
    assert not (tmp_path / "relatorio-coleta.json").exists()
