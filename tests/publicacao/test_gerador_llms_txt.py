from dataclasses import replace
from pathlib import Path

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.publicacao.gerador_llms_txt import gerar_llms_txt


def criar_ficha(id_norma: str, tema: str) -> FichaNorma:
    return FichaNorma(
        id=id_norma,
        titulo=id_norma.upper(),
        especie="lei",
        identificador="Lei nº 1",
        tema=tema,
        url_oficial="https://orgao.gov.br",
        trecho_identificador="1",
    )


def test_agrupa_por_tema_e_distingue_texto_ausente(tmp_path: Path) -> None:
    (tmp_path / "textos/markdown").mkdir(parents=True)
    (tmp_path / "textos/markdown/a.md").touch()

    indice = gerar_llms_txt(
        tmp_path, "Leis", "Resumo.", [criar_ficha("a", "civil"), criar_ficha("b", "penal")]
    )

    assert indice.startswith("# Leis\n\n> Resumo.\n")
    assert "## civil\n\n- [A](textos/markdown/a.md): Lei nº 1" in indice
    assert "- [B](https://orgao.gov.br): Lei nº 1 (só na fonte oficial)" in indice


def test_separa_as_secoes_por_ente(tmp_path: Path) -> None:
    ficha = replace(criar_ficha("a", "tributario"), ente="sao-luis")

    assert "## sao-luis / tributario" in gerar_llms_txt(tmp_path, "Leis", "Resumo.", [ficha])


def test_indice_mostra_o_aviso_de_vigencia(tmp_path: Path) -> None:
    ficha = replace(criar_ficha("a", "civil"), aviso_vigencia="Eficácia suspensa.")

    indice = gerar_llms_txt(tmp_path, "Leis", "Resumo.", [ficha])

    assert "Lei nº 1 (só na fonte oficial). Atenção: Eficácia suspensa." in indice
