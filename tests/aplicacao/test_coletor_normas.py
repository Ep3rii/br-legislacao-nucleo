import json
import logging
from dataclasses import replace
from datetime import date
from pathlib import Path

from br_legislacao_nucleo.aplicacao.coletor_normas import ColetorNormas
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.coleta.cliente_http import ClienteHttp
from br_legislacao_nucleo.coleta.erro_coleta import ErroColeta
from br_legislacao_nucleo.coleta.resposta_http import RespostaHttp
from br_legislacao_nucleo.publicacao.repositorio_textos import RepositorioTextos
from br_legislacao_nucleo.publicacao.situacao_coleta import SituacaoColeta

FICHA = FichaNorma(
    id="lei-teste",
    titulo="Lei de Teste",
    especie="lei",
    identificador="Lei nº 1.234/2020",
    tema="teste",
    url_oficial="https://orgao.gov.br/lei",
    trecho_identificador="1.234",
)
PAGINA = (
    "<p>LEI Nº 1.234, DE 2 DE MARÇO DE 2020</p><p>Art. 1o " + "Dispositivo de teste. " * 30 + "</p>"
).encode()


class ClienteHttpPorEndereco:
    def __init__(self, corpos: dict[str, bytes]) -> None:
        self.corpos = corpos

    def baixar(self, url: str) -> RespostaHttp:
        return RespostaHttp(url_final=url, corpo=self.corpos[url])


class ClienteHttpFixo:
    def __init__(self, corpo: bytes | ErroColeta) -> None:
        self.corpo = corpo

    def baixar(self, url: str) -> RespostaHttp:
        if isinstance(self.corpo, ErroColeta):
            raise self.corpo
        return RespostaHttp(url_final=url, corpo=self.corpo)


def montar_coletor(raiz: Path, corpo: bytes | ErroColeta, dia: int = 1) -> ColetorNormas:
    return montar_coletor_com_cliente(raiz, ClienteHttpFixo(corpo), dia)


def montar_coletor_com_cliente(raiz: Path, cliente_http: ClienteHttp, dia: int) -> ColetorNormas:
    return ColetorNormas(
        cliente_http=cliente_http,
        pasta_transcricoes=raiz / "transcricoes",
        repositorio_textos=RepositorioTextos(raiz),
        data_atual=lambda: date(2026, 1, dia),
        registrador=logging.getLogger("teste"),
    )


def test_grava_markdown_com_metadados_e_jsonl(tmp_path: Path) -> None:
    resultado = montar_coletor(tmp_path, PAGINA).coletar(FICHA)

    markdown = (tmp_path / "textos/markdown/lei-teste.md").read_text(encoding="utf-8")
    linhas = (tmp_path / "textos/jsonl/lei-teste.jsonl").read_text(encoding="utf-8").splitlines()
    artigo = json.loads(linhas[1])
    assert resultado.situacao is SituacaoColeta.ATUALIZADA
    assert markdown.startswith('---\nid: "lei-teste"\n')
    assert 'data_ato: "2020-03-02"' in markdown
    assert "###### Art. 1º" in markdown
    assert artigo["id"] == "lei-teste#art-1"
    assert artigo["fonte"] == FICHA.url_oficial


def test_conteudo_igual_nao_regrava_o_arquivo(tmp_path: Path) -> None:
    montar_coletor(tmp_path, PAGINA).coletar(FICHA)
    resultado = montar_coletor(tmp_path, PAGINA, dia=8).coletar(FICHA)

    markdown = (tmp_path / "textos/markdown/lei-teste.md").read_text(encoding="utf-8")
    assert resultado.situacao is SituacaoColeta.SEM_MUDANCA
    assert 'coletado_em: "2026-01-01"' in markdown


def test_pagina_de_outra_norma_e_recusada_sem_gravar(tmp_path: Path) -> None:
    ficha = replace(FICHA, trecho_identificador="9.999")
    resultado = montar_coletor(tmp_path, PAGINA).coletar(ficha)

    assert resultado.situacao is SituacaoColeta.FALHOU
    assert "9.999" in resultado.detalhe
    assert not (tmp_path / "textos").exists()


def test_falha_de_rede_preserva_o_texto_anterior(tmp_path: Path) -> None:
    montar_coletor(tmp_path, PAGINA).coletar(FICHA)
    erro = ErroColeta("site fora do ar", url=FICHA.url_oficial, temporaria=True)
    resultado = montar_coletor(tmp_path, erro).coletar(FICHA)

    assert resultado.situacao is SituacaoColeta.FALHOU
    assert (tmp_path / "textos/markdown/lei-teste.md").exists()


def test_remove_trecho_de_navegacao_indicado_na_ficha(tmp_path: Path) -> None:
    pagina = PAGINA.replace(b"Art. 1o ", b"Art. 1o VEJA MAIS ")
    montar_coletor(tmp_path, pagina).coletar(replace(FICHA, trecho_ignorado="VEJA MAIS"))

    markdown = (tmp_path / "textos/markdown/lei-teste.md").read_text(encoding="utf-8")
    assert "VEJA MAIS" not in markdown


def test_publicacao_original_do_senado_recebe_aviso(tmp_path: Path) -> None:
    ficha = replace(FICHA, formato=FormatoFonte.DADOS_ABERTOS_SENADO)
    publicacao = {"tipo": "PUB", "idBinario": "7", "temTexto": "S"}
    documento = {"id": "5", "publicacoes": {"publicacao": publicacao}}
    cliente_http = ClienteHttpPorEndereco({
        ficha.url_oficial: json.dumps({
            "DetalheDocumento": {"documentos": {"documento": documento}}
        }).encode(),
        "https://legis.senado.leg.br/norma/5/publicacao/7": b"<title>Resumo</title>"
        b"<div id='conteudoPrincipal'><a>[Detalhes da Norma]</a>" + PAGINA + b"</div>",
    })
    resultado = montar_coletor_com_cliente(tmp_path, cliente_http, 1).coletar(ficha)

    markdown = (tmp_path / "textos/markdown/lei-teste.md").read_text(encoding="utf-8")
    assert resultado.situacao is SituacaoColeta.ATUALIZADA
    assert 'versao_texto: "original"' in markdown
    assert "pode ter sido alterado" in markdown
    assert "Detalhes da Norma" not in markdown


def test_ficha_pode_declarar_que_o_arquivo_e_o_texto_original(tmp_path: Path) -> None:
    ficha = replace(FICHA, versao_texto="original")
    montar_coletor(tmp_path, PAGINA).coletar(ficha)

    markdown = (tmp_path / "textos/markdown/lei-teste.md").read_text(encoding="utf-8")
    assert "pode ter sido alterado" in markdown
