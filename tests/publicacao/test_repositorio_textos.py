from dataclasses import replace
from datetime import date
from pathlib import Path

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.conversao.versao_texto import VersaoTexto
from br_legislacao_nucleo.publicacao.repositorio_textos import RepositorioTextos
from br_legislacao_nucleo.publicacao.texto_convertido import TextoConvertido


def criar_texto(ente: str | None) -> TextoConvertido:
    ficha = FichaNorma(
        id="lei-7",
        titulo="Lei 7",
        especie="lei",
        identificador="Lei nº 7/2020",
        tema="tributario",
        url_oficial="https://orgao.invalid/7",
        trecho_identificador="7",
        ente=ente,
    )
    return TextoConvertido(
        ficha=ficha,
        url_texto=ficha.url_oficial,
        versao_texto=VersaoTexto.ORIGINAL,
        markdown="Texto.\n",
        artigos=[],
        data_ato=None,
        coletado_em=date(2026, 1, 1),
        trechos_riscados_omitidos=0,
    )


def test_ente_define_a_pasta_e_o_arquivo_antigo_sai(tmp_path: Path) -> None:
    repositorio = RepositorioTextos(tmp_path)
    repositorio.gravar(criar_texto(None))

    gravou = repositorio.gravar(criar_texto("sao-luis"))

    assert gravou
    assert [
        arquivo.relative_to(tmp_path).as_posix() for arquivo in sorted(tmp_path.rglob("lei-7.*"))
    ] == [
        "textos/jsonl/sao-luis/tributario/lei-7.jsonl",
        "textos/markdown/sao-luis/tributario/lei-7.md",
    ]
    assert 'ente: "sao-luis"' in next(tmp_path.rglob("lei-7.md")).read_text(encoding="utf-8")


def test_mesmo_conteudo_nao_e_regravado(tmp_path: Path) -> None:
    repositorio = RepositorioTextos(tmp_path)
    repositorio.gravar(criar_texto("sao-luis"))
    outro_dia = replace(criar_texto("sao-luis"), coletado_em=date(2026, 2, 2))

    assert not repositorio.gravar(outro_dia)


def test_aviso_de_vigencia_aparece_no_texto_e_no_cabecalho(tmp_path: Path) -> None:
    texto = criar_texto("sao-luis")
    ficha = replace(texto.ficha, aviso_vigencia="Eficácia suspensa pela Justiça.")

    RepositorioTextos(tmp_path).gravar(replace(texto, ficha=ficha))

    gravado = next(tmp_path.rglob("lei-7.md")).read_text(encoding="utf-8")
    assert 'aviso_vigencia: "Eficácia suspensa pela Justiça."' in gravado
    assert "# Lei 7\n\n> **Atenção:** Eficácia suspensa pela Justiça.\n>\n> Cópia" in gravado


def test_sem_aviso_de_vigencia_o_cabecalho_nao_muda(tmp_path: Path) -> None:
    RepositorioTextos(tmp_path).gravar(criar_texto("sao-luis"))

    assert "aviso_vigencia" not in next(tmp_path.rglob("lei-7.md")).read_text(encoding="utf-8")
