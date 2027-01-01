import argparse
import sys
from datetime import date
from pathlib import Path

from br_legislacao_nucleo.aplicacao.coletor_normas import ColetorNormas
from br_legislacao_nucleo.aplicacao.localizador_arquivos_entrada import (
    localizar_arquivos_entrada,
)
from br_legislacao_nucleo.aplicacao.montagem_cliente_http import montar_cliente_http
from br_legislacao_nucleo.catalogo.configuracao_repositorio import ConfiguracaoRepositorio
from br_legislacao_nucleo.catalogo.erro_catalogo import ErroCatalogo
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.catalogo.leitor_catalogo import ler_catalogo_normas
from br_legislacao_nucleo.coleta.cliente_http import ClienteHttp
from br_legislacao_nucleo.coleta.cliente_http_com_arquivos_locais import (
    ClienteHttpComArquivosLocais,
)
from br_legislacao_nucleo.organizacao.organizador_repositorio import organizar_repositorio
from br_legislacao_nucleo.publicacao.gerador_llms_txt import gerar_llms_txt
from br_legislacao_nucleo.publicacao.relatorio_coleta import montar_relatorio_coleta
from br_legislacao_nucleo.publicacao.repositorio_textos import RepositorioTextos
from br_legislacao_nucleo.publicacao.resultado_coleta import ResultadoColeta
from br_legislacao_nucleo.publicacao.situacao_coleta import SituacaoColeta
from br_legislacao_nucleo.registro.criador_registrador import criar_registrador_json


def executar_linha_comando(argumentos: list[str] | None = None) -> int:
    opcoes = _ler_argumentos(argumentos)
    raiz: Path = opcoes.raiz
    registrador = criar_registrador_json("br_legislacao")
    try:
        fichas = ler_catalogo_normas(raiz / "catalogo")
        configuracao = ConfiguracaoRepositorio.ler(raiz / "catalogo" / "repositorio.toml")
    except ErroCatalogo as erro:
        registrador.error("catalogo_invalido", extra={"campos": {"erro": str(erro)}})
        return 1
    registrador.info("catalogo_valido", extra={"campos": {"normas": len(fichas)}})
    if opcoes.comando == "validar":
        return 0
    if opcoes.comando == "coletar" and not _coletar(opcoes, fichas, configuracao):
        return 1
    if opcoes.comando == "organizar" or configuracao.organizar:
        organizar_repositorio(raiz, fichas, configuracao)
    return 0


def _coletar(
    opcoes: argparse.Namespace, fichas: list[FichaNorma], configuracao: ConfiguracaoRepositorio
) -> bool:
    raiz: Path = opcoes.raiz
    coletaveis = [ficha for ficha in fichas if ficha.formato is not FormatoFonte.SOMENTE_LINK]
    arquivos = localizar_arquivos_entrada(opcoes.entrada, coletaveis)
    cliente_http = ClienteHttpComArquivosLocais(montar_cliente_http(), arquivos)
    resultados = _coletar_normas(raiz, coletaveis, cliente_http)
    indice = gerar_llms_txt(raiz, configuracao.titulo, configuracao.resumo, fichas)
    (raiz / "llms.txt").write_text(indice, encoding="utf-8", newline="\n")
    return _coleta_aceita(resultados, exigir_todas=opcoes.exigir_todas)


def _ler_argumentos(argumentos: list[str] | None) -> argparse.Namespace:
    analisador = argparse.ArgumentParser(
        prog="br-legislacao", description="Valida o catálogo, coleta os textos ou os organiza."
    )
    analisador.add_argument("comando", choices=["validar", "coletar", "organizar"])
    analisador.add_argument("--raiz", type=Path, default=Path(), help="pasta do repositório")
    analisador.add_argument(
        "--entrada",
        type=Path,
        help="pasta com <id>.pdf ou <id>.html salvos pelo navegador",
    )
    analisador.add_argument(
        "--exigir-todas", action="store_true", help="devolve erro se qualquer norma falhar"
    )
    return analisador.parse_args(argumentos)


def _coletar_normas(
    raiz: Path, fichas: list[FichaNorma], cliente_http: ClienteHttp
) -> list[ResultadoColeta]:
    coletor = ColetorNormas(
        cliente_http=cliente_http,
        pasta_transcricoes=raiz / "transcricoes",
        repositorio_textos=RepositorioTextos(raiz),
        data_atual=date.today,
        registrador=criar_registrador_json("br_legislacao"),
    )
    resultados = [coletor.coletar(ficha) for ficha in fichas]
    relatorio = montar_relatorio_coleta(resultados, date.today())
    (raiz / "relatorio-coleta.json").write_text(relatorio, encoding="utf-8", newline="\n")
    return resultados


def _coleta_aceita(resultados: list[ResultadoColeta], *, exigir_todas: bool) -> bool:
    """Por padrão só é fracasso quando nenhuma norma foi lida: um órgão fora do ar é rotina."""
    falhas = sum(resultado.situacao is SituacaoColeta.FALHOU for resultado in resultados)
    return falhas == 0 if exigir_todas else not resultados or falhas < len(resultados)


if __name__ == "__main__":
    sys.exit(executar_linha_comando())
