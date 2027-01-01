import re

from br_legislacao_nucleo.organizacao.citacao_em_contexto import CitacaoEmContexto
from br_legislacao_nucleo.organizacao.citacao_norma import CitacaoNorma

_ANO_DE_CORTE = 30
_ANO_COM_DOIS_DIGITOS = range(100)
_CITACAO = re.compile(
    r"(?<!Projeto de )(?<!projeto de )\b"
    r"(?P<especie>Lei Complementar|Lei Delegada|Decreto-Lei|Decreto|Medida Provisória|Lei)"
    r"(?:\s+(?:Federal|Estadual|Municipal|Ordinária))*"
    r"\s*,?\s*n\s*[.º°o]*\s*(?P<numero>\d{1,3}(?:\.\d{3})+|\d+)"
    r"(?:\s*/\s*(?P<ano_barra>\d{4}|\d{2})\b"
    r"|,?\s*de\s+\d{1,2}[º°]?\s+de\s+[a-zç]+\s+de\s+(?P<ano_extenso>\d{4})"
    r"|,?\s*de\s+\d{1,2}[./]\d{1,2}[./](?P<ano_data>\d{4}|\d{2})\b)?",
    re.IGNORECASE,
)


def localizar_citacoes(texto: str) -> list[CitacaoNorma]:
    return [encontrada.citacao for encontrada in localizar_citacoes_em_contexto(texto)]


def localizar_citacoes_em_contexto(texto: str) -> list[CitacaoEmContexto]:
    encontradas = list(_CITACAO.finditer(texto))
    inicios = [0, *(encontrada.end() for encontrada in encontradas)]
    fins = [*(encontrada.start() for encontrada in encontradas), len(texto)]
    return [
        CitacaoEmContexto(
            citacao=_criar_citacao(encontrada),
            antes=texto[inicios[posicao] : encontrada.start()],
            depois=texto[encontrada.end() : fins[posicao + 1]],
        )
        for posicao, encontrada in enumerate(encontradas)
    ]


def _criar_citacao(encontrada: re.Match[str]) -> CitacaoNorma:
    ano = encontrada["ano_barra"] or encontrada["ano_extenso"] or encontrada["ano_data"]
    return CitacaoNorma(
        especie=" ".join(encontrada["especie"].lower().split()),
        numero=int(encontrada["numero"].replace(".", "")),
        ano=_completar_ano(int(ano)) if ano else None,
    )


def _completar_ano(ano: int) -> int:
    """Leis antigas citam o ano com dois dígitos, como em 21.06.93."""
    if ano not in _ANO_COM_DOIS_DIGITOS:
        return ano
    return ano + (2000 if ano < _ANO_DE_CORTE else 1900)
