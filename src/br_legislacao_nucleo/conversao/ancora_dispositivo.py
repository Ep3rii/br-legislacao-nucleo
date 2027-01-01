import re
import unicodedata

# Não alcança "5.1", que é o número de um item.
_PONTO_DE_MILHAR = re.compile(r"(?<=\d)\.(?=\d{3}\b)")
_NUMERO_ORDINAL = re.compile(r"\bn[º°o.]+\s*", re.IGNORECASE)
_DIVISAO_SEM_NOME = re.compile(r"\w+(?:\s+[\"“]?[\w-]+)?")


def gerar_ancora(rotulo: str) -> str:
    """Converte "Art. 1.240-A" em "art-1240-a", que serve de endereço estável."""
    sem_ordinal = _NUMERO_ORDINAL.sub("", rotulo).replace("º", "")
    sem_milhar = _PONTO_DE_MILHAR.sub("", sem_ordinal)
    ascii_puro = unicodedata.normalize("NFKD", sem_milhar).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_puro.lower()).strip("-")


def gerar_ancora_de_divisao(divisao: str) -> str:
    """Usa só "ANEXO I" de "ANEXO I da NR-12 - Requisitos": o nome pode mudar, o número não."""
    encontrada = _DIVISAO_SEM_NOME.match(_NUMERO_ORDINAL.sub("", divisao))
    return gerar_ancora(encontrada.group() if encontrada else divisao)
