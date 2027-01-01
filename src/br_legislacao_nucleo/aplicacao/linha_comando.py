import argparse
import sys
import tomllib
from datetime import date
from pathlib import Path

from br_legislacao_nucleo.aplicacao.coletor_normas import ColetorNormas
from br_legislacao_nucleo.aplicacao.montagem_cliente_http import montar_cliente_http
from br_legislacao_nucleo.catalogo.erro_catalogo import ErroCatalogo
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.catalogo.leitor_catalogo import ler_catalogo_normas
from br_legislacao_nucleo.publicacao.gerador_llms_txt import gerar_llms_txt
from br_legislacao_nucleo.publicacao.relatorio_coleta import montar_relatorio_coleta
from br_legislacao_nucleo.publicacao.repositorio_textos import RepositorioTextos
from br_legislacao_nucleo.publicacao.situacao_coleta import SituacaoColeta
from br_legislacao_nucleo.registro.criador_registrador import criar_registrador_json


def executar_linha_comando(argumentos: list[str] | None = None) -> int:
    opcoes = _ler_argumentos(argumentos)
    raiz: Path = opcoes.raiz
    registrador = criar_registrador_json("br_legislacao")
    try:
        fichas = ler_catalogo_normas(raiz / "catalogo")
        titulo, resumo = _ler_apresentacao(raiz / "catalogo" / "repositorio.toml")
    except ErroCatalogo as erro:
        registrador.error("catalogo_invalido", extra={"campos": {"erro": str(erro)}})
        return 1
    registrador.info("catalogo_valido", extra={"campos": {"normas": len(fichas)}})
    if opcoes.comando == "validar":
        return 0
    coletaveis = [ficha for ficha in fichas if ficha.formato is not FormatoFonte.SOMENTE_LINK]
    houve_sucesso = _coletar_normas(raiz, coletaveis)
    indice = gerar_llms_txt(raiz, titulo, resumo, fichas)
    (raiz / "llms.txt").write_text(indice, encoding="utf-8", newline="\n")
    return 0 if houve_sucesso else 1


def _ler_argumentos(argumentos: list[str] | None) -> argparse.Namespace:
    analisador = argparse.ArgumentParser(
        prog="br-legislacao", description="Valida o catálogo ou coleta os textos das normas."
    )
    analisador.add_argument("comando", choices=["validar", "coletar"])
    analisador.add_argument("--raiz", type=Path, default=Path(), help="pasta do repositório")
    return analisador.parse_args(argumentos)


def _ler_apresentacao(arquivo: Path) -> tuple[str, str]:
    try:
        campos = tomllib.loads(arquivo.read_text(encoding="utf-8"))
        return str(campos["titulo"]), str(campos["resumo"])
    except (OSError, KeyError, tomllib.TOMLDecodeError) as erro:
        raise ErroCatalogo(f"{arquivo}: esperados os campos titulo e resumo ({erro!r})") from erro


def _coletar_normas(raiz: Path, fichas: list[FichaNorma]) -> bool:
    """Só considera fracasso quando nenhuma norma foi lida: um órgão fora do ar é rotina."""
    coletor = ColetorNormas(
        cliente_http=montar_cliente_http(),
        repositorio_textos=RepositorioTextos(raiz),
        data_atual=date.today,
        registrador=criar_registrador_json("br_legislacao"),
    )
    resultados = [coletor.coletar(ficha) for ficha in fichas]
    relatorio = montar_relatorio_coleta(resultados, date.today())
    (raiz / "relatorio-coleta.json").write_text(relatorio, encoding="utf-8", newline="\n")
    return not resultados or any(
        resultado.situacao is not SituacaoColeta.FALHOU for resultado in resultados
    )


if __name__ == "__main__":
    sys.exit(executar_linha_comando())
