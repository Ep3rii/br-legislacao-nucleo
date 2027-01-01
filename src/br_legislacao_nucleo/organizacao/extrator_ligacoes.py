import re
from collections.abc import Iterable, Iterator, Sequence

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.organizacao.citacao_em_contexto import CitacaoEmContexto
from br_legislacao_nucleo.organizacao.citacao_norma import CitacaoNorma
from br_legislacao_nucleo.organizacao.classificador_relacao import classificar_relacoes
from br_legislacao_nucleo.organizacao.indice_normas import IndiceNormas
from br_legislacao_nucleo.organizacao.ligacao_norma import LigacaoNorma
from br_legislacao_nucleo.organizacao.localizador_citacoes import (
    localizar_citacoes,
    localizar_citacoes_em_contexto,
)
from br_legislacao_nucleo.organizacao.tipo_relacao import TipoRelacao
from br_legislacao_nucleo.organizacao.trecho_publicado import TrechoPublicado

_LIMITE_DA_FRASE = 300
_FIM_DE_FRASE = re.compile(
    r"(?<!\bart\.)(?<!\binc\.)(?<!\barts\.)(?<=[a-zà-ú\"”)]\.)\s+(?=[A-ZÀ-Ú(])|(?<=\))\s+(?=\()|(?<=;)\s+"
)
_MENCAO_A_ARTIGO = re.compile(r"\b(?:art(?:igo)?s?\.?)\s*(\d+(?:\.\d+)*(?:º)?(?:-[A-Z])?)", re.I)
_RELACOES_COM_ALVO = {TipoRelacao.ALTERA, TipoRelacao.REVOGA}


def extrair_ligacoes(
    ficha: FichaNorma, trechos: Iterable[TrechoPublicado], indice: IndiceNormas
) -> list[LigacaoNorma]:
    """Uma ligação por artigo de origem, relação e norma de destino.

    A leitura é automática, frase a frase; `frase` permite conferir cada ligação.
    """
    ligacoes: dict[tuple[str, TipoRelacao, str], LigacaoNorma] = {}
    for trecho in trechos:
        for ligacao in _ler_trecho(ficha, trecho, indice):
            chave = (trecho.unidade, ligacao.relacao, ligacao.destino)
            ligacoes.setdefault(chave, ligacao)
    return list(ligacoes.values())


def _ler_trecho(
    ficha: FichaNorma, trecho: TrechoPublicado, indice: IndiceNormas
) -> Iterator[LigacaoNorma]:
    propria = next(iter(localizar_citacoes(ficha.identificador)), None)
    for frase, linhas_seguintes in _separar_frases(trecho.texto):
        for encontrada, relacao in _listar_outras_normas(frase, propria):
            yield LigacaoNorma(
                origem_id=ficha.id,
                origem_trecho=trecho.id,
                origem_rotulo=trecho.rotulo,
                relacao=relacao,
                destino=str(encontrada.citacao),
                destino_id=indice.localizar(encontrada.citacao),
                dispositivos=_ler_alvos(relacao, encontrada, linhas_seguintes),
                frase=frase[:_LIMITE_DA_FRASE],
            )


def _listar_outras_normas(
    frase: str, propria: CitacaoNorma | None
) -> list[tuple[CitacaoEmContexto, TipoRelacao]]:
    citacoes = localizar_citacoes_em_contexto(frase)
    return [
        (encontrada, relacao)
        for encontrada, relacao in zip(citacoes, classificar_relacoes(citacoes), strict=True)
        if not _eh_a_propria(encontrada.citacao, propria)
    ]


def _separar_frases(texto: str) -> Iterator[tuple[str, Sequence[str]]]:
    """Cada frase vem com as linhas de baixo, onde a lei alteradora lista ou transcreve artigos."""
    linhas = [linha for linha in texto.split("\n") if not linha.startswith("[nota")]
    for posicao, linha in enumerate(linhas):
        for frase in _FIM_DE_FRASE.split(linha):
            yield frase, linhas[posicao + 1 :]


def _eh_a_propria(citacao: CitacaoNorma, propria: CitacaoNorma | None) -> bool:
    return (
        propria is not None
        and (citacao.especie, citacao.numero) == (propria.especie, propria.numero)
        and citacao.ano in {None, propria.ano}
    )


def _ler_alvos(
    relacao: TipoRelacao, encontrada: CitacaoEmContexto, linhas_seguintes: Sequence[str]
) -> tuple[str, ...]:
    """Artigos atingidos: os que precedem a citação e os listados ou transcritos logo abaixo."""
    if relacao not in _RELACOES_COM_ALVO:
        return ()
    alvos = _MENCAO_A_ARTIGO.findall(re.sub(r"^\W*Art\.\s*\d+\S*", "", encontrada.antes))
    for linha in linhas_seguintes:
        if localizar_citacoes(linha):
            break
        alvos += _ler_alvos_da_linha(relacao, linha)
    return tuple(dict.fromkeys(f"art. {alvo}" for alvo in alvos))


def _ler_alvos_da_linha(relacao: TipoRelacao, linha: str) -> list[str]:
    """Na alteração, só conta o artigo transcrito; os citados no texto novo são outra coisa."""
    encontrados = _MENCAO_A_ARTIGO.findall(linha)
    if relacao is TipoRelacao.REVOGA:
        return encontrados
    return encontrados[:1] if re.match(r"[\"“]?Art\.", linha) else []
